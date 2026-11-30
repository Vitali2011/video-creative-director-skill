import math
import os
import re
import shutil
import sys
import wave
from array import array

import pytest

sys.path.insert(0, os.path.dirname(__file__))
from cut_song import (  # noqa: E402
    LEVEL_SR,
    band_samples,
    check_seams,
    level_lines,
    line_end_flags,
    parse_beats,
    parse_cut,
    pause_levels,
    reel_words,
    seconds_from,
    line_problem,
    line_room,
    take_problem,
)

WORDS = [
    (1.0, 1.5, "Dan,"),
    (2.0, 2.4, "at"),
    (6.0, 6.5, "wrong"),
    (7.0, 7.4, "words"),
]


def gaps_of(words, cut, gap, ends=None):
    return reel_words(words, cut, gap, ends)[1]


def test_words_shift_to_reel_seconds_across_a_seam():
    words, _, _, total = reel_words(WORDS, [[0.5, 3.0], [5.5, 8.0]], 0.8)
    assert total == 5.0
    assert [w["w"] for w in words] == ["Dan,", "at", "wrong", "words"]
    assert (
        words[2]["start"] == 3.0
    )  # 6.0 in the song = 0.5 s into the second piece = 2.5 + 0.5
    assert words[3]["end"] == 4.4


def test_words_outside_the_kept_pieces_are_dropped():
    words = reel_words(WORDS, [[5.5, 8.0]], 0.8)[0]
    assert [w["w"] for w in words] == ["wrong", "words"]


def test_gaps_are_stretches_without_singing():
    assert gaps_of(WORDS, [[0.5, 3.0], [5.5, 8.0]], 0.8) == [[1.9, 3.0]]


def test_a_word_sung_across_the_seam_is_not_a_gap():
    words, gaps, _, _ = reel_words(
        [(5.3, 5.9, "long"), (7.0, 7.4, "x")], [[0.5, 3.0], [5.5, 8.0]], 0.8
    )
    assert words[0] == {"w": "long", "start": 2.5, "end": 2.9}
    assert all(not (g[0] < 2.9 and g[1] > 2.5) for g in gaps)


def test_a_piece_inside_one_long_note_is_sung():
    words, gaps, _, _ = reel_words([(0.0, 10.0, "ooh")], [[2.0, 4.0]], 0.5)
    assert words == [{"w": "ooh", "start": 0.0, "end": 2.0}]
    assert gaps == []


def test_only_a_gap_after_a_line_end_takes_the_hero_line():
    words = [
        (0.0, 0.5, "you"),
        (2.0, 2.5, "sing"),
        (2.6, 3.0, "floor,"),
        (4.5, 5.0, "twenty"),
    ]
    lines = [["you", "sing", "floor"], ["twenty"]]
    _, gaps, line_gaps, _ = reel_words(
        words, [[0.0, 6.0]], 0.8, line_end_flags(words, lines)
    )
    assert [0.5, 2.0] in gaps  # a breath inside the line
    assert line_gaps == [
        [3.0, 4.5],
        [5.0, 6.0],
    ]  # after «floor,» and after the last line, not the breath


def test_pieces_must_move_forward_and_a_decimal_comma_works():
    assert parse_cut("6,30-11,49; 19,39-24,92") == [[6.3, 11.49], [19.39, 24.92]]
    assert parse_cut("6.30-11.49,19.39-24.92") == [[6.3, 11.49], [19.39, 24.92]]
    assert parse_cut("1,18-29,68") == [[1.18, 29.68]]
    assert parse_cut("1.18-5.92, 18.60-32.02") == [[1.18, 5.92], [18.6, 32.02]]
    try:
        parse_cut("6-8,5-7")
    except SystemExit:
        return
    raise AssertionError("backward piece accepted")


def test_a_seam_must_cut_whole_bars():
    beats = parse_beats(
        "  bar   1:   0.00   1.00   2.00   3.00\n  bar   2:   4.00   5.00   6.00   7.00"
    )
    check_seams(
        [[0.0, 4.0], [8.0, 9.0]], beats + [(8.0, 0)]
    )  # beat 1 -> beat 1: whole bar
    try:
        check_seams([[0.0, 5.0], [6.0, 9.0]], beats)  # beat 2 -> beat 3
    except SystemExit:
        return
    raise AssertionError("half-bar seam accepted")


