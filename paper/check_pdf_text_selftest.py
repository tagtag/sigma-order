#!/usr/bin/env python3
"""Does check_pdf_text.py catch what it claims to?

The checks it runs are text operations on the PDF's extracted text and on
tables/macros.tex, so they can be driven from fixtures without a PDF and
without model weights.  Each case states what it puts in and which check
must speak.

    python3 -I check_pdf_text_selftest.py

Exit status is 1 if any case fails.
"""

import contextlib
import io
import os
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_pdf_text as C                                   # noqa: E402


def reset():
    C.FAILURES = []
    C.WARNINGS = []


def tags(bucket):
    return sorted({t for t, _ in bucket})


CASES = []


def case(name):
    def deco(fn):
        CASES.append((name, fn))
        return fn
    return deco


# ------------------------------------------------------------------- title

@case("title present")
def _():
    reset()
    src = r"\title{Reversing the text is not reversing the path:\\" "\n" \
          r"\large a fixed-text measure without a zero}" "\n"
    flat = ("Reversing the text is not reversing the path: a fixed-text "
            "measure without a zero Y.-H. Taguchi")
    C.check_title(flat, src)
    return not C.FAILURES, "no failure expected"


@case("title missing from PDF")
def _():
    reset()
    src = r"\title{Reversing the text is not reversing the path}" "\n"
    flat = "Authored order dominates fixed-text entropy production"
    C.check_title(flat, src)
    return tags(C.FAILURES) == ["title"], "title failure expected"


@case("title absent from source")
def _():
    reset()
    C.check_title("anything", "no title here")
    return tags(C.FAILURES) == ["title"], "title failure expected"


# -------------------------------------------------------------- withdrawn

RULES = [
    ("bert-large", "0", "the pseudo-log-likelihood comparison", "why"),
    ("pseudo-log-likelihood", "1", "the same comparison", "why"),
    ("flat", "-", "the saturation argument", "carried elsewhere"),
]


@case("withdrawn word with budget 0 present")
def _():
    reset()
    C.check_withdrawn("we also ran BERT-large on the same corpus", RULES)
    return tags(C.FAILURES) == ["withdrawn"], "withdrawn failure expected"


@case("withdrawn word with budget 0 absent")
def _():
    reset()
    C.check_withdrawn("the pseudo-log-likelihood appears once", RULES)
    return not C.FAILURES, "no failure expected"


@case("budget exceeded warns, does not fail")
def _():
    reset()
    C.check_withdrawn("pseudo-log-likelihood and pseudo-log-likelihood", RULES)
    return (not C.FAILURES) and tags(C.WARNINGS) == ["withdrawn"], \
        "warning, not failure"


@case("budget of - is skipped")
def _():
    reset()
    C.check_withdrawn("flat flat flat flat", RULES)
    return not C.FAILURES, "a budget of - is another check's business"


# ----------------------------------------------------------------- macros

@case("distinctive values recognised")
def _():
    good = ["0.0208", "-0.0295", "14.0", "-1.2102"]
    bad = ["24", "48", "7.0", "", "n/a", "2"]
    return (all(C.distinctive(v) for v in good)
            and not any(C.distinctive(v) for v in bad)), \
        "decimals of four characters or more, nothing else"


@case("macro value absent warns")
def _():
    reset()
    vals = {"GridStep": "0.0208", "Retired": "-1.2102"}
    C.check_macro_values("the grid is 0.0208 wide", vals)
    return (not C.FAILURES) and tags(C.WARNINGS) == ["macros"], \
        "warning naming the absent macro"


@case("all macro values present")
def _():
    reset()
    vals = {"GridStep": "0.0208", "GridK": "48"}
    C.check_macro_values("step 0.0208 over 48 cells", vals)
    return not (C.FAILURES or C.WARNINGS), "48 is not distinctive; 0.0208 is"


# -------------------------------------------------------------- freshness

@case("PDF newer than its inputs")
def _():
    reset()
    d = tempfile.mkdtemp()
    try:
        tbl = os.path.join(d, "tables")
        os.mkdir(tbl)
        for p, t in ((os.path.join(d, "main.tex"), 1000),
                     (os.path.join(tbl, "macros.tex"), 1000),
                     (os.path.join(d, "main.pdf"), 2000)):
            open(p, "w").write("x")
            os.utime(p, (t, t))
        fresh = C.check_freshness(os.path.join(d, "main.pdf"),
                                  os.path.join(d, "main.tex"),
                                  tbl, os.path.join(d, "sec_*.tex"))
        return fresh and not C.FAILURES, "no failure expected"
    finally:
        shutil.rmtree(d)


@case("a table newer than the PDF")
def _():
    reset()
    d = tempfile.mkdtemp()
    try:
        tbl = os.path.join(d, "tables")
        os.mkdir(tbl)
        for p, t in ((os.path.join(d, "main.tex"), 1000),
                     (os.path.join(tbl, "macros.tex"), 3000),
                     (os.path.join(d, "main.pdf"), 2000)):
            open(p, "w").write("x")
            os.utime(p, (t, t))
        fresh = C.check_freshness(os.path.join(d, "main.pdf"),
                                  os.path.join(d, "main.tex"),
                                  tbl, os.path.join(d, "sec_*.tex"))
        return (not fresh) and tags(C.FAILURES) == ["fresh"], \
            "this is the failure the file exists for"
    finally:
        shutil.rmtree(d)


@case("no PDF at all")
def _():
    reset()
    d = tempfile.mkdtemp()
    try:
        fresh = C.check_freshness(os.path.join(d, "main.pdf"),
                                  os.path.join(d, "main.tex"),
                                  d, os.path.join(d, "sec_*.tex"))
        return (not fresh) and tags(C.FAILURES) == ["fresh"], \
            "a missing PDF is a freshness failure"
    finally:
        shutil.rmtree(d)


def main():
    print("check_pdf_text_selftest.py")
    print("-" * 66)
    bad = 0
    for name, fn in CASES:
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                good, why = fn()
        except Exception as exc:                       # noqa: BLE001
            good, why = False, f"raised {exc!r}"
        print(f"  {'PASS' if good else 'FAIL'}  {name:<38} {why}")
        bad += not good
    reset()
    print("-" * 66)
    print(f"{len(CASES) - bad}/{len(CASES)} passed.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
