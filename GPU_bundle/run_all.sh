#!/bin/bash
# Мастер-скрипт: прогоняет все три МД-лабы по очереди на одном GPU
# Использование:
#   bash run_all.sh            # всё подряд
#   bash run_all.sh md         # только лаба 2 (МД)
#   bash run_all.sh fep        # только лаба 4 (FEP)
#   bash run_all.sh dna        # только лаба 5 (ДНК)
set -e
cd "$(dirname "$0")"

which gmx >/dev/null 2>&1 || { echo "ОШИБКА: gmx не найден. Загрузи GROMACS (module load gromacs или conda install -c conda-forge gromacs)"; exit 1; }

# для GPU-сборок GROMACS раскомментируй:
# export MDRUN_FLAGS="-nb gpu -pme gpu -bonded gpu"
export MDRUN_FLAGS=${MDRUN_FLAGS:-}

JOB=${1:-all}

if [ "$JOB" = "md" ] || [ "$JOB" = "all" ]; then
  echo "########## ЛАБА 2: МД (WT + мутант, 10 нс) ##########"
  bash run_md_gpu.sh 2>&1 | tee md_run.log
  python3 analyze_md.py || true
fi

if [ "$JOB" = "fep" ] || [ "$JOB" = "all" ]; then
  echo "########## ЛАБА 4: FEP (трипептид, затем белок) ##########"
  bash run_fep_gpu.sh tripep tripep 2>&1 | tee fep_tripep.log
  bash run_fep_gpu.sh trpc-mut protein 2>&1 | tee fep_trpc.log
fi

if [ "$JOB" = "dna" ] || [ "$JOB" = "all" ]; then
  echo "########## ЛАБА 5: ДНК umbrella sampling ##########"
  bash run_dna_gpu.sh 2>&1 | tee dna_run.log
fi

echo "########## ВСЁ ГОТОВО ##########"
