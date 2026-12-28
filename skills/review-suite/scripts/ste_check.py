#!/usr/bin/env python3
"""Find frequent errors against the ASD-STE100 writing rules in a fix guide.

Usage: python3 ste_check.py GUIDE.md [--terms booking,training]
Use --terms for project nouns that end in -ing. Text in double quotes is ignored.
Numbered lines count as procedure (20 words), other text as description (25 words).
This is an aid. It does not contain the official STE dictionary.
"""
import re
import sys

AVOID = {
    "should": "must", "may": "can", "might": "can", "could": "can", "would": "",
    "shall": "must", "ensure": "make sure", "utilize": "use", "perform": "do",
    "via": "through", "prior": "before", "in order to": "to", "verify": "make sure",
    "commence": "start", "terminate": "stop", "however": "but", "therefore": "thus",
    "appropriate": "correct", "leverage": "use", "carry out": "do", "etc": "",
    "simply": "", "just": "", "please": "", "whilst": "while", "upon": "when",
    "attempt": "try", "require": "must have", "requires": "must have", "obtain": "get",
    "modify": "change", "additional": "more", "numerous": "many",
}
ING_OK = {"string", "during", "missing", "pending", "setting", "settings", "thing",
          "warning", "loading", "following", "ongoing", "mapping", "nothing", "spring",
          "something", "everything", "bring", "monitoring", "finding", "writing"}
PASSIVE = re.compile(r"\b(?:is|are|was|were|be|been)\s+(?:not\s+)?(\w+ed|sent|made|done|kept|"
                     r"given|taken|written|shown|found|read)\b", re.I)


def sentences(text):
    text = re.sub(r"`[^`]*`", "CODE", text)
    text = re.sub(r'"[^"]*"', "QUOTE", text)
    text = re.sub(r"\]\([^)]*\)", "]", text).replace("**", "")
    return [s.strip() for s in re.split(r"(?<=[.!?:])\s+", text) if s.strip()]


def check(text, procedure):
    """Return (problems, advice) for one block of text."""
    limit = 20 if procedure else 25
    problems, advice = [], []
    parts = sentences(text)
    if not procedure and len(parts) > 6:
        problems.append(f"paragraph has {len(parts)} sentences (maximum 6)")
    for s in parts:
        if "ASD-STE100 writing rules" in s:
            continue
        words = re.findall(r"[A-Za-z0-9_'’/-]+", s)
        low = s.lower()
        if len(words) > limit:
            problems.append(f"{len(words)} words (maximum {limit}): {s}")
        for bad, good in AVOID.items():
            if re.search(rf"\b{bad}\b", low):
                problems.append(f'"{bad}"' + (f' -> "{good}"' if good else "") + f": {s}")
        if re.search(r"\b\w+(?:n['’]t|['’](?:ll|re|ve))\b|\b(?:it|that)['’]s\b", low):
            problems.append(f"contraction: {s}")
        if ";" in s:
            problems.append(f"semicolon: {s}")
        for w in re.findall(r"\b[a-z]+ing\b", s):
            if w not in ING_OK:
                problems.append(f'-ing form "{w}": {s}')
        if PASSIVE.search(s):
            (problems if procedure else advice).append(f"possible passive: {s}")
    return problems, advice


def main():
    if len(sys.argv) == 4 and sys.argv[2] == "--terms":
        ING_OK.update(t.strip().lower() for t in sys.argv[3].split(","))
    elif len(sys.argv) != 2:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as handle:
        lines = handle.read().splitlines()
    fenced, total = False, 0
    for number, line in enumerate(lines, 1):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or not line.strip() or line.lstrip().startswith(("#", "|")):
            continue
        step = re.match(r"\s*\d+[.)]\s+", line)
        text = line[step.end():] if step else re.sub(r"^\s*[-*]\s+", "", line)
        problems, advice = check(text, bool(step))
        total += len(problems)
        for p in problems:
            print(f"{number}: ERROR {p}")
        for a in advice:
            print(f"{number}: advice {a}")
    print(f"{total} errors")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
