#!/bin/bash
# Лабораторная 5: энергия взаимодействия цепей ДНК (umbrella sampling + WHAM)
set -e
cd /work/05_DNA_interaction_energy/data/dna-umbrella

echo "===== 0. Установка ambertools (NAB) для сборки ДНК ====="
if ! command -v nab >/dev/null && [ ! -x /opt/nab/bin/nab ]; then
  curl -Ls https://micro.mamba.pm/api/micromamba/linux-64/latest | tar -xj bin/micromamba
  ./bin/micromamba create -y -p /opt/nabenv -c conda-forge ambertools >/dev/null 2>&1
fi
export PATH=/opt/nabenv/bin:$PATH

echo "===== 0.1. Сборка B-ДНК дуплекса poly(dA)-poly(dT), 12 п.н. ====="
if [ ! -f polyA_raw.pdb ]; then
  cat > mkna.nab <<'NAB'
molecule m;
m = bdna("AAAAAAAAAAAA");
putpdb("polyA_raw.pdb", m);
NAB
  nab mkna.nab -o mkna
  ./mkna
fi

echo "===== 0.2. Удаление P, OP1, OP2 первых остатков цепей ====="
python3 /work/05_DNA_interaction_energy/fix_dna.py polyA_raw.pdb polyA.pdb

echo "===== 1. Топология ====="
if [ ! -f polyA.gro ]; then
  gmx pdb2gmx -f polyA.pdb -o polyA.gro -p polyA.top -ignh -ff amber14sb-parmbsc1 -water tip3p
fi

echo "===== 2-3. Бокс (удвоение по оси X) ====="
if [ ! -f polyA.boxed.gro ]; then
  gmx editconf -f polyA.gro -o polyA.boxed.gro -c -princ -d 1 -bt cubic
  python3 /work/05_DNA_interaction_energy/double_box.py polyA.boxed.gro
fi

echo "===== 4. POSRES_A / POSRES_B ====="
python3 /work/05_DNA_interaction_energy/fix_posres.py

echo "===== 5-6. Вода и ионы ====="
if [ ! -f polyA.ions.gro ]; then
  gmx solvate -cp polyA.boxed.gro -cs -o polyA.solvated.gro -p polyA.top
  gmx grompp -f neutralize.mdp -po neutralize.mdp -c polyA.solvated.gro -p polyA.top -o polyA.ions -maxwarn 1
  echo 13 | gmx genion -s polyA.ions.tpr -p polyA.top -o polyA.ions.gro -conc 0.1 -neutral
fi

echo "===== 7. Минимизация ====="
if [ ! -f polyA.em.gro ]; then
  gmx grompp -f em.mdp -po em.mdp -c polyA.ions.gro -p polyA.top -o polyA.em
  gmx mdrun -v -deffnm polyA.em -nt 8
fi

echo "===== 8. Индекс-файл: chainA и chainB ====="
if [ ! -f index.ndx ]; then
  printf "r DA\nname 15 chainA\nr DT\nname 16 chainB\nq\n" | gmx make_ndx -f polyA.em.gro -o index.ndx
fi

echo "===== 9. PR-эквилибрация ====="
if [ ! -f polyA.pr.gro ]; then
  gmx grompp -f pr.mdp -po pr.mdp -c polyA.em.gro -r polyA.em.gro -p polyA.top -o polyA.pr -n index.ndx -maxwarn 1
  gmx mdrun -v -deffnm polyA.pr -nt 8
fi

echo "===== 11. Pull ====="
if [ ! -f polyA.pull.trr ]; then
  gmx grompp -f pull.mdp -po pull.mdp -c polyA.pr.gro -r polyA.pr.gro -p polyA.top -o polyA.pull -n index.ndx -maxwarn 1
  gmx mdrun -v -deffnm polyA.pull -nt 8
fi

echo "===== 12. Стартовые конфигурации ====="
if [ ! -f polyA.pull000.gro ]; then
  gmx trjconv -s polyA.pull.tpr -f polyA.pull.trr -pbc mol -ur compact -sep -dt 2 -nzero 3 -o polyA.pull.gro <<< "0"
fi

echo "===== 13. grompp umbrella ====="
for i in {000..125}; do
  [ -f polyA.umbrella${i}.tpr ] || gmx grompp -f umbrella.mdp -po umbrella${i}.mdp -c polyA.pull${i}.gro -r polyA.pull${i}.gro -p polyA.top -o polyA.umbrella${i} -n index.ndx -maxwarn 1 >/dev/null 2>&1
done

echo "===== 14. Расчёт umbrella ====="
for i in {000..125}; do
  [ -f polyA.umbrella${i}.pullf.xvg ] || gmx mdrun -v -deffnm polyA.umbrella${i} -nt 8 >/dev/null 2>&1
done

echo "===== 15. WHAM ====="
ls polyA.umbrella*.tpr > tpr-files.dat
ls polyA.umbrella*pullf.xvg > pullf-files.dat
gmx wham -it tpr-files.dat -if pullf-files.dat -o -hist -temp 310
echo "=== DNA DONE ==="
