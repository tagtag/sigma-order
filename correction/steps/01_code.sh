#!/bin/bash
# The computation code in order-intervention/ against the md5 list of the code that
# ran on RunPod for settings 2A and 2B (runpod_ab bundle, 2026-11-27). A mismatch is
# reported, not fatal: the ICR copies may carry later, unrelated edits.
source "$(dirname "$0")/common.sh"
need "$DATA/runpod_ab/MD5SUMS_runpod_code.txt"
while read -r sum name; do
    f="$OI/$name"
    if [ -f "$f" ]; then
        got=$(md5sum "$f" | cut -d' ' -f1)
        if [ "$got" = "$sum" ]; then echo "same      $name"; else echo "DIFFERENT $name (ICR $got, RunPod $sum)"; fi
    else
        echo "absent    $name"
    fi
done < "$DATA/runpod_ab/MD5SUMS_runpod_code.txt"
