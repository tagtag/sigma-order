#!/usr/bin/env python3
"""
sagawa_to_graph_inputs.py -- put the block_sigma_fb.py results on Ref. [1]'s
corpora (sigma-order/order-intervention/results_sigfb/) into the form that
analyze_sigma_graph.R and analyze_sigma_robust.R read, so that those corpora
are analysed by exactly the statistics used on the graph-defined corpus.

usage: python sagawa_to_graph_inputs.py OUTDIR RESULT.json [RESULT.json ...]

Each text keeps its four sentence blocks in the order it was written (blocks
0,1,2,3 = A,B,C,D). A text labelled "causal" is treated as the chain
A -> B -> C -> D in its written order (graph "chain"); a text labelled
"noncausal" as graph "empty", for which the R scripts use that same chain as the
null reference. This is an assumption about the causal texts, which have no
specified graph: their labels come from the generation prompt only.

Writes OUTDIR/corpus.jsonl (id, graph, generator = corpus name, edges,
permutations with violation counts) and OUTDIR/sigma.csv (evaluator, id,
order, sigma). Ids are CORPUS_CATEGORY_INDEX, e.g. GPT54_causal_007, so the
robustness script's "batch" is the corpus.
"""
import csv
import itertools
import json
import sys
from pathlib import Path

NODES = ["A", "B", "C", "D"]
CHAIN = [("A", "B"), ("B", "C"), ("C", "D")]


def violations(order, edges):
    pos = {n: i for i, n in enumerate(order)}
    return sum(1 for u, v in edges if pos[u] > pos[v])


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    corpus, rows, texts = {}, [], {}
    all_orders = {"".join(p) for p in itertools.permutations(NODES)}
    for path in sys.argv[2:]:
        res = json.load(open(path))
        ev = res["meta"]["model"].rstrip("/").split("/")[-1]
        cname = res["meta"]["corpus"].replace("fixed_text_", "")
        if res.get("skipped"):
            raise SystemExit(f"{path}: skipped texts")
        for r in res["records"]:
            if r["n_blocks"] != 4 or r["n_perms"] != 24 or not r["exact"]:
                raise SystemExit(f"{path}: {r['category']} {r['index']} is not 4 blocks / 24 orders")
            iid = f"{cname}_{r['category']}_{r['index']:03d}"
            if iid in texts and texts[iid] != r["text"]:
                raise SystemExit(f"{iid}: text differs between result files")
            texts[iid] = r["text"]
            graph = "chain" if r["category"] == "causal" else "empty"
            edges = CHAIN if graph == "chain" else []
            corpus[iid] = {"id": iid, "graph": graph, "generator": cname, "edges": edges,
                           "permutations": [{"order": "".join(p),
                                             "violations": violations(p, edges),
                                             "chain_reference_violations": violations(p, CHAIN)}
                                            for p in itertools.permutations(NODES)]}
            orders = {}
            for k, v in r["perms"].items():
                orders["".join(NODES[int(i)] for i in k.split(","))] = v["sigma_fb"]
            if set(orders) != all_orders:
                raise SystemExit(f"{iid}: lacks some of the 24 orders")
            for o in sorted(orders):
                rows.append((ev, iid, o, repr(float(orders[o]))))
    with open(out / "corpus.jsonl", "w") as f:
        for iid in sorted(corpus):
            f.write(json.dumps(corpus[iid]) + "\n")
    with open(out / "sigma.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["evaluator", "id", "order", "sigma"])
        w.writerows(rows)
    n = {g: sum(c["graph"] == g for c in corpus.values()) for g in ("chain", "empty")}
    evs = sorted({r[0] for r in rows})
    print(f"{len(corpus)} texts ({n}); evaluators {evs}; {len(rows)} rows -> {out}")


if __name__ == "__main__":
    main()
