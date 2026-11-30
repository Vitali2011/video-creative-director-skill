"""What the first reels made on this road left in the skill's own text.

  python3 -m pytest test_road_notes.py
"""

import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8").read()


def test_the_first_frame_is_checked_by_a_fresh_reader_before_the_users_yes():
    # the author's own look let Mom stand with her back to the tree; the cold reviewer saw it at once, after the yes
    part = " ".join(SKILL[SKILL.index("**First frame.**"): SKILL.index("**Done when** the block for the user")].split())
    assert "fresh subagent" in part
    assert "Check the photo yourself" not in part
    assert part.index("fresh subagent") < part.index('the photo to the user with the question "yes?"')
    # one rule in both places: the cold reviewer's file says the same, not «the author checks it»
    review = open(os.path.join(HERE, "..", "references", "cold-review.md"), encoding="utf-8").read()
    head = review[: review.index("## For the viewer")]
    assert "fresh subagent" in head and "the author, by point 2" not in head


def test_every_spend_of_the_scenario_has_its_own_key():
    # the reel notes named neither the photo of the first frame nor what the take was paid for
    example = json.load(open(os.path.join(HERE, "..", "assets", "handoff-cd.example.json"), encoding="utf-8"))
    assert {"lyrics", "music", "first_frame"} <= set(example["spend_usd"])
    assert "`first_frame`" in SKILL


def test_a_line_said_off_its_second_is_fixed_by_the_shift_the_edit_names():
    row = next(ln for ln in SKILL.splitlines() if ln.startswith("| The edit returned: a spoken line over the singing"))
    assert re.search(r"shift of the song window", row) and "cut_song.py" in row
    assert "Step 5" in row          # video-edit's tests read this row too
    assert "a new `handoff-cd.json`" in row


def test_step_5_asks_a_pause_a_second_longer_than_the_line():
    step5 = SKILL[SKILL.index("## 5. Seconds by the sung words"): SKILL.index("## 6.")]
    assert "--line" in step5 and "at least a second longer" in " ".join(step5.split("**Done when**")[1].split())
    row = next(ln for ln in SKILL.splitlines() if ln.startswith("| The edit returned: a spoken line over the singing"))
    assert "without `--line`" in row  # the take is shot: the return re-cuts by the shift, the spare is for before the shot
