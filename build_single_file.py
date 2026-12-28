#!/usr/bin/env python3
"""Join the skill files into review-suite-single-file.md, for an LLM without skill folders."""
from pathlib import Path

ROOT = Path(__file__).parent
ORDER = ["review-suite/SKILL.md", "access-review/SKILL.md", "logic-review/SKILL.md", "race-condition-review/SKILL.md",
         "race-condition-review/references/mobile.md", "race-condition-review/references/fixes.md",
         "race-condition-review/references/testing.md", "failure-review/SKILL.md", "data-review/SKILL.md",
         "operations-review/SKILL.md", "contract-review/SKILL.md", "review-suite/references/rules-template.md",
         "review-suite/references/report-format.md", "review-suite/references/fix-guide-format.md"]
INTRO = """# Review suite, single file

Use this file with an LLM that cannot load skill folders. Give it this file, the code to
review and the project's rules, then ask: "Follow this review suite on the attached code."

For the LLM:
- Each part below is one file. When a part tells you to read another file, use the part
  with that name.
- If you cannot run scripts, copy the proof lines exactly, with their real line numbers,
  and say that nobody checked them with a script. Never write code or line numbers from
  memory.
- If you cannot open the repository, review only the code you were given. List what you
  could not see under "Not reviewed".
"""


def main():
    found = {str(p.relative_to(ROOT / "skills").as_posix()) for p in (ROOT / "skills").rglob("*.md")}
    if found != set(ORDER):
        raise SystemExit(f"ORDER does not match the skill files: {sorted(found ^ set(ORDER))}")
    parts = [INTRO]
    for name in ORDER:
        text = (ROOT / "skills" / name).read_text(encoding="utf-8")
        if text.startswith("---\n"):
            text = text.split("---\n", 2)[2]
        parts.append(f"\n---\n\n<!-- FILE: {name} -->\n**File: `{name}`**\n\n{text.strip()}\n")
    (ROOT / "review-suite-single-file.md").write_text("\n".join(parts), encoding="utf-8")
    print("Wrote review-suite-single-file.md")


if __name__ == "__main__":
    main()
