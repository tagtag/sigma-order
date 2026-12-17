#!/usr/bin/env python3
"""
check_numbers.py -- every number in the paper's LaTeX source must appear, after
rounding, among the numbers printed in the logs of the verification set.

usage (from correction/): python3 check_numbers.py logs figures -- ../paper_v5/*.tex

A number of the text with d decimals matches a number x of the logs when x
rounded to d decimals equals it (sign included).  A percentage p% also matches
x when 100 x rounds to p.  m x 10^{e} matches when a number of the logs equals
it to the precision of m.  Integers below 100 are not checked (counts such as
4 sentences or 24 arrangements).  Numbers inside \\cite, \\ref, \\label, \\url,
\\input, \\includegraphics, environment names and comments are skipped.
Prints every number that matches nothing, with its context, for a person to
check by hand (Table 1's model sizes, years and the like are expected there).
"""
import re, sys, glob, os, math

args = sys.argv[1:]
k = args.index("--")
logdirs, texs = args[:k], args[k + 1:]

NUM = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")
logvals = []
for d in logdirs:
    files = [d] if os.path.isfile(d) else glob.glob(os.path.join(d, "**", "*"), recursive=True)
    for f in files:
        if not os.path.isfile(f) or not f.endswith((".log", ".tsv", ".txt", ".csv")):
            continue
        logvals.extend(NUM.findall(open(f, errors="replace").read()))
from decimal import Decimal, ROUND_HALF_UP, ROUND_HALF_EVEN, InvalidOperation, getcontext
getcontext().prec = 200
logdec = set()
for tok in logvals:
    try:
        x = Decimal(tok)
        if x.is_finite() and -60 < x.adjusted() < 60:
            logdec.add(x)
    except (InvalidOperation, ArithmeticError):
        pass
def q(x, d, mode):
    return x.quantize(Decimal(1).scaleb(-d), rounding=mode)
print(f"# {len(logdec)} numbers read from the logs")

R, P, S = {}, {}, {}
for d in range(0, 6):
    R[d] = {q(x, d, m) for x in logdec for m in (ROUND_HALF_UP, ROUND_HALF_EVEN)}
for d in range(0, 4):
    P[d] = {q(100 * x, d, m) for x in logdec for m in (ROUND_HALF_UP, ROUND_HALF_EVEN)}
for x in logdec:
    if x != 0:
        e = x.adjusted()
        for d in range(0, 4):
            for m in (ROUND_HALF_UP, ROUND_HALF_EVEN):
                S.setdefault(d, set()).add((e, q(x.scaleb(-e), d, m)))

def match_dec(t, d):
    return d in R and Decimal(t) in R[d]

def match_pct(p, d):
    return match_dec(p, d) or (d in P and Decimal(p) in P[d])

def match_sci(m, e, d):
    # normalise m x 10^e (e.g. 0.9 x 10^-3 -> 9.0 x 10^-4)
    x = Decimal(m).scaleb(e)
    if x == 0:
        return False
    e2 = x.adjusted()
    d2 = d + (e - e2) if Decimal(m).adjusted() != 0 else d
    return d2 in S and (e2, q(x.scaleb(-e2), max(d2, 0), ROUND_HALF_UP)) in S[max(d2, 0)]

SKIP = re.compile(r"\\(cite|ref|eqref|label|url|input|includegraphics|begin|end|bibliography\w*|hspace|vspace)\*?(\[[^]]*\])*\{[^}]*\}")
SCI = re.compile(r"([-+]?\d+(?:\.\d+)?)\s*\{?\\times\}?\s*10\^\{?(-?\d+)\}?")
PLAIN = re.compile(r"(?<![\w.^{])([-+]?\d+(?:\.\d+)?)(\\%)?(?![\w.]|\})")

bad = 0
for f in texs:
    for ln, line in enumerate(open(f), 1):
        line = re.sub(r"(?<!\\)%.*", "", line)
        line = SKIP.sub(" ", line)
        line = line.replace("$", " ").replace("−", "-").replace("--", " ")
        for m in SCI.finditer(line):
            mant, e = m.group(1), int(m.group(2))
            d = len(mant.split(".")[1]) if "." in mant else 0
            am = mant.lstrip("+-")
            if not match_sci(am, e, d) and not match_sci("-" + am, e, d):
                bad += 1
                print(f"{os.path.basename(f)}:{ln}: {m.group(0)}   | {line.strip()[:110]}")
        rest = SCI.sub(" ", line)
        for m in PLAIN.finditer(rest):
            s, pct = m.group(1), m.group(2)
            v = s.lstrip("+")
            d = len(s.split(".")[1]) if "." in s else 0
            if d == 0 and abs(float(v)) < 100:
                continue
            ok = match_pct(v, d) if pct else match_dec(v, d)
            if not ok and not s.startswith(("+", "-")):
                ok = match_dec("-" + v, d) if not pct else False
            if not ok:
                bad += 1
                print(f"{os.path.basename(f)}:{ln}: {s}{'%' if pct else ''}   | {line.strip()[:110]}")
print(f"# {bad} numbers not found in the logs")
