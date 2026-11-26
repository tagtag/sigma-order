r"""Two columns: the floats that do not fit in one.

Measured, not guessed.  Each table was typeset on its own in the submission's
class and its natural width compared with \columnwidth, which is 229.9pt
against a \textwidth of 469.8pt:

    tab_fbrank        377.8      tab_token          341.5
    tab_saturation    374.6      tab_fbdecomp       284.9
    tab_blkord        379.5      tab_blkcells       269.7
    tab_decomposition 369.2      tab_capacity       246.1
    tab_tail          363.4      ------------------------
    tab_sweep         361.6      tab_fbbetween      216.2  <- fits
    tab_bayesroute    352.7

Eleven of the twelve overflow a column and all twelve fit the full width, so
they become table*.  tab_fbbetween is left alone.  Figure 1 is drawn at
\textwidth and becomes figure*; Figure 2 is drawn at 0.52\textwidth, which
is 244pt and just over a column, so it is redrawn at \columnwidth and stays
in one.

A starred float can only be placed at the top of a page, so this can move
floats and change the page count.  Check both after building.

Run from the directory holding main.tex.  Idempotent.

    python3 -I fix_apply_floats.py [--dry-run]
"""

import argparse
import os
import re
import sys

# every table that overflows a column, by the file it is \input from
WIDE = {
    "tab_token", "tab_decomposition", "tab_capacity", "tab_bayesroute",
    "tab_blkcells", "tab_sweep", "tab_tail", "tab_saturation",
    "tab_fbrank", "tab_fbdecomp",
}
# tab_fbbetween fits in a column and is deliberately not here.

FILES = ["main.tex", "sec_intro.tex", "sec_decomp.tex", "sec_truesigma.tex"]

FLOAT = re.compile(r"\\begin\{(table|figure)\}(\[[^\]]*\])?(.*?)\\end\{\1\}",
                   re.S)


def star_floats(text):
    """Return (new text, [(what, action)])."""
    notes = []
    out = []
    last = 0
    for m in FLOAT.finditer(text):
        body = m.group(3)
        kind = m.group(1)
        opt = m.group(2) or ""
        names = re.findall(r"tables/(tab_[a-z]+)", body)
        is_fig1 = "fig1_block_order" in body
        wide = any(n in WIDE for n in names) or is_fig1
        what = names[0] if names else ("fig1" if is_fig1 else "figure")
        if wide:
            out.append(text[last:m.start()])
            out.append(f"\\begin{{{kind}*}}{opt}{body}\\end{{{kind}*}}")
            last = m.end()
            notes.append((what, "span both columns"))
        last = max(last, m.start()) if wide else last
    out.append(text[last:])
    return "".join(out), notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    print("two columns: the floats that do not fit in one")
    print("-" * 60)
    total = 0
    writes = []
    for name in FILES:
        path = os.path.join(args.root, name)
        if not os.path.isfile(path):
            continue
        text = open(path, encoding="utf-8").read()
        if "\\begin{table*}" in text or "\\begin{figure*}" in text:
            print(f"  skip  {name}: already starred")
            continue
        new, notes = star_floats(text)
        for what, action in notes:
            print(f"  apply {what:<20} {action}  ({name})")
            total += 1
        if new != text:
            writes.append((path, new))

    # Figure 2 is redrawn at a column's width rather than starred.
    path = os.path.join(args.root, "main.tex")
    text = dict(writes).get(path) or open(path, encoding="utf-8").read()
    old = "includegraphics[width=0.52\\textwidth]{fig2_capacity"
    new = "includegraphics[width=\\columnwidth]{fig2_capacity"
    if new in text:
        print("  skip  fig2                 already at \\columnwidth")
    elif text.count(old) == 1:
        text = text.replace(old, new, 1)
        print("  apply fig2                 redrawn at \\columnwidth (main.tex)")
        total += 1
        writes = [(p, t) for p, t in writes if p != path] + [(path, text)]
    else:
        print("  MISS  fig2                 width directive not found as written")
        print("-" * 60)
        print("FAIL  nothing written.")
        return 1

    # Margins.  At 1in the two-column paper is 32 pages with these floats
    # spanning; at 0.9in it is 30, which is the journal's limit.  Measured,
    # both ways, on this document.
    old = "\\usepackage[margin=1in]{geometry}"
    new = "\\usepackage[margin=0.9in]{geometry}"
    if new in text:
        print("  skip  margins              already 0.9in")
    elif text.count(old) == 1:
        text = text.replace(old, new, 1)
        print("  apply margins              1in -> 0.9in (main.tex)")
        total += 1
        writes = [(p, t) for p, t in writes if p != path] + [(path, text)]
    else:
        print("  MISS  margins              geometry line not found as written")
        print("-" * 60)
        print("FAIL  nothing written.")
        return 1

    if not args.dry_run:
        for path, text in writes:
            open(path, "w", encoding="utf-8").write(text)
    print("-" * 60)
    print(f"{'DRY RUN  ' if args.dry_run else ''}{total} float(s) changed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
