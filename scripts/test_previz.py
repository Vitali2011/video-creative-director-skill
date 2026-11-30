#!/usr/bin/env python3
"""previz.py without Blender: the scene file's check and the judge of the rendered draft (Blender is not on the CI
runner; the render itself was checked by hand on two reels)."""
import contextlib
import copy
import io
import json
import os
import re
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import previz  # noqa: E402
import previz_place  # noqa: E402

if not os.path.isfile(os.path.join(HERE, "..", "..", "seedance-video", "scripts", "sv.py")):
    # previz.check takes the list of moves the video model does not perform from seedance-video (one home for both)
    raise unittest.SkipTest("previz.py check needs the seedance-video skill installed beside this one (README, Install)")

SCENE = {
    "seconds": 8, "objects": [
        {"name": "car", "shape": "car", "color": "maroon", "at": [0, 0, 0], "role": "an old maroon sedan", "look": "Image 1"},
        {"name": "truck", "shape": "box", "size": [1.8, 4.6, 1.6], "at": [1.7, -20, 0.8], "color": "blue",
         "role": "a newer blue pickup truck"}],
    "people": [
        {"name": "Ted", "color": "orange", "pose": "sit", "parent": "car", "at": "car.seat_l",
         "keys": [{"t": 0, "head": [0, 0]}, {"t": 5.0, "head": [-50, 0]}]},
        {"name": "Ivy", "color": "teal", "pose": "sit", "parent": "car", "at": "car.seat_r",
         "keys": [{"t": 0, "head": [40, 0]}, {"t": 1.0, "hand_r": [0, 0.2, 0.6]}, {"t": 6.5, "laugh": [6.5, 8]}]}],
    "shots": [
        {"t": 0, "end": 3, "size": "medium shot", "angle": "from the dashboard", "move": "locked-off camera",
         "event": "Ivy finishes her line", "cam": [0, 1, 1.1], "aim": [0, 0, 1], "lens": 16, "parent": "car"},
        {"t": 3, "end": 5, "size": "medium close-up", "angle": "from the dashboard", "move": "push in", "event": "he turns",
         "cam": [-0.1, 0.9, 1.1], "aim": "Ted.head", "lens": 40, "parent": "car"},
        {"t": 5, "end": 6.5, "size": "medium close-up", "angle": "from the dashboard", "move": "locked-off camera",
         "event": "she laughs", "cam": [0.1, 0.9, 1.1], "aim": "Ivy.head", "lens": 40, "parent": "car"},
        {"t": 6.5, "end": 8, "size": "medium shot", "angle": "from the dashboard", "move": "locked-off camera",
         "event": "end", "cam": [0, 1, 1.1], "aim": [0, 0, 1], "lens": 16, "parent": "car"}],
    "lines": [{"who": "Ivy", "text": "Grandpa, we're going fifteen.", "t": 0.3, "end": 2.6}],
    "captions": [{"text": "\"Grandpa, we're going fifteen.\"", "kind": "line", "t": 0.3, "end": 2.9},
                 {"text": "Grandpa thinks it's the radio.", "kind": "hook", "t": 0, "end": 8}],
    "song": {"file": "song-cut.mp3", "at": 2.6},
}
SONG_DIR = tempfile.mkdtemp()            # a cut song and its words, as cut_song.py leaves them
open(os.path.join(SONG_DIR, "song-cut.mp3"), "wb").write(b"not audio: ffprobe reads no length")
json.dump({"line_gaps": [[2.4, 4.6]]}, open(os.path.join(SONG_DIR, "words.json"), "w"))


def scene(**kw):
    s = copy.deepcopy(SCENE)
    s.update(kw)
    s["_dir"] = SONG_DIR
    for k in ("objects", "people", "shots", "lines", "captions"):
        s.setdefault(k, [])
    return s


def head(top, height, inside=True, facing=True, seen=True, centre=None):
    return {"in": inside, "centre": inside if centre is None else centre, "top": top, "height": height,
            "facing": facing, "seen": seen}


def report(shot1, shot2, truck=(False, False)):
    """The four shots of SCENE measured every 0.25 s as Blender does: shot1 for the first, shot2 for the other three;
    {name: head(...)} or a function of t."""
    out = []
    plan = [(shot1, truck[0], (0, 3))] + [(shot2, truck[1], (s["t"], s["end"])) for s in SCENE["shots"][1:]]
    for i, (h, seen, (t0, t1)) in enumerate(plan, 1):
        smps, t = [], t0 + 0.125
        while t < t1:
            smps.append({"t": round(t, 2), "heads": h(t) if callable(h) else h, "objects": {"truck": seen, "car": True}})
            t += 0.25
        out.append({"shot": i, "samples": smps})
    return {"shots": out}


class Check(unittest.TestCase):
    def test_a_good_scene_passes(self):
        self.assertEqual(previz.check(scene()), [])

    def test_four_to_six_shots(self):
        # 10 shots were too many for the viewer; 5 read well
        s = scene()
        s["shots"] = s["shots"][:1] + s["shots"][3:]
        s["shots"][1]["t"] = 3
        self.assertTrue(any("2 shots — 4–6" in b for b in previz.check(s)))

    def test_shots_run_back_to_back_to_the_take_length(self):
        s = scene()
        s["shots"][1]["t"] = 3.5
        self.assertTrue(any("back to back" in b for b in previz.check(s)))
        s = scene(seconds=10)
        self.assertTrue(any("the take is 10 s" in b for b in previz.check(s)))
        s = scene()
        del s["shots"][0]["event"]
        self.assertTrue(any("no event" in b for b in previz.check(s)))

    def test_every_person_has_a_colour_of_their_own(self):
        s = scene()
        s["people"][1]["color"] = "orange"
        self.assertTrue(any("a colour of their own" in b for b in previz.check(s)))
        s["people"][1]["color"] = "mauve"
        self.assertTrue(any("one of" in b for b in previz.check(s)))

    def test_the_opening_line_is_said_from_the_first_second(self):
        s = scene(lines=[{"who": "Ivy", "text": "Late.", "t": 1.2, "end": 2.0}])
        self.assertTrue(any("from the first second" in b for b in previz.check(s)))
        s = scene(lines=[{"who": "Bob", "text": "Hi.", "t": 0, "end": 1}])
        self.assertTrue(any("not one of the people" in b for b in previz.check(s)))

    def test_the_record_has_the_handoff_shots(self):
        self.assertEqual(previz.handoff_shots(scene())[1],
                         {"t": 3, "end": 5, "size": "medium close-up", "angle": "from the dashboard", "move": "push in",
                          "event": "he turns"})

    def test_the_scene_says_what_blender_would_miss(self):
        # a review found each of these used to build without a word
        cases = []
        s = scene(lines=[], captions=[])
        cases.append((s, "nobody speaks before it"))
        s = scene()
        s["people"][0].pop("parent")
        cases.append((s, "or it stays put while that moves"))
        s = scene()
        s["objects"].insert(0, {"name": "flag", "shape": "box", "size": [0.1, 0.01, 0.07], "parent": "car", "at": [0, 0, 1]})
        cases.append((s, "comes later in `objects`"))
        s = scene()
        s["objects"][1]["color"] = "orange"
        cases.append((s, "not a thing's"))
        s = scene()
        s["captions"][0].pop("end")
        cases.append((s, "t and end"))
        s = scene()
        s["shots"][1]["parent"] = "cra"
        cases.append((s, "is not an object"))
        for sc, why in cases:
            with self.subTest(why=why):
                self.assertTrue(any(why in b for b in previz.check(sc)), previz.check(sc))

    def test_whole_seconds_palette_colours_rising_levels(self):
        # a review found: a 19.5-s take the video skills cannot ask for, a person coloured [r, g, b] the
        # prompt cannot name, two level points on one second that video-edit refuses, a song without a file
        self.assertTrue(any("whole seconds" in b for b in previz.check(scene(seconds=8.5))))
        s = scene()
        s["people"][0]["color"] = [0.9, 0.5, 0.1]
        self.assertTrue(any("a colour of orange" in b for b in previz.check(s)))
        lv = scene(song={"file": "song-cut.mp3", "at": 2.6, "level": [[3, -5], [3, 0]]})
        self.assertTrue(any("strictly rising" in b for b in previz.check(lv)))
        self.assertTrue(any("no such file" in b for b in previz.check(scene(song={"file": "", "at": 2.6}))))
        self.assertEqual(previz.check(scene(seconds=8.0)), [])                # 8.0 is whole
        for c in ("house", "snow", "grey"):
            s = scene()
            s["people"][0]["color"] = c
            self.assertTrue(any("a colour of orange" in b for b in previz.check(s)), c)
        fall = scene(song={"file": "song-cut.mp3", "at": 2.6, "level": [[3, 0], [5, -6]]})
        self.assertTrue(any("only rises" in b for b in previz.check(fall)))
        for lv in ([[3, -5], [None, 0]], 5):
            self.assertTrue(any("of numbers" in b for b in previz.check(scene(song={"file": "song-cut.mp3", "at": 2.6, "level": lv}))))

    def test_a_missing_song_file_is_named(self):
        self.assertTrue(any("no such file beside the scene file" in b
                            for b in previz.check(scene(song={"file": "nope.mp3", "at": 2.6}))))

    def test_the_opening_line_ends_by_3_5_s(self):
        s = scene(lines=[{"who": "Ivy", "text": "Long.", "t": 0.2, "end": 4.0}],
                  captions=[{"text": "Long.", "kind": "line", "t": 0.2, "end": 4.0}])
        self.assertTrue(any("ends by 3.5 s" in b for b in previz.check(s)))


