#!/bin/bash
# Лабораторная 4: FEP-расчёт точечной замены (белок trpc-mut и трипептид)
GMX=${GMX:-gmx}
MDRUN_FLAGS=${MDRUN_FLAGS:-}
# Запуск: bash run_fep.sh <dir> <pdbname>   например: bash run_fep.sh tripep tripep
set -e
BASE=$(cd "$(dirname "$0")" && pwd)/fep
D=$1
P=$2
cd $BASE/$D

echo "===== [$D] 1. Мутация pmx ====="
if [ ! -f mutant.pdb ]; then
  pmx mutate -f $P.pdb -o mutant.pdb -ff amber14sbmut.ff <<EOF
$(cat $(dirname "$0")/mut_${D}.txt)
EOF
fi

echo "===== [$D] 2-3. Топология ====="
if [ ! -f mutant.top ]; then
  ${GMX} pdb2gmx -f mutant.pdb -p mutant -o mutant.gro -ff amber14sbmut -water spc <<EOF

EOF
  pmx gentop -p mutant.top -o m.top -ff amber14sbmut.ff
  mv m.top mutant.top
fi

echo "===== [$D] 4-6. Бокс, вода, ионы ====="
if [ ! -f mutant.ions.gro ]; then
  ${GMX} editconf -f mutant.gro -o mutant.boxed -d 1 -c -princ
  ${GMX} solvate -cp mutant.boxed.gro -cs -p mutant.top -o mutant.solvated
  ${GMX} grompp -f ions.mdp -po ions.mdp -c mutant.solvated.gro -p mutant.top -o mutant.ions -maxwarn 2
  echo 13 | ${GMX} genion -s mutant.ions.tpr -o mutant.ions -conc 0.1 -neutral -p mutant.top
fi

echo "===== [$D] 7-8. Минимизация A/B ====="
if [ ! -f stateA/mutant.em.gro ]; then
  ${GMX} grompp -f mdp/em_l0.mdp -po stateA/em_l0.mdp -c mutant.ions.gro -p mutant.top -o stateA/mutant.em.tpr -maxwarn 1
  ${GMX} grompp -f mdp/em_l1.mdp -po stateB/em_l1.mdp -c mutant.ions.gro -p mutant.top -o stateB/mutant.em.tpr -maxwarn 1
  (cd stateA && ${GMX} mdrun -v -deffnm mutant.em ${MDRUN_FLAGS})
  (cd stateB && ${GMX} mdrun -v -deffnm mutant.em ${MDRUN_FLAGS})
fi

echo "===== [$D] 9-10. Эквилибрация A/B ====="
if [ ! -f stateA/mutant.eq.gro ]; then
  ${GMX} grompp -f mdp/eq_l0.mdp -po stateA/eq_l0.mdp -c stateA/mutant.em.gro -p mutant.top -o stateA/mutant.eq.tpr -maxwarn 1
  ${GMX} grompp -f mdp/eq_l1.mdp -po stateB/eq_l1.mdp -c stateB/mutant.em.gro -p mutant.top -o stateB/mutant.eq.tpr -maxwarn 1
  (cd stateA && ${GMX} mdrun -v -deffnm mutant.eq ${MDRUN_FLAGS})
  (cd stateB && ${GMX} mdrun -v -deffnm mutant.eq ${MDRUN_FLAGS})
fi

echo "===== [$D] 11. Стартовые кадры ====="
if [ ! -f stateA/tr000.gro ]; then
  (cd stateA && ${GMX} trjconv -s mutant.eq.tpr -f mutant.eq.trr -b 1000 -dt 10 -nzero 3 -sep -o tr.gro <<< "0")
  (cd stateB && ${GMX} trjconv -s mutant.eq.tpr -f mutant.eq.trr -b 1000 -dt 10 -nzero 3 -sep -o tr.gro <<< "0")
fi

echo "===== [$D] 12. grompp переходов ====="
for i in {000..100}; do
  [ -f stateA/mutant.ti${i}.tpr ] || ${GMX} grompp -f mdp/ti_l0.mdp -po stateA/ti_l0_fr${i}.mdp -c stateA/tr${i}.gro -p mutant.top -o stateA/mutant.ti${i}.tpr -maxwarn 1 >/dev/null 2>&1
  [ -f stateB/mutant.ti${i}.tpr ] || ${GMX} grompp -f mdp/ti_l1.mdp -po stateB/ti_l1_fr${i}.mdp -c stateB/tr${i}.gro -p mutant.top -o stateB/mutant.ti${i}.tpr -maxwarn 1 >/dev/null 2>&1
done

echo "===== [$D] 13. Расчёт переходов ====="
for i in {000..100}; do
  [ -f stateA/mutant.ti${i}.xvg ] || (cd stateA && ${GMX} mdrun -v -deffnm mutant.ti${i} ${MDRUN_FLAGS} >/dev/null 2>&1)
  [ -f stateB/mutant.ti${i}.xvg ] || (cd stateB && ${GMX} mdrun -v -deffnm mutant.ti${i} ${MDRUN_FLAGS} >/dev/null 2>&1)
done

echo "===== [$D] 14. Анализ ====="
pmx analyse -fA stateA/mutant.ti???.xvg -fB stateB/mutant.ti???.xvg 2>&1 | tee ${D}_analysis.txt
echo "=== FEP $D DONE ==="
