r"""Two columns: the six things still wider than a column.

After the floats span both columns, six boxes still overflow, and none is a
float.  Four are displays that set two formulae side by side with \qquad,
which a 230pt column cannot hold.  Two are tabulars typeset in running text
rather than in a float, introduced by the sentence just above them, so they
cannot be made to float without separating them from it.

  Eq. (ensembleread)/(fixedtextread)   label and formula share a line; the
                                       label moves above the formula
  Eq. (pair)                           two definitions side by side; stacked
  Eq. (wrec)                           two definitions side by side; stacked
  Eq. (glauber)                        \dfrac and a long case condition
  the Delta/sigma comparison           set across both columns, in place
  the evaluator inventory              set across both columns, in place

The last two use the strip environment of cuted.sty, which typesets
full-width material where it stands in a two-column document.  That keeps
each table under the sentence that introduces it, which a float would not.
A third centred tabular in this file fits a column and is left alone.

Nothing here changes what any of them says.

Run from the directory holding main.tex, after fix_apply_floats.py.
Idempotent.

    python3 -I fix_apply_narrow.py [--dry-run]
"""

import argparse
import os
import sys

EDITS = [
    # ---- the two readings: label above formula -------------------------
    ("\\begin{align}\n"
     "\\textit{the ensemble reading:}\\quad\n"
     "  &\\mathbb{E}_{P_c}\\!\\left[\\log \\frac{P(x)}{P(Rx)}\\right] "
     "\\;\\ge\\; 0 ,\n"
     "  \\label{eq:ensembleread}\\\\[2pt]\n"
     "\\textit{the fixed-text reading:}\\quad\n"
     "  &\\log \\frac{P(x)}{P(Rx)} \\quad \\text{for a single } x ,\n"
     "   \\text{ with no average taken.}\n"
     "  \\label{eq:fixedtextread}\n"
     "\\end{align}\n",

     "\\begin{align}\n"
     "&\\textit{the ensemble reading:} \\notag\\\\\n"
     "&\\qquad \\mathbb{E}_{P_c}\\!\\left[\\log \\frac{P(x)}{P(Rx)}\\right] "
     "\\;\\ge\\; 0 ,\n"
     "  \\label{eq:ensembleread}\\\\[2pt]\n"
     "&\\textit{the fixed-text reading:} \\notag\\\\\n"
     "&\\qquad \\log \\frac{P(x)}{P(Rx)} \\quad "
     "\\text{for a single } x ,\n"
     "   \\text{ no average taken.}\n"
     "  \\label{eq:fixedtextread}\n"
     "\\end{align}\n",
     "the two readings"),

    # ---- Eq. (pair): stack the two definitions -------------------------
    ("\\Delta_S(\\pi) = \\frac{S(x_\\pi) - S(x_{\\pi\\circ\\mathrm{rev}})}{L},\n"
     "\\qquad\n"
     "\\Delta_S(\\pi\\circ\\mathrm{rev})\n"
     "  = \\frac{S(x_{\\pi\\circ\\mathrm{rev}}) - S(x_\\pi)}{L} ,\n",

     "\\begin{aligned}\n"
     "\\Delta_S(\\pi) &= \\frac{S(x_\\pi) "
     "- S(x_{\\pi\\circ\\mathrm{rev}})}{L},\\\\\n"
     "\\Delta_S(\\pi\\circ\\mathrm{rev})\n"
     "  &= \\frac{S(x_{\\pi\\circ\\mathrm{rev}}) - S(x_\\pi)}{L} ,\n"
     "\\end{aligned}\n",
     "Eq. (pair)"),

    # ---- Eq. (glauber): no \dfrac, shorter condition -------------------
    ("    \\dfrac{1}{L}\\, p_\\theta\\!\\left(y_k \\mid x_{-k}\\right)\n"
     "      & \\text{if $x$ and $y$ differ at site $k$ alone},\\\\[1.8ex]\n",

     "    \\frac{1}{L}\\, p_\\theta(y_k \\mid x_{-k})\n"
     "      & \\text{$x,y$ differ at $k$ alone},\\\\[1.2ex]\n",
     "Eq. (glauber)"),

    # ---- Eq. (wrec): stack the two definitions -------------------------
    ("w_{\\mathrm{rec}}(x \\to y) \\;=\\; \\frac{1}{L}\\, "
     "p_Q(y_k \\mid x_{-k}) ,\n"
     "\\qquad\n"
     "p_Q(y_k \\mid x_{-k}) \\;=\\;\n"
     "  \\frac{Q(x_{-k}, y_k)}{\\sum_{v} Q(x_{-k}, v)} .\n",

     "\\begin{aligned}\n"
     "w_{\\mathrm{rec}}(x \\to y) &\\;=\\; \\frac{1}{L}\\, "
     "p_Q(y_k \\mid x_{-k}) ,\\\\\n"
     "p_Q(y_k \\mid x_{-k}) &\\;=\\;\n"
     "  \\frac{Q(x_{-k}, y_k)}{\\sum_{v} Q(x_{-k}, v)} .\n"
     "\\end{aligned}\n",
     "Eq. (wrec)"),
]

