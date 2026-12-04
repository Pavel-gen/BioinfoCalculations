#!/bin/bash
#SBATCH --job-name=biolabs
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --time=72:00:00
#SBATCH --output=biolabs_%j.log

# при необходимости: module load gromacs cuda
cd "$(dirname "$0")"
export MDRUN_FLAGS="-nb gpu -pme gpu -bonded gpu"
bash run_all.sh all
