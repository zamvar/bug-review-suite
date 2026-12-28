#!/usr/bin/env python3
"""Copy code proof from source files, and check the proof in a report.

  python3 proof.py show src/app.js:10-14 --mark 12 --note "No owner check"
  python3 proof.py check REPORT.md --root . [--root ../other-repo]

"show" prints a proof block to paste into the report. "check" makes sure that every
finding has proof and that every quoted line matches the source. Mask a secret or
personal data in a quoted line with [masked]; the rest of that line is still checked.
"""
import argparse
import re
import sys
from pathlib import Path

REF = re.compile(r"^(.+?):(\d+)(?:-(\d+))?$")
HEAD = re.compile(r"^\*\*Proof:\*\* `([^`]+)`")
LINE = re.compile(r"^([> ]) *(\d+) \|(?: (.*))?$")
SECRET = re.compile(
    r"(?:secret|passw(?:or)?d|token|api[_-]?key|private[_-]?key)\w*['\"]?\s*(?:=>|[:=])\s*"
    r"['\"][^'\"\s]{12,}['\"]|[?&](?:token|key|secret)=\w{8,}|-----BEGIN|AKIA[0-9A-Z]{16}|AIza[\w-]{30,}", re.I)


def parse(ref):
    m = REF.match(ref)
    if not m:
        raise ValueError(f"write the reference as path:line or path:start-end, not {ref}")
    start = int(m[2])
    end = int(m[3] or start)
    if start < 1 or end < start:
        raise ValueError(f"the line range is not correct: {ref}")
    return m[1], start, end


def read(path):
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def show(args):
    path, start, end = parse(args.ref)
    lines = read(Path(args.root[0]) / path)
    if end > len(lines):
        raise ValueError(f"{path} has only {len(lines)} lines")
    marks = {int(n) for n in args.mark.split(",") if n.strip()}
    if marks - set(range(start, end + 1)):
        raise ValueError("--mark contains a line that is outside the range")
    code = lines[start - 1:end]
    if any(SECRET.search(c) for c in code):
        raise ValueError("these lines can contain a secret. Quote them by hand and use [masked]")
    width = len(str(end))
    fence = "````" if any("```" in c for c in code) else "```"
    print(f"**Proof:** `{args.ref}` {args.note}".rstrip() + "\n")
    print(fence + "text")
    for n, c in enumerate(code, start):
        print(f"{'>' if n in marks else ' '} {n:>{width}} | {c.expandtabs(4)}".rstrip())
    print(fence)


def same(quoted, source):
    source = " ".join(source.expandtabs(4).split())
    quoted = " ".join((quoted or "").split())
    pattern = ".+".join(re.escape(p) for p in quoted.split("[masked]"))
    return re.fullmatch(pattern, source) is not None


def check(args):
    errors, blocks = [], 0
    finding, has_proof = None, True
    rows = read(Path(args.ref))
    i = 0
    while i < len(rows):
        if re.match(r"^#{3,5} \d+\. \[", rows[i]):
            if not has_proof:
                errors.append(f"no proof: {finding}")
            finding, has_proof = rows[i].lstrip("# "), False
        m = HEAD.match(rows[i])
        i += 1
        if not m:
            continue
        has_proof, blocks = True, blocks + 1
        try:
            path, start, end = parse(m[1])
        except ValueError as error:
            errors.append(str(error))
            continue
        source = next((Path(r) / path for r in args.root if (Path(r) / path).is_file()), None)
        if source is None:
            errors.append(f"file not found: {path}")
            continue
        lines = read(source)
        while i < len(rows) and not rows[i].startswith("```"):
            if rows[i].startswith(("#", "**Proof")):
                break
            i += 1
        if i >= len(rows) or not rows[i].startswith("```"):
            errors.append(f"no code block after {m[1]}")
            continue
        fence = re.match(r"`+", rows[i])[0]
        i += 1
        seen = []
        while i < len(rows) and rows[i].strip() != fence:
            q = LINE.match(rows[i])
            if not q:
                errors.append(f"{m[1]}: line format is not correct: {rows[i][:60]}")
            else:
                n = int(q[2])
                seen.append(n)
                if n > len(lines) or not same(q[3], lines[n - 1]):
                    errors.append(f"{path}:{n} does not match the source")
                if SECRET.search(q[3] or ""):
                    errors.append(f"{path}:{n} can contain a secret. Use [masked]")
            i += 1
        i += 1
        if seen != list(range(start, end + 1)):
            errors.append(f"{m[1]}: the quoted lines are not the full range")
    if not has_proof:
        errors.append(f"no proof: {finding}")
    for error in errors:
        print("ERROR", error)
    print(f"{blocks} proof blocks, {len(errors)} errors")
    return 1 if errors else 0


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["show", "check"])
    p.add_argument("ref", help="path:start-end for show, the report for check")
    p.add_argument("--root", action="append", help="repository folder (repeat for more than one)")
    p.add_argument("--mark", default="", help="lines that matter, for example 12,14")
    p.add_argument("--note", default="", help="what the lines show")
    args = p.parse_args()
    args.root = args.root or ["."]
    try:
        return show(args) if args.command == "show" else check(args)
    except (OSError, ValueError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