class OwnersNotes(unittest.TestCase):
    """The user's notes on two trial reels — each a rule of `check` now."""

    def test_every_line_has_its_subtitle(self):
        # "when the girl says something at the start, there is no subtitle"
        s = scene(captions=[])
        self.assertTrue(any("has no caption of kind line" in b for b in previz.check(s)))

    def test_the_song_enters_half_a_second_to_a_second_after_the_touch(self):
        # the music started before the play button was pressed: the touch was at 3.0 s, the song at 2.35 s;
        # now half a second to a second of delay, and only then the song
        after = lambda at, cue: previz.song_errors(scene(song={"file": "x.mp3", "at": at, "cue": cue}), 20)
        for odd in ("2.7", -1, True):                                              # the edit refuses these too
            self.assertTrue(any("song.cue" in b and "a number from 0" in b for b in after(3.4, odd)), odd)
        self.assertTrue(any("after the touch, never before it" in b for b in after(2.35, 3.0)))
        self.assertTrue(any("after the touch" in b for b in after(3.0, 3.0)))      # on the touch itself: no delay
        self.assertTrue(any("after the touch" in b for b in after(3.5, 2.3)))      # 1.2 s: the touch did nothing
        self.assertEqual(after(3.4, 2.7), [])                                      # the line ends at 2.6 s
        self.assertEqual(after(3.2, 2.7), [])                                      # 0.5 s, the edge
        # with a touch the person looks down and presses first (0.65 s in one of our takes): the song within 1.5 s
        self.assertEqual(after(3.5, 3.0), [])                                      # the line ends at 2.6 s: 0.9 s
        self.assertEqual(after(3.5, 2.9), [])
        late = scene(lines=[{"who": "Ivy", "text": "Short.", "t": 0.2, "end": 1.5}],
                     captions=[{"text": "Short.", "kind": "line", "t": 0.2, "end": 1.5}],
                     song={"file": "x.mp3", "at": 3.2, "cue": 2.5})
        self.assertTrue(any("1.70 s after the opening line ends — at most 1.5 s with a touch" in b
                            for b in previz.song_errors(late, 20)))
        self.assertTrue(any("0.70 s after the opening line ends — at most 0.5 s:" in b       # without a touch — at once
                            for b in previz.song_errors(scene(song={"file": "x.mp3", "at": 3.3}), 20)))

    def test_a_reel_opens_with_a_line_or_with_the_song(self):
        # the two starts take turns — a spoken line, then the song, or the song from frame 1
        song_first = scene(lines=[], captions=[SCENE["captions"][1]], song={"file": "song-cut.mp3", "at": 0.2})
        self.assertEqual(previz.check(song_first), [])
        # the edge is video-edit's: a song that enters at 0.5 s opens the reel, at 0.51 s somebody speaks first
        self.assertIsNone(previz.opening_of(scene(song={"file": "song-cut.mp3", "at": 0.5})))
        self.assertIsNotNone(previz.opening_of(scene(song={"file": "song-cut.mp3", "at": 0.51})))
        self.assertIsNone(previz.opening_of(song_first))
        # its one line is the hero's, in a pause of the song (words.json [2.4, 4.6] + 0.2)
        hero = {"who": "Ted", "text": "He'll learn.", "t": 2.8, "end": 3.8}
        with_hero = scene(lines=[hero], captions=[{"text": "x", "kind": "line", "t": 2.8, "end": 3.8}, SCENE["captions"][1]],
                          song={"file": "song-cut.mp3", "at": 0.2})
        self.assertEqual(previz.check(with_hero), [])
        self.assertEqual((previz.hero_of(with_hero), previz.hero_gap(with_hero)), (hero, [2.6, 4.8]))
        # neither: the song waits 2.6 s and nobody speaks
        silent = scene(lines=[], captions=[SCENE["captions"][1]])
        self.assertTrue(any("nobody speaks before it" in b for b in previz.check(silent)))
        self.assertEqual(previz.opening_of(scene())["text"], "Grandpa, we're going fifteen.")

    def test_the_captions_pass_the_edits_rules_before_the_take(self):
        # a cold audit: a reel by the new rules passed the draft and the intake, and the finished file failed
        # on a hole, a line too fast and a thought held too short — all three seen in the scene file before the take
        cap = lambda *rows: scene(captions=[SCENE["captions"][0]] + [dict(zip(("text", "kind", "t", "end"), r)) for r in rows])
        errs = lambda s: previz.caption_errors(s)
        self.assertEqual(errs(scene()), [])
        self.assertTrue(any("no caption at 5–6.5 s" in b for b in errs(cap(("a b c d", "hook", 0, 5), ("x", "lyric", 6.5, 8)))))
        self.assertEqual(errs(cap(("a b c d", "hook", 0, 5.05), ("x", "lyric", 5.1, 8))), [])        # the render closes 0.1 s
        self.assertTrue(any("more than 2 captions at once at 1 s" in b
                            for b in errs(cap(("a b c d", "hook", 0, 8), ("*wait…* 😳", "thought", 1, 3)))))
        fast = errs(cap(("Grandpa thinks", "hook", 0, 3), ("♪ for one snowflake, and more", "lyric", 3, 4), ("y", "lyric", 4, 8)))
        self.assertTrue(any("«♪ for one snowflake, and more»: 29.0 chars/s, over 20" in b for b in fast), fast)
        short = errs(cap(("Grandpa thinks", "hook", 0, 3), ("*he turns it up* 🔊", "thought", 3, 5), ("y", "lyric", 5, 8)))
        self.assertEqual(short, ["caption «he turns it up» holds 2.0 s, reading it aloud takes 2.3 s — a longer window or "
                                 "fewer words"])
        # a sung line is heard, not read: only its speed counts
        self.assertEqual(errs(cap(("Grandpa thinks", "hook", 0, 3), ("♪ one two three four five", "lyric", 3, 5), ("y", "lyric", 5, 8))), [])
        # a true close-up holds one caption: the face fills the frame; a medium close-up is the draft's to measure
        for size, refused in (("close-up", True), ("extreme close-up", True), ("tight close up of Ivy", True),
                              ("medium close-up", False), ("medium shot", False)):
            s = scene()
            s["shots"][0]["size"] = size
            self.assertEqual(any("shot 1 is a close-up with two captions at once" in b for b in previz.check(s)), refused, size)
        self.assertEqual(previz.check(scene()), [])
        # a review found: a scene with no caption at all is one hole (video-edit's intake refuses it after the paid take),
        # the reel's last seconds count, a hook is read as a thought is, a kind the edit does not know is named,
        # an emoji is left out of a thought only
        self.assertTrue(any("no caption at 0–8 s" in b for b in errs(scene(captions=[]))))
        self.assertTrue(any("no caption at 6–8 s" in b for b in errs(cap(("a b c d", "hook", 0, 6)))))
        self.assertTrue(any("«Send this to your cousins.» holds 2.2 s, reading it aloud takes 2.6 s" in b
                            for b in errs(cap(("a b c d", "hook", 0, 5.8), ("Send this to your cousins.", "hook", 5.8, 8)))))
        self.assertTrue(any("caption kind banner" in b for b in errs(cap(("a b c d", "banner", 0, 8)))))
        heart = cap(("a b c d", "hook", 0, 5.3), ("Send this to your cousins 💛", "hook", 5.3, 8))
        self.assertTrue(any("holds 2.7 s, reading it aloud takes 3.0 s" in b for b in errs(heart)), errs(heart))

    def test_the_numbers_of_the_start_and_the_captions_agree_across_the_skills(self):
        # one number lives in several scripts: the plan here, the finished file in video-edit, the prompt in
        # seedance-video — a script that moves its number alone fails here
        skills = os.path.join(HERE, "..", "..")
        if not os.path.isfile(os.path.join(skills, "video-edit", "scripts", "ve.py")):
            self.skipTest("video-edit is not installed beside this skill")
        def const(skill, script, name):
            src = open(os.path.join(skills, skill, "scripts", script), encoding="utf-8").read()
            return eval(re.search(rf"^{name}(?:, \w+)* = ([^#\n]+)", src, re.M).group(1), {})
        ve = lambda name: const("video-edit", "ve.py", name)
        self.assertEqual(previz.SONG_AFTER, ve("OPENING_GAP_MAX"))
        self.assertEqual(previz.CUE_DELAY, tuple(ve("CUE_DELAY")))
        self.assertEqual(previz.OPENING_BY, ve("OPENING_END_MAX"))
        self.assertEqual((previz.CAPTION_CPS, previz.READ_ALOUD_WPM, previz.MAX_LAYERS, previz.CAPTION_HOLE),
                         (ve("CAPTION_CPS"), ve("READ_ALOUD_WPM"), ve("MAX_LAYERS"), ve("CAPTION_HOLE")))
        self.assertEqual(previz.READ_SPARE, ve("READ_SPARE"))

    def test_no_shot_asks_for_what_the_model_does_not_perform(self):
        # in a trial reel «bites her lip», «nodding along» and the phone's screen were asked and not performed
        s = scene()
        s["shots"][1]["event"] = "Ted drives on, nodding along to the beat; Ivy bites her lip"
        bad = [b for b in previz.check(s) if b.startswith("shot 2: ")]
        self.assertGreaterEqual(len(bad), 2, bad)
        s["shots"][1]["event"] = "Ted lowers his coffee cup and turns to Ivy"
        self.assertEqual(previz.check(s), [])

    def test_the_song_plays_to_the_end(self):
        # "the music fades when the car overtakes — why? it could keep playing": 26-s draft, song to 20.4 s
        s = scene(seconds=26, song={"file": "x.mp3", "at": 2.6})
        self.assertTrue(any("plays to the end" in b for b in previz.song_errors(s, 18.0)))
        self.assertEqual(previz.song_errors(s, 23.2), [])             # stops 0.4 s before the end: fine
        self.assertEqual(previz.song_errors(s, None), [])             # no ffprobe: not measured here

    def test_the_hero_line_sits_in_a_pause_of_the_song(self):
        # a review found: a line moved over singing passed and kept the old pause in the hand-off
        s = scene(seconds=8)
        s["lines"].append({"who": "Ted", "text": "He'll learn.", "t": 5.2, "end": 6.4})
        s["captions"].append({"text": "x", "kind": "line", "t": 5.2, "end": 6.4})
        self.assertEqual(previz.hero_gap(s), [5.0, 7.2])               # words.json [2.4, 4.6] + 2.6
        s["lines"][1].update(t=7.0, end=7.8)
        s["captions"][1].update(t=7.0, end=7.8)
        self.assertTrue(any("not inside a pause" in b for b in previz.check(s)))

    def test_the_song_neither_enters_over_the_line_nor_is_missing(self):
        self.assertTrue(any("over the opening line" in b for b in previz.song_errors(scene(song={"file": "x", "at": 2.0}), 8)))
        self.assertTrue(any("by 3.5 s" in b for b in previz.song_errors(scene(song={"file": "x", "at": 3.6}), 8)))
        no = scene()
        del no["song"]
        self.assertTrue(any("no song" in b for b in previz.check(no)))
        three = scene()
        three["lines"] += [{"who": "Ted", "text": "a", "t": 5.1, "end": 5.5}, {"who": "Ivy", "text": "b", "t": 6, "end": 6.5}]
        self.assertTrue(any("3 lines" in b for b in previz.check(three)))

    def test_the_level_follows_the_knob(self):
        # "when he turns the music up, it really has to get louder"
        e = previz.level_expr([[0, -5], [17.5, -5], [18.5, 0]])       # linear in dB, as video-edit plays it
        self.assertTrue(e.startswith("if(lt(t,0),pow(10,-5/20)"))
        self.assertIn("if(lt(t,18.5),pow(10,(-5+(0-(-5))*(t-17.5)/1.0)/20),pow(10,0/20))", e)
        bad = scene(song={"file": "x.mp3", "at": 2.6, "level": [[5, 0], [3, -5]]})
        self.assertTrue(any("strictly rising" in b for b in previz.song_errors(bad, 20)))
        loud = scene(song={"file": "x.mp3", "at": 2.6, "level": [[0, 0], [5, 3]]})
        self.assertTrue(any("dB ≤ 0" in b for b in previz.song_errors(loud, 20)))


