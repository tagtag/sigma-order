#!/bin/bash
# =============================================================================
# run_all.sh -- regenerate every number of the correction from stored results.
#
#   bash run_all.sh            all steps in steps/, in name order
#   bash run_all.sh 30 41      only the steps whose names start with 30 or 41
#
# Each step writes logs/<step>.log (overwritten on rerun); logs/STATUS.txt gets
# one line per run of a step: time, step, OK / SKIPPED (inputs missing) / FAILED.
# A failed step stops the run unless KEEP_GOING=1.
# To add an analysis: put its script in analysis/ and a new steps/NN_name.sh
# (source steps/common.sh first); nothing else needs to change.
# =============================================================================
set -u
cd "$(dirname "$0")"
mkdir -p logs
steps=()
if [ $# -eq 0 ]; then
    for s in steps/[0-9]*.sh; do steps+=("$s"); done
else
    for want in "$@"; do for s in steps/"$want"*.sh; do [ -f "$s" ] && steps+=("$s"); done; done
fi
[ ${#steps[@]} -gt 0 ] || { echo "no step matches"; exit 1; }
fail=0
for s in "${steps[@]}"; do
    name=$(basename "$s" .sh)
    echo "=== $name"
    {
        echo "# $name   $(date '+%Y-%m-%d %H:%M:%S')   host $(hostname)"
        echo "# step md5 $(md5sum "$s" | cut -d' ' -f1)"
        bash "$s"
    } > "logs/$name.log" 2>&1
    rc=$?
    case $rc in
        0)  st=OK ;;
        77) st=SKIPPED ;;
        *)  st="FAILED($rc)"; fail=1 ;;
    esac
    printf "%s  %-28s %s\n" "$(date '+%Y-%m-%d %H:%M:%S')" "$name" "$st" | tee -a logs/STATUS.txt
    tail -3 "logs/$name.log" | sed 's/^/    /'
    if [ $fail -eq 1 ] && [ "${KEEP_GOING:-0}" != "1" ]; then
        echo "stopped at $name; see logs/$name.log"; exit 1
    fi
done
exit $fail
