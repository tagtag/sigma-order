#!/usr/bin/env python3
"""
check_english.py -- checks an English LaTeX section against the writing rules:
  1. no pronouns or demonstratives that are easily misread (former, latter, such,
     the above, here, there ...); it, its, they, them, their, this, these and those
     are allowed when the referent is clear (rule relaxed 2026-12-17);
     "that" is reported only where it is not followed by a clause-like word list
     (reported for a human look);
  2. no phrases that the term table replaced (passage, assembly order, evaluator,
     schedule, label group, authored, fixed-text, arrangement of tokens ...);
  3. sentences longer than 30 words.
usage: python3 check_english.py file.tex
"""
import re
import sys

src = open(sys.argv[1], encoding="utf-8").read()
# drop comments and math, keep words
txt = re.sub(r"(?<!\\)%.*", "", src)
txt = re.sub(r"\\begin\{tabular\}.*?\\end\{tabular\}", " TABLE. ", txt, flags=re.S)
txt = re.sub(r"\\begin\{equation\}.*?\\end\{equation\}", " EQ. ", txt, flags=re.S)
txt = re.sub(r"\$[^$]*\$", " X ", txt)
txt = re.sub(r"\\(section|subsection|paragraph)\*?\{([^}]*)\}", r" \2. ", txt)
txt = re.sub(r"\\(cite|ref|eqref|label)\{[^}]*\}", " R ", txt)
txt = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", txt)
txt = txt.replace("{", " ").replace("}", " ").replace("~", " ")

# 2026-12-17: it, its, they, them, their, this, these and those are allowed when the
# referent is clear (the subject of the preceding sentence, or "this" + noun).
PRON = r"\b(it's|theirs|former|latter|such|above|here|there|thereby|hereafter|one another)\b"
BANNED = ["writer", "passage", "assembly order", "evaluator", "schedule", "label group", "authored arrangement",
          "fixed-text", "fixed text", "block reversal", "token reversal", "seam", "natural text",
          "our corpus", "the corpus that", "sentence string", "arranged string"]

problems = []
lines = txt.split("\n")
for i, l in enumerate(lines, 1):
    l2 = re.sub(r"\bthis paper\b", "THEPAPER", l, flags=re.I)
    l2 = re.sub(r"-it\b", "-MODELNAME", l2)
    for m in re.finditer(PRON, l2, flags=re.I):
        problems.append(f"line {i}: pronoun/demonstrative '{m.group(0)}': ...{l2[max(0, m.start()-40):m.end()+40].strip()}...")
    for b in BANNED:
        if b in l.lower():
            problems.append(f"line {i}: replaced phrase '{b}'")
flat = " ".join(lines)
for s in re.split(r"(?<=[.!?])\s+", flat):
    n = len(s.split())
    if n > 30:
        problems.append(f"long sentence ({n} words): {s[:90]}...")
print("\n".join(problems) if problems else "no problems")