class Judge(unittest.TestCase):
    """The lessons of a trial reel as rows of the report."""

    def rows(self, rep, s=None):
        return {name: (lvl, why) for lvl, name, why in previz.judge(s or scene(), rep)}

    NORM = {"Ted": head(0.4, 0.12)}

    def test_the_opening_speaker_must_be_seen(self):
        ok = report({"Ivy": head(0.4, 0.12), "Ted": head(0.4, 0.12)}, {"Ted": head(0.3, 0.3)})
        self.assertEqual(self.rows(ok)["the opening speaker in frame"][0], "PASS")
        # the trial: the opening said off screen over a wide shot outside the car — a face 2 % of the height
        for bad, why in ((head(0.5, 0.02), "the face 2% of the height"), (head(0.4, 0.12, facing=False), "the back of the head"),
                         (head(0.4, 0.12, seen=False), "something stands in front"), (head(0.4, 0.12, inside=False), "out of frame")):
            with self.subTest(why=why):
                lvl, text = self.rows(report({"Ivy": bad, **self.NORM}, self.NORM))["the opening speaker in frame"]
                self.assertEqual(lvl, "FAIL")
                self.assertIn(why, text)
        # a sliver at the frame's edge (found in review): in the frame, but not seen as a face
        edge = report({"Ivy": head(0.4, 0.12, centre=False), **self.NORM}, self.NORM)
        self.assertIn("at its edge", self.rows(edge)["the opening speaker in frame"][1])
        # a push-in: the face grows big enough only after the line (found in review)
        late = report(lambda t: {"Ivy": head(0.4, 0.01 + 0.01 * t)}, self.NORM)
        self.assertEqual(self.rows(late)["the opening speaker in frame"][0], "FAIL")

    def test_a_close_up_leaves_a_band_for_the_caption(self):
        # the trial's close-ups filled the frame with a face: the sung line had no place off it
        tight = report({"Ivy": head(0.4, 0.12)}, {"Ted": head(0.08, 0.6)})
        lvl, why = self.rows(tight)["a band for the caption above the heads"]
        self.assertEqual(lvl, "WARN")       # video-edit lays the top caption under the face there
        self.assertIn("shot 2 (medium close-up): Ted's head from 0.08", why)
        # two captions at once in the tight shot: under the face is taken, the second would lie on the hat — refused
        two = scene(captions=[{"text": "Grandpa thinks it's the radio.", "kind": "hook", "t": 0, "end": 5},
                              {"text": "♪ Grandpa Ted,", "kind": "lyric", "t": 3.5, "end": 8}])
        lvl, why = dict((n, (l, w)) for l, n, w in previz.judge(two, tight))["a band for the caption above the heads"]
        self.assertEqual(lvl, "FAIL")
        self.assertIn("shot(s) 2 hold two captions at once", why)
        two["captions"][0]["end"] = 3                                 # one after the other in the tight shots
        self.assertEqual(dict((n, l) for l, n, _ in previz.judge(two, tight))["a band for the caption above the heads"], "WARN")
        # the head's centre out of frame, its lower half in the top of the frame (found in review)
        cut = report({"Ivy": head(0.4, 0.12)}, {"Ted": head(-0.557, 0.875)})
        self.assertEqual(self.rows(cut)["a band for the caption above the heads"][0], "WARN")
        # a hand over the mouth hides the face from the ray, the head still takes the band (found in review)
        hid = report({"Ivy": head(0.4, 0.12)}, {"Ted": head(0.08, 0.6, seen=False)})
        self.assertEqual(self.rows(hid)["a band for the caption above the heads"][0], "WARN")
        ok = report({"Ivy": head(0.4, 0.12)}, {"Ted": head(0.3, 0.5)})
        self.assertEqual(self.rows(ok)["a band for the caption above the heads"][0], "PASS")
        band = lambda h: self.rows(report({"Ivy": head(0.4, 0.12)}, {"Ted": h}))["a band for the caption above the heads"][0]
        self.assertEqual(band(head(0.20, 0.3)), "WARN")                       # the 24 % line, both sides of it
        self.assertEqual(band(head(0.25, 0.3)), "PASS")
        self.assertEqual(band(head(0.10, 0.3, inside=False)), "PASS")        # out of frame
        # the back of a head (an over-the-shoulder shot) and a speck far away take no caption room (found in review)
        self.assertEqual(band(head(-0.03, 0.59, facing=False)), "PASS")
        self.assertEqual(band(head(0.15, 0.009)), "PASS")

    def test_a_shot_without_a_face_is_named(self):
        # "for some reason these emotions are not seen": the trial's shovel, phone and knob from behind
        rep = report({"Ivy": head(0.4, 0.12)}, {"Ted": head(0.4, 0.12, facing=False)})
        lvl, why = self.rows(rep)["every shot shows a face"]
        self.assertEqual(lvl, "WARN")
        self.assertIn("shot(s) 2, 3, 4", why)
        self.assertNotIn("every shot shows a face", self.rows(report({"Ivy": head(0.4, 0.12)}, self.NORM)))

    def test_a_story_thing_seen_twice_needs_its_picture(self):
        # the trial: the overtaking car had no picture and changed between shots
        rep = report({"Ivy": head(0.4, 0.12)}, self.NORM, truck=(True, True))
        self.assertEqual(self.rows(rep)["«truck» has a picture"][0], "WARN")
        once = report({"Ivy": head(0.4, 0.12)}, self.NORM, truck=(True, False))
        self.assertNotIn("«truck» has a picture", self.rows(once))
        s = scene()
        s["objects"][1]["look"] = "Image 2"
        self.assertNotIn("«truck» has a picture", self.rows(rep, s))

    def test_a_still_figure_is_named(self):
        s = scene()
        s["people"][0]["keys"] = [{"t": 0, "head": [0, 0]}, {"t": 8.0, "head": [-50, 0]}]   # Ted turns 0–8 s
        rep = report({"Ivy": head(0.4, 0.12), "Ted": head(0.4, 0.12)}, {"Ted": head(0.3, 0.3)})
        self.assertNotIn("every figure in frame moves", self.rows(rep, s))   # a linear turn over the shot is a move
        s["people"][0]["keys"] = [{"t": 0, "head": [0, 0]}, {"t": 8.0, "head": [0, 0]}]
        lvl, why = self.rows(rep, s)["every figure in frame moves"]
        self.assertEqual(lvl, "WARN")
        self.assertIn("Ted in shot 1", why)
        self.assertNotIn("Ivy", why)                                       # her hand moves at 1 s
        self.assertTrue(previz.moving(scene(), "Ivy", 3, 8))
        self.assertFalse(previz.moving(scene(), "Ivy", 2, 6))


