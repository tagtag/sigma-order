#!/usr/bin/env python3
"""
check_terms.py -- report symbols and named terms in CLAIMS.md that are used
but not defined in its term tables (section 0), or used before their definition.
Defined = the first cell of a row in a table under "## 0." (split on 、).
Candidates checked: Latin/Greek symbols (σ, Δ_block, P_l2r, x̃, L, r, z ...),
numbered labels (①, ②-A, 2-T ...), and every defined term itself.
usage: python3 check_terms.py CLAIMS.md
"""
import re, sys
s = open(sys.argv[1], encoding="utf-8").read()
lines = s.split("\n")
start = next(i for i, l in enumerate(lines) if l.startswith("## 0."))
end = next(i for i, l in enumerate(lines) if l.startswith("## A."))
terms_end = next(i for i, l in enumerate(lines) if l.startswith("## 0b"))
# text without the last column (出どころ) of the term tables
body = []
for i, l in enumerate(lines):
    if start <= i < terms_end and l.startswith("| ") and l.count("|") in (4, 5):
        c = l.split("|")
        body.append("|".join([c[0], c[1], c[3]] if len(c) == 6 else c[:3]))
    else:
        body.append(l)
defined = {}
for i in range(start, end):
    l = lines[i]
    if l.startswith("| ") and not l.startswith("| ---") and not l.startswith("| 言葉") and l.count("|") in (4, 5) and i < terms_end:
        for t in l.split("|")[1].strip().split("、"):
            t = t.strip()
            if t and t not in defined:
                defined[t] = i
# symbols used anywhere
sym = set(re.findall(r"(?<![A-Za-z0-9_\-])(?:[σΔ][A-Za-z_]*|P_[a-z0-9]+|x̃(?:_[a-z]+)?|x|L|r|z)(?![A-Za-z0-9_])", "\n".join(body)))
labels = set(re.findall(r"①|②-A|②-B|2-T|2-S", s))
problems = []
INLINE = {"σ_block", "σ_token"}   # 沙川の記号: Δ_block、Δ_token の項目の中で関係を定義
for t in sorted((sym | labels | set(defined)) - INLINE):
    uses = [i for i, l in enumerate(body) if re.search(r"(?<![A-Za-z0-9_\-])" + re.escape(t) + r"(?![A-Za-z0-9_])", l)]
    if not uses:
        continue
    first = uses[0]
    if t not in defined:
        # defined inside another entry's text is acceptable only if noted below
        problems.append(f"NOT IN TERM TABLE: {t!r} (first used line {first+1})")
    elif first < defined[t] and not (lines[first].startswith(("根拠", "この表", "| 言葉"))) and not (lines[first].startswith("| " + t)):
        problems.append(f"USED BEFORE DEFINITION: {t!r} used line {first+1}, defined line {defined[t]+1}")
# the numbering table of section 0b (番号) also defines ①, ②-A, ②-B
nb = next(i for i, l in enumerate(lines) if l.startswith("| 番号 |"))
nums = {lines[i].split("|")[1].strip(): i for i in range(nb + 2, nb + 5)}
problems = [q for q in problems if not any(q.startswith(f"NOT IN TERM TABLE: {n!r}") and int(q.split("line ")[1].rstrip(")")) - 1 >= nums[n] for n in nums)]
# phrases that look like terms but are not defined; never to be used
BANNED = ["並べ方のトークン列", "文章の先頭", "空白付き", "空白なしのトークン", "継ぎ目", "塊", "本番のコーパス", "沙川のやり方", "区切り直し", "普通"]
for b in BANNED:
    for i, l in enumerate(body):
        if b in l:
            problems.append(f"BANNED PHRASE: {b!r} line {i+1}")
for i, l in enumerate(body):
    if re.search("先頭空白(?!を付け)", l):
        problems.append(f"BARE 先頭空白 (use 先頭空白を付けた… / 先頭空白を付ける) line {i+1}")
print("\n".join(problems) if problems else "no problems")
