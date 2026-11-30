#!/usr/bin/env python3
"""Cut the reel's song and write its sung words in seconds of the cut (SKILL.md step 5).

  python3 cut_song.py <song.mp3> <vendor words .json> <pieces> --out <reel folder> [--opening <s>]
                      [--beats <saved output of `ve.py beats <song.mp3>`>] [--gap 0.5] [--line <s>]

<pieces> are SONG seconds kept in order: "1.18-5.92,18.60-32.02", or with a decimal comma "1,18-5,92; 18,60-32,02"
(several pieces are then split by ";" or spaces; one piece may be "1,18-29,68"). With two or more pieces --beats is required: every seam must cut out whole
bars — both sides of a seam on the same beat of the bar, and the removed time equal to the grid's time between those
beats (in our tests a splice off the bar was heard). The bar count of `ve.py beats` assumes 4/4 (its own estimate).

Writes <reel>/song-cut.mp3 (pieces joined, 10 ms fades at seams, never retimed) and <reel>/words.json:
{"source", "cut", "words": [{"w","start","end"}], "gaps", "line_gaps", "seconds"}:
- words — every word sung inside a kept piece (a word cut by a seam counts from the seam; a warning names it), in
  seconds of song-cut.mp3. The song enters the reel at --opening (the hand-off's song.enters_at): the end of the
  opening line, 0.5–1 s after the touch that starts it, or 0 when the song opens the reel. A reel second = a second
  here + --opening. video-edit places the song there itself;
- gaps — stretches with no singing >= --gap s (default 0.5 s: the shortest spoken line in the hit reels we measured
  lasted that long, so a shorter pause cannot hold one);
- line_gaps — the gaps that start right after the last word of a lyric line, by the lines of the vendor's
  composition_plan (top level, or inside "request" when your music script saved the whole request); the silence before the first sung word
  is not one — a line answers a sung line; null (with a warning) when the file has no plan or its words differ from the sung ones — a comma
  cannot tell a line end from "Dan," inside a line. A hero line may sit only in one of these, and only if it fits.
The words file is ElevenLabs Music `words_timestamps` ([{"word","start_ms","end_ms"}], with its composition_plan), or a plain
[[start, end, word], ...] in seconds (e.g. Whisper word timestamps). A plain list has no lines, so line_gaps is null; to get
them, wrap the words as {"words_timestamps": [...], "composition_plan": {"chunks": [{"text": "<the lyrics, one line per
line>"}]}} — the lyrics must match the sung words word for word.
Refused: a take longer than 30 s — the opening plus the cut (the limit of the video model, owned by seedance-video);
with --line <s> (how long the hero's line sounds, ~0.3 s a word), a cut with no pause between lines at least
LINE_SPARE longer than the line. With --line, line_gaps keeps only the pauses that hold the line with that spare —
the hero line is placed in one of them, so a narrow one cannot be taken.
Nothing is written when a check fails.

Prints, for each pause in line_gaps, how loud the music is there in the voice band 1–4 kHz against the cut's median
half-second (dB, minus = quieter), second by second in a long pause, and marks the quietest pause. The song does not
dip under a line, and the line sits in the pause right after the sung line it answers; the levels help choose WHICH
sung line the hero answers and which seconds of a long pause the line takes. Printed only — words.json keeps its
format (video-edit reads it).
"""

import argparse
import json
import math
import os
import re
import statistics
import subprocess
import sys
from array import array

BEAT_TOLERANCE = 0.05  # s; our number: a seam farther than this from a beat of the grid is refused
# Hz: where speech is understood — the band video-edit compares a line with the music in
BAND = (1000, 4000)
LEVEL_SR = 16000  # Hz the cut is decoded at for the levels: enough for 4 kHz
# s. The reference is our choice: the median of the cut's half-seconds in the speech
# band — the music's typical level where a voice is heard. It is not video-edit's
# median (that one is full-band) and not a threshold: a line in a pause +7.7 dB over
# this median still stood +6.5 dB over the music (one of our reels). It ranks pauses against
# each other; the median, not the mean, so one loud chord or a silent tail does not
# move it.
HALF = 0.5
SILENT_DB = -120.0  # dBFS given to digital silence (the log of zero)
# s; our choice: a pause this long holds a short line (~0.3 s a word) in more than one
# place, so its levels are printed second by second too — a closing chord is loud at
# its start and quiet at its end
LONG_PAUSE = 2.0


def norm(w):
    return re.sub(r"[^a-z0-9']", "", w.lower())