class Handoff(unittest.TestCase):
    """`previz.py handoff`: the scene file is the one owner of the seconds (a review found four copies of the shots)."""

    def setUp(self):
        self.reel = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.reel, "previz"))
        open(os.path.join(self.reel, "song-cut.mp3"), "wb").write(b"x")
        json.dump({"line_gaps": [[3.0, 5.0]]}, open(os.path.join(self.reel, "words.json"), "w"))   # 5.9–7.9 in the reel
        self.s = {k: v for k, v in scene(song={"file": "../song-cut.mp3", "at": 2.9, "level": [[0, -5], [6, 0]]}).items()
                  if k != "_dir"}
        self.s["lines"].append({"who": "Ted", "text": "He'll learn.", "t": 6, "end": 7})
        self.s["captions"].append({"text": "\"He'll learn.\"", "kind": "line", "t": 6, "end": 7.5})
        self.path = os.path.join(self.reel, "previz", "scene.json")
        json.dump(self.s, open(self.path, "w"))
        self.cd = os.path.join(self.reel, "handoff-cd.json")
        open(os.path.join(self.reel, "scenario.md"), "w", encoding="utf-8").write(
            "Captions: «Grandpa thinks it's the radio.» · “Grandpa, we’re going fifteen.” · 'He'll learn.'\n")
        json.dump({"hook_code": "D1", "shots": [{"t": 0, "end": 8}], "line": {"gap": [5.8, 8]}, "post": {"send_call": "x"},
                   "song": {"file": "old.mp3", "words": "words.json", "song_at": 0, "enters_at": 3.3}}, open(self.cd, "w"))

    def record(self, **kw):
        clean = os.path.join(self.reel, "previz", "previz-clean.mp4")
        open(clean, "wb").write(b"grey draft")
        rec = {"seconds": 8, "shots": previz.handoff_shots(scene()), "ready": True, "sha256": previz.sha256(clean),
               "scene_sha256": previz.sha256(self.path), "song_sha256": previz.sha256(os.path.join(self.reel, "song-cut.mp3")),
               **kw}
        json.dump(rec, open(os.path.join(self.reel, "previz", "previz-clean.json"), "w"))

    def test_the_hand_off_takes_the_scenes_seconds(self):
        self.record()
        with contextlib.redirect_stdout(io.StringIO()):
            previz.cmd_handoff(self.path)
        cd = json.load(open(self.cd))
        self.assertEqual(cd["shots"], previz.handoff_shots(scene()))
        self.assertEqual((cd["take_seconds"], cd["opening"]["end"], cd["song"]["enters_at"], cd["song"]["file"]),
                         (8, 2.9, 2.9, "song-cut.mp3"))                   # ve: enters_at = opening.end
        self.assertEqual(cd["song"]["level"], [[0, -5], [6, 0]])
        self.assertEqual(cd["line"], {"who": "Ted", "text": "He'll learn.", "gap": [5.9, 7.9]})   # from words.json
        self.assertEqual(len(cd["captions"]), 3)
        self.assertEqual((cd["hook_code"], cd["song"]["words"]), ("D1", "words.json"))   # the rest stays

    def test_a_reel_the_song_opens_hands_off_no_opening_and_the_touch(self):
        def handed(song, hero):
            s = copy.deepcopy(self.s)
            s["song"] = song
            s["lines"][1].update(t=hero[0], end=hero[1])
            s["captions"][-1].update(t=hero[0], end=hero[1])
            if song["at"] <= 0.5:                                          # the song opens the reel: no opening line
                s["lines"], s["captions"] = s["lines"][1:], s["captions"][1:]
            json.dump(s, open(self.path, "w"))
            self.record()
            with contextlib.redirect_stdout(io.StringIO()):
                previz.cmd_handoff(self.path)
            return json.load(open(self.cd))
        cd = handed({"file": "../song-cut.mp3", "at": 0.0}, (3.2, 4.2))    # words.json [3.0, 5.0] + 0
        self.assertIsNone(cd["opening"])
        self.assertEqual((cd["song"]["enters_at"], cd["line"]["who"], cd["line"]["gap"]), (0.0, "Ted", [3.0, 5.0]))
        self.assertNotIn("cue", cd["song"])
        # the touch that starts the song goes to video-edit with it; opening.end stays the song's entry
        cd = handed({"file": "../song-cut.mp3", "at": 3.4, "cue": 2.7}, (6.6, 7.6))
        self.assertEqual((cd["opening"]["end"], cd["song"]["enters_at"], cd["song"]["cue"]), (3.4, 3.4, 2.7))
        self.assertEqual(handed({"file": "../song-cut.mp3", "at": 2.9}, (6, 7))["song"].get("cue"), None)   # and leaves with it

    def test_the_scenario_and_the_scene_say_the_same_captions(self):
        # a cold audit: the scenario said «We made Grandpa a birthday song.», the scene «Grandpa thinks it's the radio.»
        self.record()
        with contextlib.redirect_stdout(io.StringIO()):                   # setUp's scenario: curly and single quotes pass
            previz.cmd_handoff(self.path)
        sc = os.path.join(self.reel, "scenario.md")
        open(sc, "w", encoding="utf-8").write(
            "Captions: «We made Grandpa a birthday song.» · “Grandpa, we’re going fifteen.” · «He'll learn.»\n")
        with self.assertRaises(SystemExit) as cm:
            previz.cmd_handoff(self.path)
        self.assertIn("the scenario does not have the caption «Grandpa thinks it's the radio.»", str(cm.exception.code))
        self.assertNotIn("fifteen", str(cm.exception.code))               # curly quotes and case are not a difference
        os.remove(sc)                                                     # no scenario at all is said, not passed over
        with self.assertRaises(SystemExit) as cm:
            previz.cmd_handoff(self.path)
        self.assertIn("scenario.md — the hand-off names the scenario the owner reads", str(cm.exception.code))

    def test_a_line_gone_from_the_scene_is_gone_from_the_hand_off(self):
        self.s["lines"] = self.s["lines"][:1]
        json.dump(self.s, open(self.path, "w"))
        self.record()
        with contextlib.redirect_stdout(io.StringIO()):
            previz.cmd_handoff(self.path)
        self.assertIsNone(json.load(open(self.cd))["line"])

    def test_no_hand_off_from_a_draft_not_ready_or_stale(self):
        for kw, why in ((dict(ready=False), "no READY build"), (dict(scene_sha256="0" * 64), "changed since the build"),
                        (dict(song_sha256="0" * 64), "changed since the build"),
                        (dict(sha256="0" * 64), "not the file its record describes")):
            self.record(**kw)
            with self.subTest(why=why), self.assertRaises(SystemExit) as cm:
                previz.cmd_handoff(self.path)
            self.assertIn(why, str(cm.exception.code))


