import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from panel_text import render  # noqa: E402

SCENARIO = """# Reel

## For the user — in plain words

**The viewer must understand:** SECRET IDEA

## Brief

- Occasion: BRIEF DETAILS

## Place and people

Living room in the evening. A small flag on the wall behind the sofa.
DAN, 56: shaved head.

## Shooting and sound

- Hero line: «Oh, come on.» — DAN

## Song

SONG DETAILS

## Stages

<!-- comment for the author -->

| Stage, s | What is seen | What is sung | Captions on screen |
|---|---|---|---|
| 0–6 | Dan eats cake, his wife holds her mug | «Dan, at every wedding» | He thinks it's just music. |
| 6–12 | Dan puts his fork down and turns to his wife | «you sing the wrong words» | «Oh, come on.» |

## Check

- Round 1: REVIEW NOTES
"""

LEAKS = (
    "SECRET",
    "BRIEF DETAILS",
    "Dan, at",
    "wrong words",
    "SONG DETAILS",
    "REVIEW NOTES",
    "comment for the author",
)


def test_a_viewer_gets_what_is_seen_and_written_and_nothing_else():
    out = render(SCENARIO)
    for shown in ("Living room in the evening", "small flag", "eats cake", "just music", "«Oh, come on.»"):
        assert shown in out
    for leak in LEAKS:
        assert leak not in out


def refused(text):
    with pytest.raises(SystemExit):
        render(text)


def test_a_missing_section_is_refused():
    refused(SCENARIO.replace("## Place and people", "## Place"))
    refused(SCENARIO.replace("## Stages", "## By seconds"))


def test_a_column_the_template_does_not_have_is_refused():
    refused(SCENARIO.replace("| Stage, s | What is seen |", "| Stage, s | What is heard |"))


def test_a_row_with_a_missing_cell_is_refused():
    refused(SCENARIO.replace("| 6–12 | Dan puts his fork down and turns to his wife |", "| 6–12 |"))


def test_a_pipe_inside_a_cell_and_a_second_table_are_refused():
    refused(SCENARIO.replace("puts his fork down", "puts \\| picks up his fork"))
    second = SCENARIO.replace(
        "## Check", "| Stage, s | What is sung |\n|---|---|\n| 0–3 | «x» |\n\n## Check"
    )
    refused(second)


def test_a_table_line_without_its_edge_pipe_is_refused():
    refused(SCENARIO.replace("| «Oh, come on.» |\n\n## Check", "| «Oh, come on.»\n\n## Check"))


def test_only_whole_columns_are_hidden_the_text_of_a_shown_cell_is_the_authors():
    out = render(SCENARIO.replace("eats cake", "eats cake and hums «wrong words»"))
    assert "hums «wrong words»" in out
