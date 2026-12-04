#!/bin/bash
# Лабораторная 3: докинг лигандов к протеазе ВИЧ-1 (2BQV)
set -e
cd /work/03_Docking_HIV1_protease/data/docking-tutor

echo "=== 1. Подготовка рецептора из 2bqv.cif ==="
# cif -> pdb
obabel -icif 2bqv.cif -opdb -O 2bqv_full.pdb 2>/dev/null
# убираем воду и лиганд A1A -> рецептор (только стандартные остатки)
grep -E "^(ATOM)" 2bqv_full.pdb | grep -v " HOH " > hivp.pdb || true
# сохраняем лиганд A1A отдельно (кристаллическая эталонная поза)
grep " A1A " 2bqv_full.pdb > A1A_crystal.pdb || true
echo "receptor atoms: $(grep -c ATOM hivp.pdb), ligand atoms: $(grep -c ATOM A1A_crystal.pdb)"

echo "=== 2. Конвертация в pdbqt ==="
obabel -ipdb hivp.pdb -opdbqt -O hivp_raw.pdbqt -xh --partialcharge gasteiger 2>/dev/null
grep -E "^(ATOM|HETATM)" hivp_raw.pdbqt > hivp.pdbqt
obabel -ipdb A1A_crystal.pdb -opdbqt -O A1A.pdbqt --partialcharge gasteiger 2>/dev/null

echo "=== 3. Докинг A1A (пересчёт кристаллической позы) ==="
vina --config vina.conf --cpu 8 2>&1 | tee A1A_dock.log

echo "=== 4. RMSD лучшей позы относительно кристалла ==="
python3 /work/03_Docking_HIV1_protease/rmsd.py A1A_crystal.pdb A1A.docked.pdbqt

echo "=== 5. Докинг лигандов из auto/ ==="
mkdir -p results_auto
for f in auto/*.pdbqt; do
  n=$(basename "$f" .pdbqt)
  [ -f "results_auto/${n}.out.pdbqt" ] && continue
  vina --config vina-auto.conf --cpu 8 --ligand "$f" --out "results_auto/${n}.out.pdbqt" > "results_auto/${n}.log" 2>&1
  aff=$(grep -m1 -A1 -e "-----+" "results_auto/${n}.log" | tail -1 | awk '{print $2}')
  echo "$n $aff"
done | tee results_auto/affinities.txt

echo "=== 6. 100 случайных лигандов ==="
python3 randomligs.py
mkdir -p results100
for f in ligs100/*.pdbqt; do
  n=$(basename "$f" .pdbqt)
  [ -f "results100/${n}.out.pdbqt" ] && continue
  vina --config vina-auto.conf --cpu 8 --ligand "$f" --out "results100/${n}.out.pdbqt" > "results100/${n}.log" 2>&1
  aff=$(grep -m1 -A1 -e "-----+" "results100/${n}.log" | tail -1 | awk '{print $2}')
  echo "$n $aff"
done | tee results100/affinities.txt

echo "=== DONE ==="
