#!/usr/bin/env python3
"""Text a fresh viewer gets from scenario.md (SKILL.md step 7) — cut by a script so nobody leaks the idea by hand.

  python3 panel_text.py <scenario.md>

Prints the section "Place and people" and the one table under "Stages" of assets/scenario-template.md without the column
"What is sung": what is seen and what is written on screen, the way a reel looks in a feed with the sound off. It hides
whole columns only and does not read the text of the cells it shows — song words written into "What is seen" reach the
viewer; keeping them out is the author's job. Exit 1 with the reason on: a missing section, a column the template
does not have, a row whose cell count differs from the header, a table line without its edge «|», a second table.
Never prints the block for the user, "The viewer must understand", the brief, the song or the check.
"""

import re
import sys

SHOWN = ("stage", "what is seen", "captions")  # what a viewer sees with the sound off
HIDDEN = ("what is sung",)  # sound: a viewer of a muted feed does not get it


def section(text, title):
    m = re.search(rf"^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    if not m:
        sys.exit(f"scenario.md has no section «{title}» (assets/scenario-template.md)")
    return re.sub(r"<!--.*?-->", "", m.group(1), flags=re.S).strip()


def split_row(line):
    if "\\|" in line:
        sys.exit(f"a «|» inside a cell breaks the table: {line.strip()}")
    return [c.strip() for c in line.strip()[1:-1].split("|")]


def table(block):
    for r in block.splitlines():
        if "|" in r and not (r.strip().startswith("|") and r.strip().endswith("|")):
            sys.exit(f"table line without its edge «|»: {r.strip()}")
    lines = [r for r in block.splitlines() if r.strip().startswith("|")]
    seps = [
        i
        for i, r in enumerate(lines)
        if re.fullmatch(r"\|(\s*:?-+:?\s*\|)+", r.strip())
    ]
    if seps != [1]:
        sys.exit(
            "\"Stages\" must hold exactly one table: a header row, one |---| row, then the rows"
        )
    head = split_row(lines[0])
    rows = [split_row(r) for r in lines[2:]]
    for r in rows:
        if len(r) != len(head):
            sys.exit(
                f"row «{' | '.join(r)}» has {len(r)} cells, the header has {len(head)} — fix the row"
            )
    return head, rows


def render(text):
    head, rows = table(section(text, "Stages"))
    keep = []
    for i, name in enumerate(head):
        if name.lower().startswith(SHOWN):
            keep.append(i)
        elif not name.lower().startswith(HIDDEN):
            sys.exit(
                f"unknown column «{name}» in \"Stages\" — use the columns of assets/scenario-template.md"
            )
    out = ["Place and people:", section(text, "Place and people"), ""]
    out.append("| " + " | ".join(head[i] for i in keep) + " |")
    out.append("|" + "---|" * len(keep))
    out += ["| " + " | ".join(r[i] for i in keep) + " |" for r in rows]
    return "\n".join(out)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(render(open(sys.argv[1]).read()))


if __name__ == "__main__":
    main()