class Load(unittest.TestCase):
    def test_defaults(self):
        d = tempfile.mkdtemp()
        p = os.path.join(d, "scene.json")
        json.dump({"seconds": 6}, open(p, "w"))
        s = previz.load(p)
        self.assertEqual((s["fps"], s["size"], s["people"], s["_dir"]), (24, [480, 854], [], d))


# ---------------------------------------------------------------- the place's incidents, each a fixture

def checked(seconds, shots, objects=(), people=(), **blocks):
    """previz.check on a scene of these shots, things and blocks, with captions, a song and no lines that pass."""
    full = [dict({"size": "medium shot", "angle": "eye level", "move": "locked-off camera", "event": "x"}, **s)
            for s in shots]
    s = scene(seconds=seconds, shots=full, objects=list(objects), people=list(people), lines=[],
              captions=[{"text": "x", "kind": "hook", "t": 0, "end": seconds}], song={"file": "song-cut.mp3", "at": 0.2},
              **blocks)
    return previz.check(s)


OTIS_SHOTS = [{"t": a, "end": b, "cam": [0, 0.98, 1.12], "aim": [0, 0, 0.94], "parent": "car"}
               for a, b in ((0, 4.6), (4.6, 8.6), (8.6, 12.2), (12.2, 16.6), (16.6, 24))]


def otis_car(end, *, cut=False, hold=True):
    """The car of Otis's draft: down the road, stopped at the light from 11 s, at its last place from 16.6 s."""
    keys = [{"t": 0, "at": [0, 0, 0]}, {"t": 8.6, "at": [0, 26.5, 0]}, {"t": 11.0, "at": [0, 29.5, 0]}]
    keys += [{"t": 16.58, "at": [0, 29.5, 0]}] if hold else []
    keys += [dict({"t": 16.6, "at": end}, **({"cut": True} if cut else {})), {"t": 24, "at": end}]
    return {"name": "car", "shape": "car", "color": "maroon", "at": [0, 0, 0], "keys": keys}