def test_without_a_matching_lyric_plan_line_gaps_is_unknown():
    words = [(0.0, 0.5, "Linda,"), (1.2, 1.6, "every"), (3.0, 3.5, "visit,")]
    assert line_end_flags(words, []) is None
    assert (
        line_end_flags(words, [["linda", "every", "time"]]) is None
    )  # plan differs from the sung words
    assert reel_words(words, [[0.0, 4.0]], 0.5, None)[2] is None


def test_a_seam_within_tolerance_on_each_side_but_off_in_total_is_refused():
    beats = parse_beats(
        "bar 1: 0.00 1.00 2.00 3.00\nbar 2: 4.00 5.00 6.00 7.00\nbar 3: 8.00 9.00 10.00 11.00"
    )
    check_seams([[0.0, 4.0], [8.0, 9.0]], beats)
    for cut in (
        [[0.0, 3.96], [8.04, 9.0]],
        [[0.0, 4.0], [9.0, 10.0]],
        [[0.0, 4.0], [12.5, 13.0]],
    ):
        try:
            check_seams(
                cut, beats
            )  # 0.08 s off in total / beat 1 -> beat 2 / past the grid
        except SystemExit:
            continue
        raise AssertionError(f"seam {cut} accepted")


def test_the_plan_inside_request_is_found(tmp_path):
    import json

    from cut_song import load_vendor

    f = tmp_path / "x.preview.json"
    plan = {"chunks": [{"text": "[Verse 1]\nLinda, every time you visit,"}]}
    words = [
        {"word": w, "start_ms": i * 500, "end_ms": i * 500 + 400}
        for i, w in enumerate("Linda, every time you visit,".split())
    ]
    f.write_text(
        json.dumps({"words_timestamps": words, "request": {"composition_plan": plan}})
    )
    ws, lines = load_vendor(str(f))
    assert line_end_flags(ws, lines) == [False, False, False, False, True]