def load_vendor(path):
    d = json.load(open(path))
    if isinstance(d, dict) and "words_timestamps" not in d:
        sys.exit(
            f"{path}: no words_timestamps — give the vendor words file of the music cut"
        )
    raw = d["words_timestamps"] if isinstance(d, dict) else d
    words = []
    for x in raw:
        if isinstance(x, dict):
            words.append((x["start_ms"] / 1000, x["end_ms"] / 1000, x["word"]))
        else:
            words.append((float(x[0]), float(x[1]), str(x[2])))
    lines = []
    if isinstance(d, dict):
        plan = (
            d.get("composition_plan")
            or (d.get("request") or {}).get("composition_plan")
            or {}
        )
        for chunk in plan.get("chunks", []):
            for line in chunk.get("text", "").splitlines():
                if line.strip() and not line.strip().startswith("["):
                    lines.append([norm(t) for t in line.split() if norm(t)])
    return words, lines


def line_end_flags(words, lines):
    """True for each vendor word that ends a lyric line; None when the plan is missing or does not match."""
    tokens = [t for line in lines for t in line]
    if not lines or [norm(w) for _, _, w in words if norm(w)] != tokens:
        return None
    ends, k = set(), 0
    for line in lines:
        k += len(line)
        ends.add(k - 1)
    flags, k = [], 0
    for _, _, w in words:
        if norm(w):
            flags.append(k in ends)
            k += 1
        else:
            flags.append(False)
    return flags


def parse_cut(spec):
    spec = spec.strip()
    if re.search(r"[;\s]", spec):
        parts = [p.strip(",") for p in re.split(r"[;\s]+", spec)]
    elif spec.count("-") == 1:
        parts = [spec]  # one piece: a comma here is a decimal comma
    else:
        parts = spec.split(",")
    cut = []
    for part in filter(None, parts):
        try:
            a, b = (float(x.replace(",", ".")) for x in part.split("-"))
        except ValueError:
            sys.exit(
                f"bad piece {part!r}: write from-to in song seconds, e.g. 1.18-5.92"
            )
        if b <= a:
            sys.exit(f"bad piece {part}: end must be after start")
        if cut and a < cut[-1][1]:
            sys.exit(f"pieces must go forward in the song: {part}")
        if cut and a == cut[-1][1]:
            sys.exit(f"pieces touch at {a} s — write them as one piece")
        cut.append([a, b])
    return cut


def parse_beats(text):
    """`ve.py beats` lines «bar N: t1 t2 t3 t4» -> [(time, beat index in the bar)]."""
    beats = []
    for line in text.splitlines():
        m = re.match(r"\s*bar\s+\d+:\s*(.*)", line)
        if m:
            beats += [(float(t), i) for i, t in enumerate(m.group(1).split())]
    return beats


def check_seams(cut, beats):
    if not beats:
        sys.exit(
            "the beat file has no «bar N:» lines — save the output of `ve.py beats <song>`"
        )
    last = max(b[0] for b in beats)
    for (_, end), (start, _) in zip(cut, cut[1:]):
        found = []
        for t in (end, start):
            if t > last + BEAT_TOLERANCE:
                sys.exit(
                    f"seam {end}->{start}: {t} s is past the end of the beat grid ({last} s) — cut earlier"
                )
            near = min(beats, key=lambda b: abs(b[0] - t))
            if abs(near[0] - t) > BEAT_TOLERANCE:
                sys.exit(
                    f"seam {end}->{start}: {t} is not on a beat of the grid (±{BEAT_TOLERANCE} s)"
                )
            found.append(near)
        if found[0][1] != found[1][1]:
            sys.exit(
                f"seam {end}->{start}: beat {found[0][1] + 1} of its bar -> beat {found[1][1] + 1} — not whole bars; "
                "move one side to the same beat of the bar"
            )
        removed, grid = start - end, found[1][0] - found[0][0]
        if abs(removed - grid) > BEAT_TOLERANCE:
            sys.exit(
                f"seam {end}->{start}: removes {removed:.2f} s, the beats there are {grid:.2f} s apart"
            )


def reel_words(words, cut, gap, ends=None):
    known = ends is not None
    ends = ends if known else [False] * len(words)
    out, flags, offset = [], [], 0.0
    for a, b in cut:
        for (s, e, w), end in zip(words, ends):
            if (
                s < b and e > a
            ):  # sung inside the piece, even if the word started before the seam
                start, stop = (
                    round(max(s, a) - a + offset, 2),
                    round(min(e, b) - a + offset, 2),
                )
                out.append({"w": w, "start": start, "end": stop})
                flags.append(end and e <= b)
        offset += b - a
    total = round(offset, 2)
    gaps, line_gaps, prev, prev_end = [], [], 0.0, False
    for x, end in zip(out + [{"start": total, "end": total}], flags + [False]):
        if x["start"] - prev >= gap:
            g = [round(prev, 2), round(x["start"], 2)]
            gaps.append(g)
            if prev_end:
                line_gaps.append(g)
        if x["end"] >= prev:
            prev, prev_end = x["end"], end
    return out, gaps, (line_gaps if known else None), total


