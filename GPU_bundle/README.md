# GPU-бандл: лабы 2, 4, 5 (МД, FEP, ДНК)

## Что нужно на сервере
- Linux + NVIDIA GPU (подойдёт любая, хоть T4)
- GROMACS с GPU (обычно `module load gromacs` на кластере,
  или `conda install -c conda-forge gromacs=*=cuda*`)
- Python3 с пакетами: `pip install numpy matplotlib scipy`
- Для лабы 4 (FEP): `pip install git+https://github.com/deGrootLab/pmx.git@develop`
- Для лабы 5 (ДНК): ambertools (скрипт попробует поставить сам через micromamba)

## Запуск
```bash
tar -xzf gpu_bundle.tar.gz
cd GPU_bundle
bash run_all.sh          # все три лабы подряд
# или по отдельности:
bash run_all.sh md       # лаба 2: МД харибдотоксина, 10 нс × 2
bash run_all.sh fep      # лаба 4: FEP трипептид + белок
bash run_all.sh dna      # лаба 5: ДНК umbrella sampling
```

Если GROMACS собран с GPU, раскомментируй строку MDRUN_FLAGS в run_all.sh
(`-nb gpu -pme gpu -bonded gpu`).

Для кластера со SLURM — пример job-файла в `job.slurm`.

## Результаты (что вернуть мне)
После завершения верни весь каталог GPU_bundle (или хотя бы):
- `md/crd-wt/*md_npt*`, `md/crd-mut/*md_npt*`, `md/*_*.xvg`, `md/results/`
- `fep/tripep/stateA/*.xvg`, `fep/tripep/stateB/*.xvg`, то же для `fep/trpc-mut/`, `*_analysis.txt`
- `dna/profile.xvg`, `dna/histo.xvg`, `dna/*.log`

По ним я соберу графики и отчёты .docx.

## Прогресс можно смотреть так
`tail -f md_run.log` (или fep_tripep.log, dna_run.log)