def test_a_pause_level_is_against_the_cuts_median_half_second():
    sr = 1000
    loud, quiet = [1000, -1000] * (sr // 2), [100, -100] * (sr // 2)  # 1 s each
    x = array("h", loud * 3 + quiet + loud)  # the fourth second is quiet
    assert pause_levels(x, sr, [[3.0, 4.0], [1.0, 2.0]]) == [-20.0, 0.0]


def test_a_long_pause_is_also_read_second_by_second():
    assert seconds_from(22.7, 28.13) == [22.7, 23.7, 24.7, 25.7, 26.7]
    assert seconds_from(3.0, 4.6) == [3.0, 4.0]


def test_the_quietest_pause_is_marked_and_nothing_else_is_printed():
    sr = 1000
    loud, quiet = [1000, -1000] * (sr // 2), [100, -100] * (sr // 2)
    x = array("h", loud * 3 + quiet + loud * 2)
    lines = level_lines(x, sr, [[1.0, 2.0], [3.0, 4.0], [4.0, 6.0]])
    # every line is only seconds and dB: a pause, the quietest mark, or a long pause by
    # second — no verdict such as «may not be heard» fits these patterns
    pause = re.compile(r"  \d+\.\d\d–\d+\.\d\d s: [+-]\d+\.\d dB(  <- quietest)?")
    step = r"\d+\.\d\d–\d+\.\d\d [+-]\d+\.\d"
    by_second = re.compile(rf"    by second: {step}(, {step})*")
    assert all(pause.fullmatch(ln) or by_second.fullmatch(ln) for ln in lines), lines
    pauses = [line for line in lines if pause.fullmatch(line)]
    assert [line.endswith("<- quietest") for line in pauses] == [False, True, False]
    assert lines[-1] == "    by second: 4.00–5.00 +0.0, 5.00–6.00 +0.0"


@pytest.mark.skipif(shutil.which("ffmpeg") is None, reason="needs ffmpeg")
def test_bass_under_a_pause_is_not_music_in_the_voice_band(tmp_path):
    def tone(hz, amp, sec):
        n = int(sec * LEVEL_SR)
        return [int(amp * math.sin(2 * math.pi * hz * i / LEVEL_SR)) for i in range(n)]

    # a soft 2 kHz tone (the voice band) around one second of loud 150 Hz bass only
    samples = tone(2000, 3000, 2) + tone(150, 20000, 1) + tone(2000, 3000, 2)
    f = tmp_path / "song.wav"
    with wave.open(str(f), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(LEVEL_SR)
        w.writeframes(array("h", samples).tobytes())
    bass, soft = pause_levels(band_samples(str(f)), LEVEL_SR, [[2.1, 2.9], [0.5, 1.5]])
    assert bass < -20  # louder in full band, yet quiet where a voice is heard
    assert abs(soft) < 1.5


def test_the_opening_line_and_the_cut_share_one_take():
    assert take_problem(26.0, 3.5) is None
    assert take_problem(30.0, 0.0) is None
    assert "30 s" in take_problem(27.0, 3.5)  # 30.5 s: one take does not hold it
    assert take_problem(20.0, -1.0)


def test_a_hero_line_needs_a_pause_a_second_longer():
    # a real reel: «Always in front.» (1.0 s) planned in the 1.04-s pause 7.73–8.77 was said 0.35 s early,
    # on a sung word; the models' slip is up to 1.2 s, so the pause must outlast the line by LINE_SPARE
    gaps = [[4.11, 4.81], [7.73, 8.77], [15.89, 16.85]]
    why = line_problem(gaps, 1.0)
    assert why and "widest is 1.04 s, needs 2" in why
    assert line_problem(gaps + [[20.0, 22.0]], 1.0) is None
    assert line_problem(None, 1.0)


def test_the_line_goes_only_into_a_pause_that_holds_it():
    # the skill's own example cut (dad-rick-everything 12.80-36.60 --opening 2.4): line_gaps in cut seconds
    gaps = [[2.92, 3.46], [11.56, 12.86], [16.2, 17.8], [22.72, 23.8]]
    assert line_room(gaps, 0.6) == [[16.2, 17.8]]  # a 0.6-s line cannot be put in the 1.3-s pause
    assert [11.56, 12.86] in line_room(gaps, 0.3)  # the example's «You?» (one word) in its 1.3-s pause
    import json

    ex = json.load(open(os.path.join(os.path.dirname(__file__), "..", "assets", "handoff-cd.example.json")))
    g0, g1 = (round(t - ex["song"]["enters_at"], 2) for t in ex["line"]["gap"])
    words = len(ex["line"]["text"].split())
    assert [g0, g1] in line_room(gaps, 0.3 * words)  # the example passes its own rule (~0.3 s a word)


def vendor_file(tmp_path, words, plan):
    import json

    f = tmp_path / "w.json"
    f.write_text(json.dumps({"words_timestamps": [
        {"word": w, "start_ms": int(a * 1000), "end_ms": int(b * 1000)} for a, b, w in words],
        "composition_plan": {"chunks": [{"text": plan}]}}))
    return f


def silent_wav(path, seconds):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(8000)
        w.writeframes(array("h", [0] * 8000 * seconds).tobytes())


def run_cut(*args):
    import subprocess

    return subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "cut_song.py"), *map(str, args)],
                          capture_output=True, text=True)


def test_cut_song_refuses_a_line_no_pause_holds_and_writes_nothing(tmp_path):
    # real pauses between lines: 1.0 s after «after», 1.6 s after «falls»
    words = [(0.5, 0.8, "Day"), (0.9, 1.2, "after"), (2.2, 2.4, "night"), (2.5, 2.8, "falls"), (4.4, 4.7, "home")]
    f = vendor_file(tmp_path, words, "[Verse 1]\nDay after\nnight falls\nhome")
    silent_wav(tmp_path / "song.wav", 6)
    r = run_cut(tmp_path / "song.wav", f, "0-5", "--out", tmp_path / "no", "--line", "0.7")
    assert r.returncode != 0 and "widest is 1.6 s, needs 1.7" in r.stderr
    assert not (tmp_path / "no" / "words.json").exists()
    r = run_cut(tmp_path / "song.wav", f, "0-5", "--out", tmp_path / "ok", "--line", "0.5")
    assert r.returncode == 0, r.stderr
    import json

    assert json.load(open(tmp_path / "ok" / "words.json"))["line_gaps"] == [[2.8, 4.4]]  # the 1.0-s pause is not offered
