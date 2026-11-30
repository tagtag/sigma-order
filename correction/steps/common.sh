# Sourced by every step (not run on its own).
# Paths
CORR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"     # .../sigma-order/correction
REPO="$(cd "$CORR/.." && pwd)"                               # .../sigma-order
OI="$REPO/order-intervention"                                # the paper's code and ICR results
AN="$CORR/analysis"                                          # analysis scripts of this correction
DATA="$CORR/data"                                            # results brought in from RunPod / ICR LLM2
WORK="$CORR/work"                                            # regenerated intermediate files (not committed)
mkdir -p "$WORK"

# Interpreters: python3 with numpy/scipy (ICR: module load pytorch/2.4.1);
# Rscript with jsonlite (ICR: conda env r_env). Override with PY=..., RSCRIPT=...
PY="${PY:-python3}"
if [ -z "${RSCRIPT:-}" ]; then
    if command -v Rscript > /dev/null 2>&1; then RSCRIPT=Rscript
    elif [ -x "$HOME/miniconda3/envs/r_env/bin/Rscript" ]; then RSCRIPT="$HOME/miniconda3/envs/r_env/bin/Rscript"
    else RSCRIPT=Rscript; fi
fi

# A step whose inputs are missing exits 77; run_all.sh records it as SKIPPED.
need() {
    for p in "$@"; do
        if ! ls $p > /dev/null 2>&1; then
            echo "SKIP: input not found: $p"
            exit 77
        fi
    done
}