# the two centred tabulars, by the column specification that identifies them
STRIP_OPENERS = [
    ("\\begin{center}\n\\begin{tabular}{lll}\n",
     "\\begin{strip}\n\\centering\n\\small\n\\begin{tabular}{lll}\n",
     "the Delta/sigma comparison"),
    ("\\begin{center}\n\\begin{tabular}{llll}\n",
     "\\begin{strip}\n\\centering\n\\small\n\\begin{tabular}{llll}\n",
     "the evaluator inventory"),
]

PKG_OLD = "\\usepackage{microtype}\n"
PKG_NEW = ("\\usepackage{microtype}\n"
           "% full-width material in place, for the two tabulars that are\n"
           "% introduced by the sentence above them and so cannot float\n"
           "\\usepackage{cuted}\n")


def to_strip(text):
    """Convert each named centred tabular into a full-width strip."""
    notes = []
    for old, new, label in STRIP_OPENERS:
        if new in text:
            notes.append(("skip", label))
            continue
        if text.count(old) != 1:
            return None, notes + [("MISS", label)]
        start = text.index(old)
        end = text.index("\\end{center}", start)
        block = text[start:end] + "\\end{strip}"
        block = block.replace(old, new, 1)
        text = text[:start] + block + text[end + len("\\end{center}"):]
        notes.append(("apply", label))
    return text, notes


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    print("two columns: the six boxes still wider than a column")
    print("-" * 60)
    path = os.path.join(args.root, "main.tex")
    if not os.path.isfile(path):
        print(f"  MISS  {path} not found")
        return 1
    text = open(path, encoding="utf-8").read()

    made = skipped = 0
    for old, new, label in EDITS:
        if new in text:
            print(f"  skip  {label:<30} already applied")
            skipped += 1
            continue
        if text.count(old) != 1:
            print(f"  MISS  {label:<30} occurs {text.count(old)} times")
            print("-" * 60)
            print("FAIL  nothing written.")
            return 1
        text = text.replace(old, new, 1)
        print(f"  apply {label:<30}")
        made += 1

    if PKG_NEW in text:
        print(f"  skip  {'cuted.sty':<30} already loaded")
        skipped += 1
    elif text.count(PKG_OLD) == 1:
        text = text.replace(PKG_OLD, PKG_NEW, 1)
        print(f"  apply {'cuted.sty':<30}")
        made += 1
    else:
        print(f"  MISS  {'cuted.sty':<30} no unique place to load it")
        print("-" * 60)
        print("FAIL  nothing written.")
        return 1

    text, notes = to_strip(text)
    if text is None:
        for verb, label in notes:
            print(f"  {verb:<5} {label}")
        print("-" * 60)
        print("FAIL  nothing written.")
        return 1
    for verb, label in notes:
        print(f"  {verb:<5} {label:<30}")
        made += verb == "apply"
        skipped += verb == "skip"

    if not args.dry_run:
        open(path, "w", encoding="utf-8").write(text)
    print("-" * 60)
    print(f"{'DRY RUN  ' if args.dry_run else ''}{made} applied, "
          f"{skipped} already in place.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
