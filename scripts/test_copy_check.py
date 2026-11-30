"""Tests for copy_check.py: python3 -m pytest test_copy_check.py -q (from this folder)."""

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).with_name("copy_check.py")
TRANSCRIPT = """language en (0.97)
[  1.6–  4.2] I should have called you more
[  4.2– 11.5] I should have come back through that door
[ 11.5– 14.9] You'd ask if I'd eaten
"""


def run(
    tmp_path: Path, script: str, source: str = TRANSCRIPT, name: str = "transcript.txt"
):
    (tmp_path / "src").mkdir(exist_ok=True)
    (tmp_path / "src" / name).write_text(source)
    (tmp_path / "script.md").write_text(script)
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            str(tmp_path / "script.md"),
            str(tmp_path / "src"),
        ],
        capture_output=True,
        text=True,
    )


def test_run_across_transcript_lines_is_caught(tmp_path):
    r = run(tmp_path, "CAPTION: «back through that door. You'd ask if»")
    assert r.returncode == 1, r.stdout
    assert "through that door youd ask" in r.stdout


def test_contraction_and_odd_apostrophe_match_expanded_form(tmp_path):
    r = run(tmp_path, "Dad, I shouldʼve called you more")
    assert r.returncode == 1, r.stdout
    assert "i should have called you more" in r.stdout


def test_own_line_with_common_words_passes(tmp_path):
    r = run(tmp_path, "Dad, I never scraped your ice before you drove")
    assert r.returncode == 0, r.stdout


def test_non_latin_script_and_uppercase_suffix(tmp_path):
    r = run(
        tmp_path,
        "Ποτέ δεν σου είπα ευχαριστώ",
        "Ποτέ δεν σου είπα ευχαριστώ, μαμά",
        "t.TXT",
    )
    assert r.returncode == 1, r.stdout


def test_subtitle_timecodes_do_not_break_runs(tmp_path):
    vtt = "WEBVTT\n\n00:00:01.600 --> 00:00:04.200\nI should have\n\n00:00:04.200 --> 00:00:06.000\ncalled you more\n"
    r = run(tmp_path, "i should have called you more", vtt, "s.vtt")
    assert r.returncode == 1, r.stdout


def test_overlapping_second_run_is_reported(tmp_path):
    r = run(
        tmp_path,
        "alpha beta gamma delta epsilon zeta eta",
        "alpha beta gamma delta epsilon\n\nfoo\n\ngamma delta epsilon zeta eta",
    )
    assert r.returncode == 1, r.stdout
    assert "2 shared run(s)" in r.stdout, r.stdout
