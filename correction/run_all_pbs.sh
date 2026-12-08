#!/bin/bash
#PBS -q SMALL
#PBS -l select=1:ncpus=4:mem=14gb:Qlist=SMALL
#PBS -l walltime=01:00:00
#PBS -N runall
#PBS -j oe
#PBS -o run_all_pbs.out
# Runs run_all.sh on a compute node of the ICR supercomputer.  Submit from
# sigma-order/correction:
#     qsub run_all_pbs.sh                     every step
#     qsub -v STEPS="30 31" run_all_pbs.sh    only the steps named
# Interpreters as in the earlier runs: module pytorch/2.4.1 (python3 with
# numpy/scipy) and Rscript of the conda environment r_env (with jsonlite).
# Steps 10 and 11 read the tokenizers from the cache in /aptmp/$USER/hf,
# without network access.
cd "$PBS_O_WORKDIR" || exit 1
source /etc/profile.d/modules.sh
module load pytorch/2.4.1
export RSCRIPT=$HOME/miniconda3/envs/r_env/bin/Rscript
export HF_HOME=/aptmp/$USER/hf
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
bash run_all.sh ${STEPS:-}