class Incidents(unittest.TestCase):
    """Each place incident as its minimal scene: refused by `check`, or impossible to write in blocks."""

    def test_incident_grace_v5_ceiling_over_the_stairs(self):
        # grace/scene-v5.json: the hall's ceiling (z 2.71) ran over the stairwell, 0.43 m over the top
        # steps — the take drew «stairs into the ceiling». The same ceiling over a flight of blocks is refused:
        hall = {"name": "hall", "at": [-1.1, -1.5], "size": [2.2, 7.5], "floor": 0, "height": 2.71, "ceiling": False,
                "sides": {"s": "open"}}
        top = {"name": "top", "at": [-1.0, 5.28], "size": [0.9, 0.62], "level": 2.47}
        flight = {"name": "stairs", "from": "hall", "at": [-0.55, 1.77], "dir": "n", "width": 0.9, "to": "top"}
        ceiling = {"name": "ceiling", "shape": "box", "size": [2.2, 3.2, 0.08], "at": [0, 4.4, 2.75], "color": "cream",
                   "roof": True}
        shots = [{"t": a, "end": b, "cam": [0.25, -0.6, 1.45], "aim": [0.05, 2.2, 1.7]} for a, b in ((0, 2), (2, 4),
                                                                                                    (4, 6), (6, 8))]
        bad = checked(8, shots, [ceiling], rooms=[hall], landings=[top], stairs=[flight])
        self.assertTrue(any("over stairs.step12: 0.43 m to ceiling" in b for b in bad), bad)
        # … and written in blocks it cannot be: a ceiling is a room's, and the flight cuts its own stairwell in it
        up = {"name": "up", "at": [-1.1, -1.5], "size": [2.2, 7.5], "floor": 2.91, "height": 2.5, "sides": {"s": "open"}}
        blocks = dict(rooms=[dict(hall, ceiling=True), up], stairs=[dict(flight, to="up", at=[-0.55, 1.5])])
        self.assertEqual(checked(8, shots, **blocks), [])
        ps = previz_place.expand(scene(**blocks)).prims
        step12 = next(p for p in ps if p["name"] == "stairs.step12")
        x, y = step12["at"][:2]
        over = [p["name"] for p in ps if p["kind"] in ("floor", "ceiling") and
                all(abs(v - c) < s / 2 for v, c, s in zip((x, y, 2.8), p["at"], p["size"]))]
        self.assertEqual(over, [])                                                      # the stairwell over step 12

    def test_incident_grace_v3_ghost(self):
        # grace/scene-v3.json: Lucy (0.1, 3.3) between Grace (-0.5, 2.42) on the stairs and Tom
        # (0.42, 2.0), seen from the phone at (0.25, -0.6); Grace leans toward Tom — the take made Lucy a ghost
        cam = (0.25, -0.6)

        def on_screen(x, y, half=0.2):
            d = y - cam[1]
            return [round(0.5 + (x - half - cam[0]) / d, 3), 0.2, round(0.5 + (x + half - cam[0]) / d, 3), 0.9]

        def rep(karen):
            smps = []
            for k in range(8):                                   # 17.0–18.75 s: the lean, 0 → 18°, toward Tom
                lean = 0.3 * min(k, 4) / 4
                smps.append({"t": 17.0 + 0.25 * k, "heads": {}, "objects": {},
                             "bodies": {"Grace": on_screen(-0.5 + lean, 2.42), "Tom": on_screen(0.42, 2.0),
                                        "Lucy": on_screen(*karen)}})
            return {"shots": [{"shot": 1, "samples": smps}]}
        s = scene(people=[{"name": n, "color": c, "at": [0, 0, 0]} for n, c in (("Grace", "teal"), ("Tom", "orange"),
                                                                                 ("Lucy", "purple"))])
        rows = {name: (lvl, why) for lvl, name, why in previz.judge(s, rep((0.1, 3.3)))}
        lvl, why = rows["nobody in the gap of two who come together"]
        self.assertEqual(lvl, "FAIL")
        self.assertIn("shot 1: Lucy between Grace and Tom at 17 s", why)
        rows = {name: lvl for lvl, name, _ in previz.judge(s, rep((0.68, 3.8)))}       # the retake: behind Tom
        self.assertEqual(rows["nobody in the gap of two who come together"], "PASS")

    def test_incident_otis_v2_slide(self):
        # otis/scene-v2.json: keys at 16.58 and 16.6 s fell on one frame (399); the hold was lost and
        # the car slid from 11 s to 16.6 s through the mall
        mall = {"name": "mall", "shape": "box", "size": [26, 4, 7], "at": [8.5, 43, 3.5], "color": "cream"}
        lot = {"name": "lot", "shape": "box", "size": [40, 30, 0.12], "at": [8.5, 52, -0.06], "color": "road"}
        bad = checked(24, OTIS_SHOTS, [otis_car([8.5, 51, 0]), lot, mall])
        self.assertTrue(any("car: `at` keyed at 16.58 s and 16.6 s, under one frame" in b for b in bad), bad)
        slid = checked(24, OTIS_SHOTS, [otis_car([8.5, 51, 0], hold=False), lot, mall])   # as Blender drew it
        self.assertTrue(any(b.startswith("a moving thing enters no solid: car enters mall at 13.42") for b in slid), slid)
        self.assertTrue(any("car moves sideways" in b for b in slid), slid)
        self.assertEqual(checked(24, OTIS_SHOTS, [otis_car([8.5, 51, 0], cut=True), lot, mall]), [])

    def test_incident_otis_v2_mall_in_the_wrong_shot(self):
        # the mall, meant for the last shot, stood in frame in the red-light shot (8 of 18 samples) and the street
        # turned into it. Written in blocks the mall is a place of its own: no shot of the street has it
        shots = [dict(s, place="street") for s in OTIS_SHOTS[:4]] + [dict(OTIS_SHOTS[4], place="mall")]
        street = [{"axis": "y", "from": -20, "to": 120, "road": 7, "sidewalk": 3, "place": "street"},
                  {"name": "lot", "axis": "x", "at": 36, "from": -10, "to": 60, "road": 7, "sidewalk": 3,
                   "place": "mall"}]
        mall = {"name": "mall", "shape": "box", "size": [26, 4, 7], "at": [30, 46], "on": "ground", "color": "cream",
                "place": "mall"}
        car = otis_car([0, 36, 0], cut=True)
        s = scene(seconds=24, shots=shots, objects=[car, mall], street=street)
        red_light = {p["name"] for p in previzplace_shot(s, 3)}
        self.assertNotIn("mall", red_light)
        self.assertIn("street.road", red_light)
        self.assertIn("mall", {p["name"] for p in previzplace_shot(s, 5)})
        self.assertEqual(checked(24, shots, [car, mall], street=street), [])
        unnamed = copy.deepcopy(shots)
        del unnamed[2]["place"]                                                          # a shot without its place
        self.assertTrue(any("shot 3: `place` None" in b for b in checked(24, unnamed, [car, mall], street=street)))
        legacy = scene(seconds=24, shots=OTIS_SHOTS, objects=[car, dict(mall, place=None)],
                       street=[dict(street[0], place=None)])
        self.assertIn("mall", {p["name"] for p in previzplace_shot(legacy, 3)})          # without places it was there

    def test_incident_otis_v4_shop_sweep(self):
        # otis/scene-v4.json: the same lost hold drove the car diagonally through shop_r5 at
        # 11.96–12.42 s on its way to the mall's lot 80 m off
        shop = {"name": "shop_r5", "shape": "box", "size": [6, 9, 3.2], "at": [17, 31, 1.6], "color": "house"}
        bad = checked(24, OTIS_SHOTS, [otis_car([80, 51, 0]), shop])
        self.assertTrue(any("car: `at` keyed at 16.58 s and 16.6 s, under one frame" in b for b in bad), bad)
        slid = checked(24, OTIS_SHOTS, [otis_car([80, 51, 0], hold=False), shop])      # as Blender drew it
        self.assertTrue(any(b.startswith("a moving thing enters no solid: car enters shop_r5 at 11.96–12.4") for b in slid),
                        slid)
        self.assertEqual(checked(24, OTIS_SHOTS, [otis_car([80, 51, 0], cut=True), shop]), [])

    def test_incident_clyde_same_frame_keys(self):
        # clyde/scene.json: the car's keys at 22.58 and 22.6 s, one frame
        shots = [{"t": a, "end": b, "cam": [0, 0.98, 1.12], "aim": [0, 0, 0.94], "parent": "car"}
                 for a, b in ((0, 6.2), (6.2, 12.6), (12.6, 17.2), (17.2, 22.6), (22.6, 26))]
        car = {"name": "car", "shape": "car", "color": "blue", "at": [0, 0, 0],
               "keys": [{"t": 0, "at": [0, 0, 0]}, {"t": 8.6, "at": [0, 26.5, 0]}, {"t": 10.6, "at": [0, 29.5, 0]},
                        {"t": 22.58, "at": [0, 29.5, 0]}, {"t": 22.6, "at": [2.0, 40.0, 0]}, {"t": 26, "at": [2.0, 40.0, 0]}]}
        bad = checked(26, shots, [car])
        self.assertTrue(any("car: `at` keyed at 22.58 s and 22.6 s, under one frame (1/24 s) apart" in b for b in bad), bad)
        car["keys"][4]["cut"] = True
        self.assertEqual(checked(26, shots, [car]), [])


