#!/bin/bash
#PBS -q SMALL
#PBS -l select=1:ncpus=4:mem=14gb:Qlist=SMALL
#PBS -l walltime=03:00:00
#PBS -N retok
#PBS -j oe
# Run from sigma-order/order-intervention (qsub there), with TEXTS and OUT given by -v.
# Same Python as the paper's ICR jobs: module pytorch/2.4.1 with transformers in ~/.local.
cd "$PBS_O_WORKDIR"
source /etc/profile.d/modules.sh
module load pytorch/2.4.1
export HF_HOME=/aptmp/$USER/hf
python retok_check.py --model "${MODEL:-gpt2}" --kind "${KIND:-causal}" \
    --texts "$TEXTS" --threads 4 ${LIMIT:+--limit $LIMIT} --out "$OUT"
