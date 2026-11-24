#!/usr/bin/env python3
"""What the built PDF shows, as opposed to what the source says.

check_paper.py reads the LaTeX source.  Three things reach the reader only
after a build: a macro's value, a table's contents, and anything written as
a reference to either.  A PDF built before make_tables.py was re-run
therefore passes every source check while showing old numbers.  That is not
hypothetical here: correcting the midrank grid to 1/(2n!) moved \\GridK from
24 to 48 and \\CausalCompStepsMax from 2 to 4, and for several builds the
source was right while tables/ was not.

Nothing in the verification set looked at the PDF's own text.  This does.

  [1] FAIL  main.pdf is older than a source file or a table it is built
            from.  Then the PDF does not show what the source says, and
            every other check in this file is being run on the wrong
            document.
  [2] FAIL  the title in \\title{} is not in the PDF's text.
  [3] FAIL  a word some withdrawal removed, with a budget of 0, is in the
            PDF's text.
      WARN  a word with a budget of n appears more than n times.  The PDF
            carries the references, which the source check strips, so a
            count over budget here is a thing to look at, not a verdict.
  [4] WARN  a macro whose value is a distinctive number is defined but its
            value is nowhere in the PDF's text.  Either it is retired and
            the definition should go, or it was meant to be printed and is
            not.

[1] reads modification times, so copying the tree with plain cp (which
resets them) makes it cry wolf until the next build.  cp -p, or a rebuild,
settles it.

Needs poppler's pdftotext.  Without it [2]-[4] are skipped and say so; [1]
still runs.

    python3 -I check_pdf_text.py
    python3 -I check_pdf_text.py --pdf main.pdf --src main.tex --tables tables

Exit status is 1 if anything FAILed, 0 otherwise.
"""

import argparse
import glob
import os
import re
import subprocess
import sys

FAILURES = []
WARNINGS = []


def fail(tag, msg):
    FAILURES.append((tag, msg))
    print(f"  FAIL  [{tag}] {msg}")


def warn(tag, msg):
    WARNINGS.append((tag, msg))
    print(f"  warn  [{tag}] {msg}")


def ok(tag, msg):
    print(f"  ok    [{tag}] {msg}")


# ---------------------------------------------------------------- extraction

def pdf_text(pdf):
    """The PDF's text, or None if pdftotext is not here.

    Normalises the dashes a PDF font uses for a minus sign back to ASCII so
    that a macro value of -0.0295 can be looked for as written.
    """
    try:
        out = subprocess.run(["pdftotext", pdf, "-"],
                             capture_output=True, text=True)
    except FileNotFoundError:
        return None
    if out.returncode != 0:
        return None
    txt = out.stdout
    for dash in ("\u2212", "\u2013", "\u2014", "\u2010", "\u2011"):
        txt = txt.replace(dash, "-")
    return txt


def flatten(txt):
    return re.sub(r"\s+", " ", txt)


def title_of(src_text):
    """The argument of \\title{}, brace-matched, with LaTeX taken out."""
    i = src_text.find("\\title{")
    if i < 0:
        return None
    j = i + len("\\title{")
    depth = 1
    while j < len(src_text) and depth:
        if src_text[j] == "{":
            depth += 1
        elif src_text[j] == "}":
            depth -= 1
        j += 1
    body = src_text[i + len("\\title{"):j - 1]
    body = re.sub(r"\\\\", " ", body)
    body = re.sub(r"\\[A-Za-z]+\s*", "", body)
    return re.sub(r"\s+", " ", body).strip()


def macros_of(path):
    vals = {}
    if not os.path.isfile(path):
        return vals
    for line in open(path, encoding="utf-8"):
        m = re.match(r"\\newcommand\{\\([A-Za-z]+)\}\{(.*)\}\s*$", line)
        if m:
            vals[m.group(1)] = m.group(2)
    return vals


def withdrawn_rules(path):
    rules = []
    if not os.path.isfile(path):
        return rules
    for line in open(path, encoding="utf-8"):
        m = re.match(r"%\s*withdrawn-prose:\s*(.+?)\|(.*?)\|(.*?)\|(.*)$",
                     line)
        if m:
            rules.append(tuple(g.strip() for g in m.groups()))
    return rules


def distinctive(value):
    """A macro value specific enough that finding it means something.

    A bare integer is no use: 24 is on every other page as a page number or
    a sample size.  A decimal of four characters or more is not.
    """
    return bool(re.fullmatch(r"-?\d+\.\d+", value)) and len(value) >= 4


