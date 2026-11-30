#!/bin/bash
# What this run reads: md5 of every stored input, and the ICR result folders used.
source "$(dirname "$0")/common.sh"
echo "== stored inputs (data/)"
( cd "$DATA" && find . -type f | sort | xargs md5sum )
echo "== ICR folders used by later steps (file counts)"
for d in results_blkord results_blkord_gpu results_blkord_sagawa results_blkord_retok results_sigfb Paper2026; do
    if [ -d "$OI/$d" ]; then echo "  $d: $(find "$OI/$d" -type f | wc -l) files"; else echo "  $d: missing"; fi
done
echo "== interpreters"
"$PY" -c "import sys, numpy, scipy; print('python', sys.version.split()[0], 'numpy', numpy.__version__, 'scipy', scipy.__version__)"
"$RSCRIPT" -e 'cat(R.version.string, " jsonlite", as.character(packageVersion("jsonlite")), "\n")'