def previzplace_shot(s, i):
    """The primitives in shot i (1-based) of the scene."""
    return previz_place.shot_prims(s)[i - 1]


# grace/scene-blocks.json, as written for the build
MARLENE_BLOCKS = json.loads(
    '{"seconds":25,"fps":24,"size":[480,854],"sky":[0.15,0.15,0.18],"shots":[{"t":0.0,"end":4.4,"size":"mediu'
    'm shot","angle":"eye level, from a phone held at chest height at the back of the hallway","move":"locked'
    '-off camera","event":"Grace on the stairs, brushing her hair, says her line; Tom touches the top of t'
    'he speaker on the hall table","cam":[0.25,-0.6,1.45],"aim":[0.05,2.2,1.7],"lens":28},{"t":4.4,"end":8.2,'
    '"size":"medium shot","angle":"eye level, from a phone held at chest height a step further down the hallw'
    'ay","move":"push in","event":"after «Grace,» Tom lifts his eyes from the speaker up to her on the sta'
    'irs and smiles, the coat over his arms","cam":[0.3,0.0,1.45],"cam_end":[0.3,0.35,1.47],"aim":[-0.05,2.0,'
    '1.8],"lens":32},{"t":8.2,"end":14.4,"size":"medium close-up","angle":"slightly low angle, from a phone h'
    'eld at chest height on the hall floor below the stairs","move":"locked-off camera","event":"on «and you\''
    're still late» Grace, still brushing her hair, glances down at Tom with a sideways look","cam":[0.2,0'
    '.8,1.5],"aim":[-0.5,2.42,2.05],"lens":40},{"t":14.4,"end":19.4,"size":"medium shot","angle":"eye level, '
    'from a phone held at chest height at the back of the hallway","move":"locked-off camera","event":"after '
    '«the last page» Grace stops brushing, lays the brush hand on the banister and leans over it toward Wal'
    't","cam":[0.3,0.1,1.45],"aim":[-0.05,2.0,1.8],"lens":34},{"t":19.4,"end":25.0,"size":"medium shot","angl'
    'e":"eye level, from a phone held at chest height at the back of the hallway","move":"locked-off camera",'
    '"event":"end","cam":[0.25,-0.6,1.45],"aim":[0.05,2.2,1.7],"lens":28}],"lines":[{"who":"Grace","text"'
    ':"Five more minutes!","t":0.3,"end":3.0},{"who":"Grace","text":"I was ready at seven.","t":19.55,"end"'
    ':20.45}],"captions":[{"text":"She\'s been five minutes late for 53 years.","kind":"hook","t":0.0,"end":3.'
    '7},{"text":"\\"Five more minutes!\\"","kind":"line","t":1.3,"end":3.6},{"text":"Her husband made it for th'
    'eir 53rd.","kind":"hook","t":3.7,"end":7.3},{"text":"♪ Grace, every clock in our house","kind":"lyric"'
    ',"t":3.9,"end":9.68},{"text":"♪ runs ten minutes fast, and you\'re still late,","kind":"lyric","t":9.68,"'
    'end":14.91},{"text":"♪ you read the last page of every book first,","kind":"lyric","t":14.91,"end":19.4}'
    ',{"text":"*wait… the last page?!* 😳","kind":"thought","t":17.0,"end":19.4},{"text":"\\"I was ready at sev'
    'en.\\"","kind":"line","t":19.4,"end":21.03},{"text":"♪ the end\'s the one thing that can\'t wait.","kind":"'
    'lyric","t":21.03,"end":25.0},{"text":"Send this to your husband.","kind":"hook","t":22.0,"end":25.0}],"s'
    'ong":{"file":"../song-cut.mp3","at":3.4,"cue":2.9},"rooms":[{"name":"hall","at":[-1.1,-1.5],"size":[2.2,'
    '7.5],"floor":0,"height":2.6,"wall":0.1,"sides":{"s":"open"},"ceiling":true,"color":"cream","floor_color"'
    ':"wood"},{"name":"upstairs","at":[-1.1,-1.5],"size":[2.2,7.5],"floor":2.8,"height":2.5,"wall":0.1,"sides'
    '":{"s":"open","n":[{"kind":"window","offset":0.25,"width":0.6,"sill":0.9,"height":1.1}]},"ceiling":true,'
    '"color":"cream","floor_color":"wood"}],"stairs":[{"name":"stairs","from":"hall","at":[-0.55,1.8],"dir":"'
    'n","width":0.9,"to":"upstairs"}],"objects":[{"name":"door","shape":"box","size":[0.95,0.06,2.1],"at":[0.'
    '1,6.0,1.05],"hang":"hall:n","color":"wood","role":"the closed wooden front door with a small window"},{"'
    'name":"table","shape":"box","size":[0.38,0.6,0.8],"at":[0.79,1.45],"on":"hall","kind":"furniture","color'
    '":"wood","role":"a small wooden hall table"},{"name":"speaker","shape":"cyl","r":0.08,"h":0.16,"at":[0.7'
    '6,1.45],"on":"table","color":"grey","role":"a small round grey speaker"},{"name":"rack","shape":"box","s'
    'ize":[0.25,0.5,1.8],"at":[0.85,5.5],"on":"hall","kind":"furniture","color":"dark"},{"name":"flagstand","'
    'shape":"cyl","r":0.1,"h":0.5,"at":[0.85,4.95],"on":"hall","kind":"furniture","color":"cream"},{"name":"f'
    'lag","shape":"box","size":[0.02,0.3,0.2],"at":[0.85,4.95],"on":"flagstand","color":"red","role":"a small'
    ' American flag in the umbrella stand"},{"name":"photo","shape":"box","size":[0.04,0.4,0.5],"at":[1.0,4.0'
    ',1.6],"hang":"hall:e","color":"dark"},{"name":"coat","shape":"box","size":[0.45,0.25,0.7],"at":[0.0,0.0,'
    '0.0],"color":"maroon","held_by":"Tom.hand_r","role":"Grace\'s long camel wool coat"},{"name":"brush","'
    'shape":"box","size":[0.05,0.22,0.04],"at":[0,0.06,0],"color":"dark","held_by":"Grace.hand_r","role":"a'
    ' wooden hairbrush"},{"name":"roses","shape":"cone","r":0.15,"h":0.45,"at":[0,0,0.1],"color":"red","held_'
    'by":"Lucy.hand_r","role":"a bouquet of red roses in cellophane"}],"people":[{"name":"Grace","color":"'
    'teal","pose":"stand","at":[-0.5,2.475],"facing":-150,"keys":[{"t":0,"hand_l":[-0.26,0.31,0.9],"hand_r":['
    '0.12,0.08,1.78],"head":[0,-20]},{"t":0.55,"hand_r":[0.2,-0.02,1.5]},{"t":1.1,"hand_r":[0.12,0.08,1.78]},'
    '{"t":1.65,"hand_r":[0.2,-0.02,1.5]},{"t":2.2,"hand_r":[0.12,0.08,1.78]},{"t":2.2,"head":[18,-12]},{"t":2'
    '.75,"hand_r":[0.2,-0.02,1.5]},{"t":3.3,"hand_r":[0.12,0.08,1.78]},{"t":3.85,"hand_r":[0.2,-0.02,1.5]},{"'
    't":4.4,"hand_r":[0.12,0.08,1.78]},{"t":4.95,"hand_r":[0.2,-0.02,1.5]},{"t":5.5,"hand_r":[0.12,0.08,1.78]'
    '},{"t":6.05,"hand_r":[0.2,-0.02,1.5]},{"t":6.6,"hand_r":[0.12,0.08,1.78]},{"t":7.15,"hand_r":[0.2,-0.02,'
    '1.5]},{"t":7.7,"hand_r":[0.12,0.08,1.78]},{"t":8.25,"hand_r":[0.2,-0.02,1.5]},{"t":8.8,"hand_r":[0.12,0.'
    '08,1.78]},{"t":9.35,"hand_r":[0.2,-0.02,1.5]},{"t":9.9,"hand_r":[0.12,0.08,1.78]},{"t":10.45,"hand_r":[0'
    '.2,-0.02,1.5]},{"t":11.0,"hand_r":[0.12,0.08,1.78]},{"t":11.55,"hand_r":[0.2,-0.02,1.5]},{"t":12.1,"hand'
    '_r":[0.12,0.08,1.78]},{"t":12.6,"head":[0,-20]},{"t":12.65,"hand_r":[0.2,-0.02,1.5]},{"t":13.2,"hand_r":'
    '[0.12,0.08,1.78]},{"t":13.75,"hand_r":[0.2,-0.02,1.5]},{"t":13.8,"head":[18,-12]},{"t":14.3,"hand_r":[0.'
    '12,0.08,1.78]},{"t":14.85,"hand_r":[0.2,-0.02,1.5]},{"t":15.4,"hand_r":[0.12,0.08,1.78]},{"t":15.95,"han'
    'd_r":[0.2,-0.02,1.5]},{"t":16.5,"hand_r":[0.12,0.08,1.78]},{"t":16.8,"head":[18,-12]},{"t":17.0,"hand_r"'
    ':[0.12,0.08,1.78],"lean":0},{"t":17.4,"hand_r":[-0.1,0.35,0.95],"head":[0,-20]},{"t":17.9,"lean":18},{"t'
    '":19.0,"lean":18,"hand_r":[-0.1,0.35,0.95]},{"t":19.4,"lean":0,"hand_r":[0.12,0.08,1.78]},{"t":19.95,"ha'
    'nd_r":[0.2,-0.02,1.5]},{"t":20.5,"hand_r":[0.12,0.08,1.78]},{"t":21.05,"hand_r":[0.2,-0.02,1.5]},{"t":21'
    '.6,"hand_r":[0.12,0.08,1.78]},{"t":22.15,"hand_r":[0.2,-0.02,1.5]},{"t":22.7,"hand_r":[0.12,0.08,1.78]},'
    '{"t":23.25,"hand_r":[0.2,-0.02,1.5]},{"t":23.8,"hand_r":[0.12,0.08,1.78]},{"t":24.35,"hand_r":[0.2,-0.02'
    ',1.5]},{"t":24.9,"hand_r":[0.12,0.08,1.78]}],"on":"stairs:3"},{"name":"Tom","color":"orange","pose":"st'
    'and","at":[0.42,2.0],"facing":100,"keys":[{"t":0,"hand_r":[0.12,0.32,1.05],"hand_l":[-0.22,0.05,0.85],"h'
    'ead":[-45,18]},{"t":2.2,"head":[65,-15],"hand_l":[-0.22,0.1,0.9]},{"t":2.9,"hand_l":"speaker"},{"t":3.1,'
    '"hand_l":"speaker"},{"t":3.6,"hand_l":[-0.22,0.05,0.85]},{"t":4.6,"head":[65,-15]},{"t":5.4,"head":[-45,'
    '18]},{"t":11.0,"head":[-35,8]},{"t":12.6,"head":[-45,18]},{"t":17.4,"head":[-45,18]},{"t":18.0,"head":[-'
    '48,22],"lean":4},{"t":20.8,"laugh":[20.8,21.7],"lean":0},{"t":22.5,"head":[-45,18]}],"on":"hall"},{"name'
    '":"Lucy","color":"purple","pose":"stand","at":[0.68,3.8],"facing":150,"keys":[{"t":0,"hand_r":[0.0,0.3,'
    '1.1],"hand_l":[-0.05,0.28,1.05],"head":[-25,5]},{"t":3.0,"hand_r":[0.0,0.3,1.25],"head":[0,-10]},{"t":5.'
    '0,"hand_r":[0.0,0.3,1.1],"head":[-25,5]},{"t":10.0,"hand_r":[0.0,0.3,1.25],"head":[0,-10]},{"t":12.0,"ha'
    'nd_r":[0.0,0.3,1.1],"head":[-25,5]},{"t":15.5,"hand_r":[0.0,0.3,1.25],"head":[0,-10]},{"t":18.0,"hand_r"'
    ':[0.0,0.3,1.1],"head":[-25,5]},{"t":20.8,"laugh":[20.8,21.7]},{"t":23.0,"hand_r":[0.0,0.3,1.25]}],"on":"'
    'hall"}]}')


class MarleneInBlocks(unittest.TestCase):
    """Result 12: Grace's fixed scene rewritten in blocks (grace/scene-blocks.json) passes check."""

    def test_grace_in_blocks_passes_check(self):
        reel = tempfile.mkdtemp()
        os.makedirs(os.path.join(reel, "previz"))
        open(os.path.join(reel, "song-cut.mp3"), "wb").write(b"x")
        json.dump({"line_gaps": [[4.48, 6.28], [10.48, 11.51], [15.19, 17.63], [20.51, 21.6]]},
                  open(os.path.join(reel, "words.json"), "w"))
        s = dict(copy.deepcopy(MARLENE_BLOCKS), _dir=os.path.join(reel, "previz"))
        self.assertEqual(previz.check(s), [])
        self.assertEqual(previz.warnings(s), [])
        pl = previz_place.expand(s)
        steps = [p for p in pl.prims if p["kind"] == "step"]
        self.assertEqual((len(steps), round(steps[-1]["at"][2] + steps[-1]["size"][2] / 2, 6)), (15, 2.8))
        self.assertEqual(pl.people["Grace"]["support"], ["stairs.step3"])


if __name__ == "__main__":
    unittest.main()