# -------------------------------------------------------------------- checks

def check_freshness(pdf, src, tables_dir, section_glob):
    if not os.path.isfile(pdf):
        fail("fresh", f"{pdf} does not exist; build it first.")
        return False
    pdf_t = os.path.getmtime(pdf)
    newer = []
    inputs = [src] + sorted(glob.glob(section_glob))
    inputs += sorted(glob.glob(os.path.join(tables_dir, "*.tex")))
    for f in inputs:
        if os.path.isfile(f) and os.path.getmtime(f) > pdf_t:
            newer.append(os.path.basename(f))
    if newer:
        fail("fresh",
             "%s is older than %d of its inputs (%s).  Re-run "
             "make_tables.py and build_paper.sh; until then this PDF shows "
             "numbers the source has already moved past."
             % (pdf, len(newer), ", ".join(newer[:6])
                + (" ..." if len(newer) > 6 else "")))
        return False
    ok("fresh", f"{pdf} is newer than all {len(inputs)} inputs.")
    return True


def check_title(flat, src_text):
    t = title_of(src_text)
    if t is None:
        fail("title", "no \\title{} in the source.")
        return
    if t in flat:
        ok("title", "the title in \\title{} is in the PDF.")
    else:
        fail("title",
             "the title in \\title{} is not in the PDF's text.  Looked for: "
             + t[:90] + ("..." if len(t) > 90 else ""))


def check_withdrawn(flat, rules):
    if not rules:
        warn("withdrawn", "no withdrawn-prose rules in macros.tex.")
        return
    for word, budget, group, why in rules:
        if budget == "-":
            continue
        n = len(re.findall(r"\b" + re.escape(word) + r"\b", flat, re.I))
        if budget == "0" and n:
            fail("withdrawn",
                 '"%s" is in the PDF %d time(s).  %s withdrew it and allows '
                 "none: %s." % (word, n, group[0].upper() + group[1:], why))
        elif n > int(budget):
            warn("withdrawn",
                 '"%s" is in the PDF %d time(s), budget %s.  The PDF carries '
                 "the references and the source check does not, so look "
                 "before acting." % (word, n, budget))
        else:
            ok("withdrawn", f'"{word}" within budget ({n} of {budget}).')


def check_macro_values(flat, vals):
    dist = {k: v for k, v in vals.items() if distinctive(v)}
    if not dist:
        warn("macros", "no distinctive numeric macros found.")
        return
    missing = sorted(k for k, v in dist.items() if v not in flat)
    if not missing:
        ok("macros", f"all {len(dist)} distinctive macro values are in the PDF.")
        return
    warn("macros",
         "%d of %d distinctive macro values are nowhere in the PDF: %s.  "
         "Each is either retired, and its definition should go, or meant to "
         "be printed and is not."
         % (len(missing), len(dist), ", ".join(missing)))


# ---------------------------------------------------------------------- main

def run(pdf, src, tables_dir, section_glob):
    print(f"check_pdf_text.py: {pdf}")
    print("-" * 66)
    fresh = check_freshness(pdf, src, tables_dir, section_glob)
    txt = pdf_text(pdf) if os.path.isfile(pdf) else None
    if txt is None:
        warn("reader",
             "no pdftotext (poppler-utils), or it could not read the PDF; "
             "the text checks are skipped.")
    else:
        flat = flatten(txt)
        src_text = open(src, encoding="utf-8").read() if os.path.isfile(src) else ""
        check_title(flat, src_text)
        check_withdrawn(flat, withdrawn_rules(os.path.join(tables_dir,
                                                           "macros.tex")))
        check_macro_values(flat, macros_of(os.path.join(tables_dir,
                                                        "macros.tex")))
    print("-" * 66)
    print(f"{len(FAILURES)} failure(s), {len(WARNINGS)} warning(s).")
    if not fresh:
        print("The freshness check failed, so treat the rest as provisional.")
    return 1 if FAILURES else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", default="main.pdf")
    ap.add_argument("--src", default="main.tex")
    ap.add_argument("--tables", default="tables")
    ap.add_argument("--sections", default="sec_*.tex")
    args = ap.parse_args()
    return run(args.pdf, args.src, args.tables, args.sections)


if __name__ == "__main__":
    sys.exit(main())
