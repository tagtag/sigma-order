#!/usr/bin/env python3
"""
compare_sagawa_pertext.py -- does our implementation reproduce Ref. [1]'s
per-text numbers, not just its summary statistics?

For each corpus, the written-order Delta of block_order_pll.py,
    Delta(id) = [S(A B C D) - S(D C B A)] / T,
is by definition Ref. [1]'s sigma_block / T (block reversal of the written
text, same model, same BOS conditioning). This script matches each text by
(category, index) to Ref. [1]'s shipped raw_results_fixed_texts_<corpus>.csv
and reports, per corpus: texts matched, texts whose token count T agrees, and
the largest and median absolute difference of the two per-token values.

usage:
  python3 compare_sagawa_pertext.py RESULTS_DIR PAPER2026_DIR [--model gpt2]
    RESULTS_DIR     a directory of blkord_<model>__<corpus>__0-1.json
    PAPER2026_DIR   a clone of github.com/taksagawa/Paper2026
Exit status 1 if any matched text differs by more than --tol (default 1e-4).
"""
import argparse
import csv
import glob
import json
import os
import statistics as st
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results_dir")
    ap.add_argument("paper2026")
    ap.add_argument("--model", default="gpt2")
    ap.add_argument("--tol", type=float, default=1e-4)
    a = ap.parse_args()
    tag = a.model.replace("/", "_")
    worst = 0.0
    n_files = 0
    for f in sorted(glob.glob(os.path.join(a.results_dir, f"blkord_{tag}__*__0-1.json"))):
        corpus = os.path.basename(f)[len(f"blkord_{tag}__"):-len("__0-1.json")]
        ref = os.path.join(a.paper2026, "gpt2", "text_sets2", a.model.split("/")[-1].split("-")[0]
                           if a.model.startswith("gpt2") else "qwen3",
                           f"raw_results_fixed_texts_{corpus}.csv")
        if not os.path.exists(ref):
            print(f"{corpus}: no reference file {ref}")
            continue
        n_files += 1
        r = json.load(open(f))
        ours = {(x["category"], int(x["index"])): x for x in r["records"]}
        rows = {(x["category"], int(x["index"])): x for x in csv.DictReader(open(ref))}
        diffs, t_same, matched = [], 0, 0
        for k, x in ours.items():
            if k not in rows:
                continue
            matched += 1
            t_same += int(x["T"]) == int(rows[k]["T"])
            diffs.append(abs(float(x["sigma_written"]) - float(rows[k]["sigma_block_per_T"])))
        worst = max(worst, max(diffs) if diffs else 0.0)
        print(f"{corpus}: {matched} texts matched, T agrees in {t_same}; "
              f"|Delta(id) - sigma_block/T| max {max(diffs):.2e}, median {st.median(diffs):.2e}"
              f"  (rearrange={r.get('rearrange', 'blocks')}, prefix_space={r.get('prefix_space', False)})")
    if n_files == 0:
        raise SystemExit("no result files compared")
    print(f"largest difference over all corpora: {worst:.2e} (tolerance {a.tol:g})")
    sys.exit(0 if worst <= a.tol else 1)


if __name__ == "__main__":
    main()