def split_words(words, cut):
    """Words a cut point falls inside: [(cut second, word, start, end)]."""
    points = [t for piece in cut for t in piece]
    return [(t, w, s, e) for t in points for s, e, w in words if s < t < e]


def duration(path):
    probe = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "format=duration",
        "-of",
        "csv=p=0",
        path,
    ]
    return float(
        subprocess.run(probe, capture_output=True, text=True, check=True).stdout
    )


def cut_audio(song, cut, dst):
    parts = []
    for i, (a, b) in enumerate(cut):
        d = b - a
        fades = f"afade=t=in:d=0.01,afade=t=out:st={max(d - 0.01, 0)}:d=0.01"
        parts.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,{fades}[p{i}]")
    joined = "".join(f"[p{i}]" for i in range(len(cut)))
    graph = ";".join(parts) + f";{joined}concat=n={len(cut)}:v=0:a=1[o]"
    cmd = [
        "ffmpeg",
        "-y",
        "-loglevel",
        "error",
        "-i",
        song,
        "-filter_complex",
        graph,
        "-map",
        "[o]",
    ]
    subprocess.run(cmd + ["-c:a", "libmp3lame", "-q:a", "2", dst], check=True)


def band_samples(path):
    """The audio decoded mono at LEVEL_SR through BAND: two 2-pole high-passes and two
    low-passes (~24 dB per octave each side), so the bass and drums under a pause do not
    read as music in the voice band."""
    lo, hi = BAND
    af = f"highpass=f={lo},highpass=f={lo},lowpass=f={hi},lowpass=f={hi}"
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-af", af, "-ac", "1"]
    cmd += ["-ar", str(LEVEL_SR), "-f", "s16le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = array("h")
    x.frombytes(raw[: len(raw) // 2 * 2])
    if sys.byteorder == "big":
        x.byteswap()
    return x


def dbfs(x):
    ms = sum(v * v for v in x) / len(x) if len(x) else 0.0
    return 10 * math.log10(ms / 32768**2) if ms > 0 else SILENT_DB


def pause_levels(x, sr, pauses):
    """dB of each pause [t0, t1] (seconds of the signal x, song-cut.mp3) against the median half-second of the
    whole signal; minus = quieter."""
    n = int(sr * HALF)
    halves = [dbfs(x[i : i + n]) for i in range(0, len(x) - n + 1, n)] or [dbfs(x)]
    median = statistics.median(halves)
    return [
        round(dbfs(x[int(t0 * sr) : int(t1 * sr)]) - median, 1) for t0, t1 in pauses
    ]


def seconds_from(t0, t1):
    """Starts of the 1-s stretches of a pause; a last stretch shorter than HALF is left out."""
    out, t = [], t0
    while t1 - t >= HALF:
        out.append(round(t, 2))
        t += 1
    return out


def level_lines(x, sr, pauses):
    """The printout of the pause levels: one line a pause, the quietest marked, and a
    long pause also second by second."""
    levels = pause_levels(x, sr, pauses)
    out = []
    for (t0, t1), lv in zip(pauses, levels):
        mark = "  <- quietest" if lv == min(levels) else ""
        out.append(f"  {t0:.2f}–{t1:.2f} s: {lv:+.1f} dB{mark}")
        if t1 - t0 >= LONG_PAUSE:
            steps = [[t, min(t + 1, t1)] for t in seconds_from(t0, t1)]
            by = ", ".join(
                f"{s0:.2f}–{s1:.2f} {v:+.1f}"
                for (s0, s1), v in zip(steps, pause_levels(x, sr, steps))
            )
            out.append(f"    by second: {by}")
    return out


# s a pause between lines must outlast the hero's line by: the video models say the line off its planned second —
# −0.5…+1.15 s in one batch of takes, 0.35–1.2 s early in both takes of another reel (a 1.0-s line in a 1.04-s
# pause landed on a sung word, and the song had to be re-cut by hand). video-edit names the shift of the cut that puts
# the pause back under the voice; the spare is the room that shift needs.
LINE_SPARE = 1.0


def line_room(line_gaps, line):
    """The pauses between lines that hold the hero's line of `line` s with LINE_SPARE to spare."""
    return [g for g in line_gaps or [] if g[1] - g[0] >= line + LINE_SPARE - 1e-9]


def line_problem(line_gaps, line):
    """Why no pause between lines can hold the hero's line of `line` s with LINE_SPARE to spare, or None."""
    if line_gaps is None:
        return (f"--line {line:g}: line_gaps is null — no lyric plan matching the sung words, so the pauses between "
                "lines are unknown: the words file must split the song into lines (SKILL.md step 5)")
    if line_room(line_gaps, line):
        return None
    widest = max((round(g[1] - g[0], 2) for g in line_gaps), default=0)
    return (
        f"--line {line:g}: no pause between lines holds it with {LINE_SPARE:g} s to spare (the widest is {widest:g} s, "
        f"needs {line + LINE_SPARE:g}) — the models say a line up to 1.2 s off its second: a shorter line, another "
        "window of the song with a longer pause, or no hero line"
    )


def take_problem(total, opening):
    """Why the opening line plus the cut do not fit one take, or None."""
    if opening < 0:
        return f"--opening {opening}: the song cannot enter before the reel starts"
    if opening + total > 30:
        return (
            f"opening {opening} s + cut {total} s = {round(opening + total, 2)} s; a take is at most 30 s "
            "(the limit of the video model, owned by seedance-video)"
        )
    return None


def main():
    p = argparse.ArgumentParser()
    p.add_argument("song")
    p.add_argument("words")
    p.add_argument("cut")
    p.add_argument("--out", required=True)
    p.add_argument("--beats", help="file with the output of `ve.py beats <song>`")
    p.add_argument("--gap", type=float, default=0.5)
    p.add_argument(
        "--opening",
        type=float,
        default=0.0,
        help="reel second the song enters (song.enters_at): the opening line's end, or 0 when the song opens the reel",
    )
    p.add_argument(
        "--line",
        type=float,
        help="seconds the hero's line in a pause of the song sounds (~0.3 s a word); a pause must outlast it by "
        "LINE_SPARE",
    )
    a = p.parse_args()
    cut = parse_cut(a.cut)
    if len(cut) > 1:
        if not a.beats:
            sys.exit(
                "two or more pieces: give --beats (save `ve.py beats <song>` to a file) so seams are checked"
            )
        check_seams(cut, parse_beats(open(a.beats).read()))
    length = duration(a.song)
    if cut[-1][1] > length + 0.05:
        sys.exit(f"the last piece ends at {cut[-1][1]} s, the song is {length:.2f} s")
    words, lines = load_vendor(a.words)
    ends = line_end_flags(words, lines)
    out, gaps, line_gaps, total = reel_words(words, cut, a.gap, ends)
    if take_problem(total, a.opening):
        sys.exit(take_problem(total, a.opening))
    if a.line is not None:
        if line_problem(line_gaps, a.line):
            sys.exit(line_problem(line_gaps, a.line))
        line_gaps = line_room(line_gaps, a.line)   # the hero line goes into one of these, a narrow one is not offered
    for t, w, s, e in split_words(words, cut):
        print(
            f"warning: the cut at {t} s splits the word «{w}» ({s}–{e} s)",
            file=sys.stderr,
        )
    if line_gaps is None:
        print(
            "warning: no lyric plan matching the sung words — line_gaps is null, the hero line cannot be placed",
            file=sys.stderr,
        )
    os.makedirs(a.out, exist_ok=True)
    cut_audio(a.song, cut, os.path.join(a.out, "song-cut.mp3"))
    result = {
        "source": os.path.abspath(a.words),
        "cut": cut,
        "words": out,
        "gaps": gaps,
        "line_gaps": line_gaps,
        "seconds": total,
    }
    json.dump(
        result,
        open(os.path.join(a.out, "words.json"), "w"),
        ensure_ascii=False,
        indent=1,
    )
    print(f"{total} s, {len(out)} words, gaps: {gaps}, between lines: {line_gaps}")
    if a.opening:
        print(
            f"in the reel the song enters at {a.opening} s: add {a.opening} to every second above "
            f"(the reel is {round(a.opening + total, 2)} s)"
        )
    if line_gaps:
        band = band_samples(os.path.join(a.out, "song-cut.mp3"))
        print(
            "music in the voice band 1–4 kHz in each pause between lines, "
            "against the cut's median half-second:"
        )
        print("\n".join(level_lines(band, LEVEL_SR, line_gaps)))


if __name__ == "__main__":
    main()
