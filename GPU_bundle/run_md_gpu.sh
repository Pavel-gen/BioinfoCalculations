#!/bin/bash
# Лабораторная 2: МД харибдотоксина WT и мутанта (3 замены), 10 нс
GMX=${GMX:-gmx}
MDRUN_FLAGS=${MDRUN_FLAGS:-}
set -e
BASE=$(cd "$(dirname "$0")" && pwd)/md
cd "$BASE"
FF=amber99sb-ildn
WATER=tip3p

run_system () {
  NAME=$1   # crd-wt или crd-mut
  DIR=$2
  PDB=$3
  cd "$BASE/$DIR"
  echo "===== $NAME: подготовка ====="
  [ -f $NAME.gro ] || ${GMX} pdb2gmx -f $PDB -o $NAME.gro -p $NAME.top -ff $FF -water $WATER -ignh <<< "0"
  [ -f $NAME.boxed.gro ] || echo 0 | ${GMX} editconf -f $NAME.gro -o $NAME.boxed.gro -c -princ -d 1 -bt cubic
  [ -f $NAME.solvated.gro ] || ${GMX} solvate -cp $NAME.boxed.gro -cs -p $NAME.top -o $NAME.solvated.gro
  if [ ! -f $NAME.ions.gro ]; then
    ${GMX} grompp -f neutralize.mdp -po neutralize.mdp -c $NAME.solvated.gro -p $NAME.top -o $NAME.ions.tpr -maxwarn 10
    echo 13 | ${GMX} genion -s $NAME.ions.tpr -p $NAME.top -o $NAME.ions.gro -conc 0.1 -neutral
  fi
  if [ ! -f $NAME.em.gro ]; then
    ${GMX} grompp -f em.mdp -po em.mdp -c $NAME.ions.gro -p $NAME.top -o $NAME.em -maxwarn 10
    ${GMX} mdrun -v -deffnm $NAME.em ${MDRUN_FLAGS}
  fi
  if [ ! -f $NAME.pr.gro ]; then
    ${GMX} grompp -f pr.mdp -po pr.mdp -c $NAME.em.gro -r $NAME.em.gro -p $NAME.top -o $NAME.pr -maxwarn 10
    ${GMX} mdrun -v -deffnm $NAME.pr ${MDRUN_FLAGS}
  fi
  if [ ! -f $NAME.eq_npt.gro ]; then
    ${GMX} grompp -f eq_npt.mdp -po eq_npt.mdp -c $NAME.pr.gro -p $NAME.top -o $NAME.eq_npt -maxwarn 10
    ${GMX} mdrun -v -deffnm $NAME.eq_npt ${MDRUN_FLAGS}
  fi
  echo "===== $NAME: продуктивный МД 10 нс ====="
  if [ ! -f $NAME.md_npt.gro ]; then
    ${GMX} grompp -f md_npt.mdp -po md_npt.mdp -c $NAME.eq_npt.gro -p $NAME.top -o $NAME.md_npt -maxwarn 10
    ${GMX} mdrun -v -deffnm $NAME.md_npt ${MDRUN_FLAGS}
  fi
  echo "===== $NAME: анализ ====="
  echo 4 4 | ${GMX} rms -s $NAME.md_npt.tpr -f $NAME.md_npt.xtc -o ${NAME}_rmsd.xvg -tu ns || true
  echo 4 | ${GMX} rmsf -s $NAME.md_npt.tpr -f $NAME.md_npt.xtc -o ${NAME}_rmsf.xvg -res || true
  echo 1 | ${GMX} gyrate -s $NAME.md_npt.tpr -f $NAME.md_npt.xtc -o ${NAME}_gyrate.xvg || true
  printf "1\n1\n" | ${GMX} hbond -s $NAME.md_npt.tpr -f $NAME.md_npt.xtc -num ${NAME}_hbond_PP.xvg -tu ns || true
  printf "1\n12\n" | ${GMX} hbond -s $NAME.md_npt.tpr -f $NAME.md_npt.xtc -num ${NAME}_hbond_PW.xvg -tu ns || true
  if command -v mkdssp >/dev/null; then
    ${GMX} do_dssp -s $NAME.md_npt.tpr -f $NAME.md_npt.xtc -o ${NAME}_dssp.xpm -tu ns -ver 2 || true
  fi
}

run_system crd-wt crd-wt crd-wt.pdb
run_system crd-mut crd-mut ../crd-mut.pdb
echo "=== MD ALL DONE ==="
