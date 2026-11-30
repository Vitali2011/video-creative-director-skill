#!/usr/bin/env python3
"""previz — the grey 3D draft of a reel in Blender, from one scene file (SKILL.md, step 6).

    python3 previz.py check scene.json                 free, no Blender: the scene file against the scenario's rules
    python3 previz.py handoff scene.json               after a READY build: shots, captions, lines, the song's entry and
                                                       level and the take's length into <reel>/handoff-cd.json — the
                                                       scene file is their one owner
    python3 previz.py build scene.json [--out DIR]     Blender headless → DIR (default: the scene file's folder,
                                                       <reel>/previz/):
        previz-clean.mp4   the draft for the video model: grey shapes, the shots cut on their seconds, no marks
        previz-clean.json  its record: sha256 of the clean draft, seconds, cuts, the shots in handoff-cd.json form, who
                           each coloured figure is, READY or not — the video skills take a draft only with its READY
                           record of the same bytes
        previz-owner.mp4   the same with the shot bar, the captions, the spoken lines and the song — for the owner
        sheet.jpg          the middle frame of every shot; overhead.png — the places from above
        report.txt         what the draft breaks of the scenario's rules (FAIL / WARN / PASS)

Run it with Pillow for the owner's (the user's) video: `uv run --no-project --python 3.12 --with pillow python previz.py build …`.
Blender: /Applications/Blender.app (macOS), or the BLENDER environment variable (a path or a command on PATH, e.g.
BLENDER=blender on Linux). Built and run with Blender 5.3; the script uses only the Workbench engine, primitive meshes and
keyframes, and does not check the version. Nothing is paid, nothing leaves the machine.

Why a draft: the grey draft goes into the video model as the reference of the camera, the cuts and the blocking; in our
trial two video models repeated a 10-shot draft within 0.08 s, and a blind judge put both takes above the takes without it.
The vendor recommends «a simple coarse-grained model… simple geometric primitives» for 3D clay references (Seedance 2.5
prompt guide, «3D clay-model reference/rendering»).

The scene file (JSON; metres, degrees, seconds of the reel; +Y = forward, +Z = up; `parent` makes coordinates the
parent's own and moves with it):
    seconds, fps 24, size [480, 854], sky [r, g, b], ground (the ground's colour, «grass»)
    The place — blocks (previz_place.py expands them and the objects into one list of box primitives, each with its
    kind — ground, floor, wall, ceiling, step, landing, banister, road, sidewalk, lot, furniture, prop, vehicle,
    legacy — and its place; `check`, the Blender build and the tests read that list; boxes only, no Booleans):
    rooms [{name, at [x0, y0], size [w, d], floor, height, wall?, sides?, ceiling?, place?, color?, floor_color?,
            ceiling_color?}]
        at/size — the footprint rectangle; floor — its level; height — floor to ceiling; wall — the walls' thickness
        (0.1), inside the footprint; sides {n|s|e|w: «solid» (the default) | «open» (no wall) | openings}: openings
        [{kind door|window|arch, offset (along the wall from its west or south end), width, height, sill (a window's,
        above the floor; a door and an arch start at the floor)}] — the wall is boxes around each hole, nothing inside
        it; ceiling true (the default) | false. A room on another stands on its ceiling: its floor = the lower floor +
        height + 0.2 (the slab) — one slab, the lower room's ceiling is the upper room's floor; any other overlap is
        refused.
    landings [{name, at [x0, y0], size [w, d], level, place?}]  a platform whose top is at `level`
    stairs [{name, from (a room), at [x, y] (the foot of the first step, mid-width), dir n|s|e|w, width, to (a room or a
            landing), banister? auto|left|right|both|none}]
        n = ceil(rise / 0.19) steps, riser = rise / n, tread 0.27 (IRC: riser ≤ 196 mm, tread ≥ 254 mm); the top tread
        is level with the upper floor (Archipack). Refused: a run that does not fit inside the lower room's walls, a
        flight whose top tread does not reach the upper floor. Every slab over the flight with less than 2.03 m over a
        step gets a hole there (the slab is boxes around it: the stairwell); a banister rises on each side not against
        a wall.
    street {name?, axis x|y, at (the centre line across), from, to (along), road (width), sidewalk (width), curb?,
            place?, lots [{side l|r (l — the lower coordinate across), kind house|shop|tree, from (the first centre
            along), count, spacing (centre to centre, not under the lot's size along), setback (from the sidewalk),
            size [along, across, height], name?}]} — lots are named «<kind>_<side><i>» (shop_r0 …)
        The ground is the half-space z ≤ 0: a thing at z = 0 rests on it anywhere; anything may go below it.
    places: a block or a thing names its `place`; then each shot names one (shots[].place) — in a shot are the
        primitives of its place and of no place; the build hides every other place's objects at its cuts
        (hide_render and hide_viewport keys) and the report's rays pass them.
    objects [{name, shape, at, rot?, parent?, color?, keys?, spin?, role?, look?, roof?, held_by?, kind?, on?, hang?,
              place?, limit_mph?, …}]
        shape: box (size [x, y, z]) | ball (r) | cyl (r, h, axis z|x|y) | cone (r, h) | car (a hollow left-hand-drive
        sedan; its anchors <name>.seat_l / seat_r / rear_seat / wheel / dash / console / rear_window are points to put
        people, hands and cameras at). keys [{t, at?, rot?, cut?}]; spin = degrees a second around its own axis.
        kind furniture | prop | vehicle (a car is a vehicle; held or parented — a prop; a raw box with neither `kind`,
        `on` nor `hang` is legacy). `on` — its support: a room (its floor), «stairs:<n>» (<flight>:<step>), a landing,
        an object, a block's primitive («main.walk_r», «shop_r0»), «ground», a car seat («car.seat_l»: the car becomes
        its parent); its `at` is then [x, y] and z comes from the support. `hang` «<room>:<side>» (that wall inside) or
        «<thing>:<side>» (that box's side) — a photo, a wreath, a sign: the coordinate across the wall comes from the
        wall, the rest from `at`; never in an opening.
        role — what the model renders this shape as («a newer blue pickup truck»): a story thing. look — the input that
        shows it («Image 2»); a story thing seen in two shots without one changes between shots. roof: hidden from above.
        held_by «<person>.hand_r» — the thing moves with that hand (at = offset in the hand's space).
    people [{name, color, pose sit|stand, at, facing, parent?, on?, keys?}]
        at — a point or an anchor («car.seat_l»); `on` as for objects (feet — or the seat — on the support, z from
        it); facing — degrees, 0 = +Y. keys [{t, head?, hand_l?, hand_r?, lean?, at?, turn?, cut?}]: head [yaw, pitch]
        (+yaw = to the person's own left, +pitch = up), hands [x, y, z] in the person's
        own space (x to the right, y forward, z up from the seat or the feet) or an anchor / object name; lean — torso
        forward, degrees; laugh [t0, t1] — the torso shakes. Colours: one per person, the prompt maps them («the orange
        model in Video 1 is Ted»).
    shots [{t, end, size, angle, move, event, cam, aim, lens, parent?, cam_end?, place?}]
        t/end/size/angle/move/event — the same as handoff-cd.json `shots`; cam — the camera's place, aim — a point, an
        object or «<person>.head»; lens in mm (16 wide … 50 close); cam_end — where a push-in ends.
    Motion: a key goes on its exact time, frame = t × fps + 1 (a subframe kept); shot markers on whole frames. A jump
        is a key with `cut`: true on a shot's first second — it sits on that shot's marker and the key before it holds
        (CONSTANT) up to it.
    lines [{who, text, t, end}]  the spoken lines (the opening first); captions [{t, end, text, kind}] as in handoff-cd
    song {file, at, cue?, level?}  the cut song and the reel second it enters (song.enters_at); paths relative to the file.
                                  at ≤ 0.5 — the song opens the reel and there is no opening line (which start a reel
                                  takes is the project profile's). cue — the second of the action in the picture that
                                  starts it (a finger on the phone, a hand on the radio): the song enters 0.5–1 s after
                                  it. level [[t, dB], …] — the song's level over the
                                  reel, linear between points, 0 = as cut, never above: an action that turns it up turns it up at
                                  that second (handoff-cd.json `song.level`, video-edit plays it)

The notes of the person who approved the trial reels are rules of `check`. The song started before the play button was
pressed — now the song enters 0.5–1 s after its cue, never before it (the models press up to 0.65 s late; the delay
holds that); the music faded before the reel ended — the song plays to the end of the take; the opening line had no
subtitle — every spoken line has a caption of kind `line`; a hand turned the volume up and nothing changed — `level`. And no shot asks the model for what it
does not perform (seedance-video's `unperformable`: nodding to the beat, a bitten lip, a phone's screen).

The place's physics is a rule of `check` too, on every rendered frame of the take (in our takes stairs ran into the
ceiling and a car drove through a building; FAIL refuses the build, WARN goes to the report):
    `keys a frame apart, jumps on cuts` — two keys of one thing's one property under one frame (1/fps) apart without
        `cut` (keys at 16.58 and 16.6 s fell on one frame and the car slid 5.6 s through the mall); a `cut` off a
        shot's first second; a key before a cut on or after the cut's frame; a key's at/rot not [x, y, z]
    `the place is built from blocks` — a block that cannot stand (see the blocks above) is refused, not repaired
    `every shot in its place` — a scene with places: a shot names one of them
    `solids do not interpenetrate` — two solids deeper than 2 cm into each other; not: generated joints (block with
        block), parent and child, a held thing, a thing and its support, an overlap below the ground, two places'
        things; WARN when one of the two is a raw (legacy) box
    `every thing rests on a support` — a thing's bottom within ±2 cm of the top of a solid under its middle or of the
        ground (a bottom at or below z = 0 rests on the ground's half-space); not: hung, held, parented, wholly below
        the ground; a raw box too, as anyone's
    `headroom over steps, landings and people` — under 2.03 m (IRC R311.7.2, 6 ft 8 in) over a step, a landing or
        the spot where a person stands
    `a moving thing enters no solid` — on a rendered frame a moving thing in a static solid of its shot
    `nothing stands on the road` — a static thing (no keys) on a street's road
    `vehicles drive along their axis, under the limit` — a vehicle moving more than 2 cm a frame across its own +Y
        (a car does not slide sideways: turn it with `rot` keys), or faster than 25 mph (11.2 m/s; FHWA's residential
        limit — the handbook's own words not read here) or its own `limit_mph`; a jump on a cut is no motion
    `people stand apart, on a support, in no solid` — two bodies under 0.1 m apart; a body in a solid (not its
        support, its parent, what it holds); feet (a seat for a sitting person) off a support by more than 2 cm. A
        body: the legs (0.34 × 0.14 m) and the torso with the head (0.38 × 0.26 m), upright — a lean is not measured
    `the camera in its place, in no solid` — the camera inside a solid or a body (not what carries it), under the
        floor (below the ground or the room's floor), outside the box of its shot's place
    `architecture is built as a room / street` — WARN: a raw box 5 m long or 2.4 m tall is architecture (ours:
        longer than a 4.6-m car, a storey high)
And of `judge`, from Blender's measures: `nobody in the gap of two who come together` — FAIL when a third person's box
on screen sits between two people whose boxes move toward each other (in one take the daughter between her parents
turned into a translucent ghost when her mother leaned to her father).
"""
import io
import json
import math
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import previz_place  # noqa: E402  (beside this file; Blender runs this one as a script)

FPS, SIZE = 24, (480, 854)
PEOPLE_COLOURS = ("orange", "teal", "purple", "yellow", "green", "pink", "blue", "red")   # plain words the prompt names
PALETTE = {"orange": (0.95, 0.5, 0.12), "teal": (0.1, 0.62, 0.62), "purple": (0.55, 0.3, 0.75),
           "yellow": (0.95, 0.85, 0.2), "green": (0.3, 0.7, 0.3), "pink": (0.95, 0.45, 0.65), "blue": (0.2, 0.3, 0.75),
           "red": (0.85, 0.2, 0.15), "white": (1, 1, 1), "snow": (1, 1, 1), "grey": (0.55, 0.55, 0.57),
           "dark": (0.22, 0.22, 0.24), "wood": (0.6, 0.42, 0.2), "maroon": (0.42, 0.2, 0.2), "road": (0.4, 0.4, 0.42),
           "grass": (0.45, 0.55, 0.4), "house": (0.7, 0.68, 0.64), "black": (0.08, 0.08, 0.09), "cream": (0.9, 0.86, 0.75)}
SHAPES = ("box", "ball", "cyl", "cone", "car")
CAPTION_TOP = 0.24      # share of the height from the top: ve's safe zone (0.14, Meta's guide for Reels) plus a one-line
#                         plate. A head above it leaves no band over the heads, and video-edit lays the top caption
#                         under the face there — a WARN, so the author sees which shots (once the draft's bare heads
#                         passed, the models shot closer and with hats, and three captions lay on hats)
FACE_BAND = 0.03        # head height (share of the frame) from which a face takes the caption band: video-edit finds faces
#                         from 0.0008 of the frame's area (~18 px of 854 for the face, ×1.45 for the hair) — derived, ours
OPENING_BY = 3.5        # s: the opening line ends by then (the reel rulebook)
SONG_AFTER = 0.5        # s: the song enters at most this long after the opening line (+ CUE_DELAY's 1 s with a touch)
SONG_FIRST = 0.5        # s: a song that enters by then opens the reel — no opening line (video-edit: sound from frame 1)
CUE_DELAY = (0.5, 1.0)  # s from the touch to the song (the reel rulebook)
# video-edit's numbers of the finished file (its ve.py owns them, test_previz pins them equal): a scene that breaks them
# passed the draft and the intake and failed the finished reel — after the take was paid (found by a cold audit)
CAPTION_CPS, READ_ALOUD_WPM, READ_SPARE, MAX_LAYERS, CAPTION_HOLE = 20, 183, 1.0, 2, 0.1
READ_KINDS = ("hook", "plate", "question", "thought")   # captions read, not heard
CAPTION_KINDS = ("hook", "thought", "lyric", "line", "question")   # the kinds video-edit's intake knows
SONG_SHORT = 1.0        # s: the song may stop at most this long before the take ends
FACE_MIN = 0.05         # head height as a share of the frame: smaller, the viewer does not see who speaks
STEP = 0.25            # s between the moments the draft is measured
FACING = -0.17          # cos 100°: a face turned further from the camera than a profile is the back of the head
SEEN_SHARE = 0.7        # of the moments of the opening line its speaker's face is seen


def die(msg):
    sys.exit(msg)


def load(path):
    spec = json.load(open(path, encoding="utf-8"))
    spec.setdefault("fps", FPS)
    spec.setdefault("size", list(SIZE))
    for k in ("objects", "people", "shots", "lines", "captions"):
        spec.setdefault(k, [])
    spec["_dir"] = os.path.dirname(os.path.abspath(path))
    return spec


def color(c, default="grey"):
    c = c if c is not None else default
    if isinstance(c, str):
        if c not in PALETTE:
            raise ValueError(f"colour {c!r}: one of {', '.join(sorted(PALETTE))} or [r, g, b]")
        return PALETTE[c]
    return tuple(c)


def opening_of(spec):
    """The opening line — the first line of a reel whose song enters after SONG_FIRST — or None: the song opens the reel."""
    at = (spec.get("song") or {}).get("at", 0)
    return spec["lines"][0] if spec["lines"] and at > SONG_FIRST else None


def hero_of(spec):
    """The hero's line in a pause of the song: the line that is not the opening, or None."""
    rest = spec["lines"][1:] if opening_of(spec) else spec["lines"]
    return rest[0] if rest else None


def unperformable(text):
    """What the text asks of the video model that it does not perform — seedance-video's list, one home for both."""
    home = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "seedance-video", "scripts")
    sys.path.insert(0, home)
    try:
        import sv
        return sv.unperformable(text)
    except (ImportError, AttributeError):
        die(f"{os.path.normpath(home)}/sv.py has no `unperformable` — the seedance-video skill beside this one is missing "
            "or older than this skill: update the installed skills together")


def shown(text):
    """A caption's text as the viewer reads it: no *…* marks, no emoji at its end."""
    return re.sub(r"[^\x00-\x7f]+$", "", str(text).replace("*", "")).strip()


def caption_errors(spec):
    """The captions against video-edit's rules of the finished file, while a fix is still free. → problems."""
    caps = [c for c in spec["captions"] if isinstance(c.get("t"), (int, float)) and isinstance(c.get("end"), (int, float))
            and c["end"] > c["t"]]
    bad, sec, edge, holes = [], spec.get("seconds") or 0, 0.0, []
    for c in sorted(caps, key=lambda c: c["t"]):
        if c["t"] - edge > CAPTION_HOLE:
            holes.append(f"{edge:g}–{c['t']:g}")
        edge = max(edge, c["end"])
    if sec - edge > CAPTION_HOLE:                  # a scene with no caption at all is one hole: video-edit refuses it
        holes.append(f"{edge:g}–{sec:g}")
    odd = sorted({str(c.get("kind")) for c in spec["captions"]} - set(CAPTION_KINDS))
    if odd:
        bad.append(f"caption kind {', '.join(odd)} — one of {', '.join(CAPTION_KINDS)} (video-edit's intake knows these)")
    if holes:
        bad.append(f"no caption at {', '.join(holes)} s — a caption stands on screen all the time: the next one starts "
                   "where the last ends, or the last one holds")
    many = [t for t in sorted({c["t"] for c in caps}) if sum(c["t"] <= t < c["end"] for c in caps) > MAX_LAYERS]
    if many:
        bad.append(f"more than {MAX_LAYERS} captions at once at {', '.join(f'{t:g}' for t in many)} s — which one leaves "
                   "is the project profile's order")
    for c in caps:
        # video-edit counts a thought without its emoji («words|emoji») and every other caption whole
        text = shown(c.get("text", "")) if c.get("kind") == "thought" else str(c.get("text", "")).strip()
        held = c["end"] - c["t"]
        if len(text) / max(0.1, held) > CAPTION_CPS + 1e-6:
            bad.append(f"caption «{text[:30]}»: {len(text) / held:.1f} chars/s, over {CAPTION_CPS} — a longer window or "
                       "fewer words")
        need = len(text.split()) * 60 / READ_ALOUD_WPM + READ_SPARE
        if c.get("kind") in READ_KINDS and held < need - 0.01:
            bad.append(f"caption «{text[:30]}» holds {held:.1f} s, reading it aloud takes {need:.1f} s — a longer window "
                       "or fewer words")
    for i, s in enumerate(spec["shots"], 1):
        size = str(s.get("size", "")).lower().replace("close up", "close-up")
        if "close-up" in size and "medium" not in size and any(
                a is not b and max(a["t"], b["t"], s.get("t", 0)) + 1e-6 < min(a["end"], b["end"], s.get("end", 0))
                for a in caps for b in caps):
            bad.append(f"shot {i} is a close-up with two captions at once — a face fills the frame and the second one "
                       "has no place off it: a medium shot there, or one caption")
    return bad


def check(spec):
    """The scene file against the scenario's rules, before Blender. → list of problems (FAIL lines)."""
    bad, names = [], set()
    sec = spec.get("seconds")
    if isinstance(sec, float) and sec.is_integer():
        sec = spec["seconds"] = int(sec)
    if not isinstance(sec, int) or isinstance(sec, bool) or not 4 <= sec <= 30:
        bad.append(f"seconds {sec!r}: the take's length in whole seconds, 4–30 (the video skills' --duration is whole)")
        sec = 0
    shots = spec["shots"]
    if not 4 <= len(shots) <= 6:
        bad.append(f"{len(shots)} shots — 4–6 (better 5) on 20–25 s; a shot has its own emotion or event of the brief "
                   "(10 shots were too many for the viewer; 5 read well)")
    edge = 0.0
    for i, s in enumerate(shots, 1):
        miss = [k for k in ("t", "end", "size", "angle", "move", "event", "cam", "aim") if s.get(k) in (None, "")]
        if miss:
            bad.append(f"shot {i}: no {', '.join(miss)} (t/end/size/angle/move/event as handoff-cd.json `shots`)")
            continue
        if abs(s["t"] - edge) > 1e-6:
            bad.append(f"shot {i} starts at {s['t']} s, the last one ended at {edge} s — shots run back to back from 0")
        if s["end"] <= s["t"]:
            bad.append(f"shot {i}: ends at {s['end']} s, before it starts")
        bad += [f"shot {i}: {x}" for x in unperformable(str(s["event"]))]
        edge = s["end"]
    if shots and sec and abs(edge - sec) > 1e-6:
        bad.append(f"the last shot ends at {edge} s, the take is {sec} s")
    for o in spec["objects"]:
        if not o.get("name") or o["name"] in names:
            bad.append(f"object {o.get('name')!r}: every object needs its own name")
        names.add(o.get("name"))
        if o.get("shape") not in SHAPES:
            bad.append(f"object {o.get('name')}: shape {o.get('shape')!r}, one of {', '.join(SHAPES)}")
        try:
            color(o.get("color"))
        except ValueError as e:
            bad.append(f"object {o.get('name')}: {e}")
    people = {p.get("name") for p in spec["people"]}
    earlier = set()
    for o in spec["objects"]:
        if o.get("parent") and o["parent"] not in names | people:
            bad.append(f"object {o['name']}: parent {o['parent']!r} is neither an object nor a person")
        elif o.get("parent") in names and o["parent"] not in earlier:
            bad.append(f"object {o['name']}: its parent {o['parent']} comes later in `objects` — list the parent first")
        earlier.add(o.get("name"))
    for who, items in (("person", spec["people"]), ("shot", spec["shots"])):
        for x in items:
            if x.get("parent") and x["parent"] not in names:
                bad.append(f"{who} {x.get('name', '')}: parent {x['parent']!r} is not an object")
            for key in ("at", "cam", "cam_end"):
                v = x.get(key)
                if isinstance(v, str) and v.split(".")[0] != x.get("parent"):
                    bad.append(f"{who} {x.get('name', '')}: {key} «{v}» is a point of {v.split('.')[0]} — give "
                               f"`parent`: «{v.split('.')[0]}», or it stays put while that moves")
    for o in spec["objects"]:
        hb = (o.get("held_by") or "").split(".")
        if o.get("held_by") and (hb[0] not in people or hb[-1] not in ("hand_l", "hand_r")):
            bad.append(f"object {o['name']}: held_by «<person>.hand_l» or «<person>.hand_r»")
    colours = set()
    for o in spec["objects"]:
        try:
            colours.add(color(o.get("color")))
        except ValueError:
            pass
    seen = {}
    for p in spec["people"]:
        if not p.get("name") or p["name"] in names:
            bad.append(f"person {p.get('name')!r}: every person needs a name of their own")
        names.add(p.get("name"))
        if p.get("pose", "stand") not in ("sit", "stand"):
            bad.append(f"{p['name']}: pose sit or stand")
        try:
            c = color(p.get("color"))
        except ValueError as e:
            bad.append(f"{p.get('name')}: {e}")
            continue
        if p.get("color") not in PEOPLE_COLOURS:
            bad.append(f"{p['name']}: a colour of {', '.join(PEOPLE_COLOURS)} — the prompt names the figure by it («the "
                       "orange model»)")
        elif c in seen.values() or c in colours:
            bad.append(f"{p['name']}: a colour of their own, not a thing's — the prompt maps each person to a figure by "
                       "its colour")
        seen[p["name"]] = c
    for c in spec["captions"]:
        if not (isinstance(c.get("t"), (int, float)) and isinstance(c.get("end"), (int, float)) and c["end"] > c["t"]):
            bad.append(f"caption «{c.get('text')}»: t and end, end after t")
    bad += caption_errors(spec)
    for ln in spec["lines"]:
        if ln.get("who") not in seen:
            bad.append(f"line «{ln.get('text')}»: who {ln.get('who')!r} is not one of the people")
        if not (0 <= ln.get("t", -1) < ln.get("end", -1) <= (sec or 1e9)):
            bad.append(f"line «{ln.get('text')}»: seconds {ln.get('t')}–{ln.get('end')} inside the take")
    first = opening_of(spec)
    if first and (first.get("t", 0) > 0.5 or first.get("end", 0) > OPENING_BY):
        bad.append(f"the opening line «{first['text']}» is said from the first second and ends by {OPENING_BY} s "
                   "(the reel rulebook)")
    for ln in spec["lines"]:
        if not any(c.get("kind") == "line" and c.get("t", 0) < ln.get("end", 0) and c.get("end", 0) > ln.get("t", 0)
                   for c in spec["captions"]):
            bad.append(f"the line «{ln.get('text')}» has no caption of kind line over its seconds — every spoken line "
                       "has its subtitle, the opening too")
    song = spec.get("song")
    if not song:
        bad.append("no song — the draft carries the cut song from `song.enters_at`: the owner judges the song with the "
                   "picture, the hand-off takes its entry from here")
    elif not song.get("file") or not os.path.isfile(os.path.join(spec["_dir"], song["file"])):
        bad.append(f"song {song.get('file')!r}: no such file beside the scene file")
    else:
        bad += song_errors(spec, media_seconds(os.path.join(spec["_dir"], song["file"])))
        bad += line_gap_errors(spec)
    if len(spec["lines"]) > 1 + bool(first):
        bad.append(f"{len(spec['lines'])} lines — the opening, if the reel has one, and at most one hero's line in a "
                   "pause of the song (handoff-cd.json carries one `line`)")
    spec["_physics"] = physics(spec) if movable(spec) else []
    return bad + [f"{rule}: {why}" for lvl, rule, why in spec["_physics"] if lvl == "FAIL"]


def movable(spec):
    """Is the scene whole enough to move frame by frame: whole seconds, every shot timed with a camera, every thing a
    shape, every person a name? (The rules above name what is missing.)"""
    sec = spec.get("seconds")
    shots = spec["shots"] and all(isinstance(s.get(k), (int, float)) for s in spec["shots"] for k in ("t", "end")) and \
        all(s.get("cam") is not None for s in spec["shots"])
    things = all(o.get("name") and previz_place.shape_ok(o) for o in spec["objects"])
    people = all(p.get("name") and isinstance(p.get("at", [0, 0, 0]), (str, list)) for p in spec["people"])
    return isinstance(sec, int) and not isinstance(sec, bool) and bool(shots) and things and people


def physics(spec):
    """The place from its blocks and its physics on every rendered frame (previz_place.py). → [(level, rule, why)]."""
    spec.setdefault("fps", FPS)
    return previz_place.physics(spec)


def warnings(spec):
    """The WARN rows of the physics `check` ran — a raw box of a scene written before the blocks in another solid,
    a raw box as big as architecture."""
    return [row for row in spec.get("_physics", []) if row[0] == "WARN"]


def words_of(spec):
    """words.json of the cut song (cut_song.py writes it beside song-cut.mp3), or None."""
    path = os.path.join(os.path.dirname(os.path.join(spec["_dir"], spec["song"]["file"])), "words.json")
    try:
        return json.load(open(path))
    except (OSError, ValueError):
        return None


def hero_gap(spec):
    """The pause of the cut song (cut_song.py `line_gaps`, + song.at) the hero's line sits in, or None."""
    words, at, ln = words_of(spec), spec["song"].get("at", 0), hero_of(spec)
    if ln is None or not isinstance(words, dict):
        return None
    for a, b in words.get("line_gaps") or []:
        if a + at - 1e-6 <= ln["t"] and ln["end"] <= b + at + 1e-6:
            return [round(a + at, 2), round(b + at, 2)]
    return None


def line_gap_errors(spec):
    ln = hero_of(spec)
    if ln is None:
        return []
    if not isinstance(words_of(spec), dict):
        return ["no words.json beside the song — the hero's line is checked against the song's pauses (cut_song.py)"]
    if hero_gap(spec) is None:
        return [f"the hero's line «{ln['text']}» at {ln['t']}–{ln['end']} s is not inside a pause between the song's lines "
                "(words.json `line_gaps` + song.at) — it would be said over singing (SKILL.md step 5)"]
    return []


def media_seconds(path):
    """Length of an audio file by ffprobe, or None without ffprobe."""
    if not shutil.which("ffprobe"):
        return None
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return None


def song_errors(spec, song_len):
    """The owner's notes on the song and the lines (see the top of the file). → problems."""
    bad, song, sec = [], spec["song"], spec.get("seconds") or 0
    at, cue, first = song.get("at", 0), song.get("cue"), opening_of(spec)
    if cue is not None and (isinstance(cue, bool) or not isinstance(cue, (int, float)) or cue < 0):
        return bad + [f"song.cue {cue!r}: the reel second of the touch that starts the song, a number from 0"]
    if cue is not None and not CUE_DELAY[0] - 1e-6 <= at - cue <= CUE_DELAY[1] + 1e-6:
        bad.append(f"the song enters at {at} s and the action that starts it is at {cue} s — it enters "
                   f"{CUE_DELAY[0]:g}–{CUE_DELAY[1]:g} s after the touch, never before it (in a trial "
                   "reel the song started before the button was pressed)")
    if at > SONG_FIRST and not first:
        bad.append(f"the song enters at {at} s and nobody speaks before it — a reel opens with a spoken line from the "
                   f"first second or with the song by {SONG_FIRST} s (which one — the project's profile)")
    if first and at < first["end"] - 0.05:
        bad.append(f"the song enters at {at} s, over the opening line (it ends at {first['end']} s) — it enters on "
                   "the line's end or after the touch that follows it")
    if at > OPENING_BY + 1e-6:
        bad.append(f"the song enters at {at} s — by {OPENING_BY} s (the hand-off's opening.end is the song's entry, and "
                   "video-edit and the video skills take the opening line to end by then)")
    # after the opening line: at once without a touch; with one the person looks down and presses first (0.65 s in one
    # of our takes), so the song may come SONG_AFTER + the longest delay later — video-edit holds the finished file to the same
    room = SONG_AFTER + (CUE_DELAY[1] if cue is not None else 0)
    if first and at - first["end"] > room + 1e-6:
        bad.append(f"the song enters {at - first['end']:.2f} s after the opening line ends — at most {room:g} s"
                   f"{' with a touch that starts it' if cue is not None else ''}: nothing happens in between")
    if song_len is not None and at + song_len < sec - SONG_SHORT:
        bad.append(f"the song stops at {at + song_len:.2f} s, the take is {sec} s — it plays to the end (a song "
                   "that fades early reads as a cut): cut_song.py with the song's instrumental ending joined "
                   "on a bar, or a shorter take")
    pts = song.get("level") or []
    if not isinstance(pts, list) or any(not (isinstance(p, list) and len(p) == 2 and all(
            isinstance(x, (int, float)) and not isinstance(x, bool) for x in p)) for p in pts):
        return bad + ["song.level: [[reel second, dB], …] of numbers"]
    if any(not (isinstance(p, list) and len(p) == 2) for p in pts) or \
            any(b[0] <= a[0] for a, b in zip(pts, pts[1:])):
        bad.append("song.level: [[reel second, dB], …], the seconds strictly rising (video-edit refuses equal ones)")
    elif any(b[1] < a[1] for a, b in zip(pts, pts[1:])):
        bad.append("song.level only rises — a knob turned up (video-edit refuses a fall: it would dip the music under a "
                   "line past the «no dip» rule)")
    elif any(p[1] > 0 for p in pts):
        bad.append("song.level: dB ≤ 0 — 0 is the song as cut; «louder at the knob» is quieter before it (video-edit "
                   "sets the reel's loudness afterwards)")
    return bad


def level_expr(pts):
    """ffmpeg volume expression for [[t, dB], …], linear in dB between points, held outside them."""
    if not pts:
        return "1"
    expr = f"pow(10,{pts[-1][1]}/20)"
    for (t0, d0), (t1, d1) in reversed(list(zip(pts, pts[1:]))):
        expr = f"if(lt(t,{t1}),pow(10,({d0}+({d1}-({d0}))*(t-{t0})/{max(t1 - t0, 1e-3)})/20),{expr})"
    return f"if(lt(t,{pts[0][0]}),pow(10,{pts[0][1]}/20),{expr})"


def handoff_shots(spec):
    return [{k: s[k] for k in ("t", "end", "size", "angle", "move", "event")} for s in spec["shots"]]


def moving(spec, who, t0, t1):
    """Does the person have a key inside [t0, t1] (or a laugh over it, or move with a moving parent)? A figure that
    stands still in the draft gets its action only from the prompt's text (seen in a trial reel)."""
    for p in spec["people"]:
        if p["name"] != who:
            continue
        keys = sorted(p.get("keys", []), key=lambda k: k["t"])
        for k in keys:
            if "laugh" in k and k["laugh"][0] < t1 and k["laugh"][1] > t0:
                return True
        for prop in ("head", "hand_l", "hand_r", "lean", "at", "turn"):
            pts = [(k["t"], k[prop]) for k in keys if prop in k]
            if any(t0 < t < t1 for t, _ in pts):
                return True
            before = [v for t, v in pts if t <= t0]
            after = [v for t, v in pts if t >= t1]
            if before and after and before[-1] != after[0]:   # a linear move across the whole shot
                return True
    return False


def judge(spec, report):
    """The rendered draft against the scenario's rules, from Blender's measures (report.json). → [(level, name, why)]."""
    rows, shots = [], spec["shots"]
    smps = [(r["shot"], smp) for r in report["shots"] for smp in r["samples"]]

    # 1. In the first 3 seconds the one who speaks is seen: in frame, face to the camera, nothing in between, big
    #    enough. In a trial reel the opening was said off screen over a wide shot outside the car
    ln = opening_of(spec)
    if ln:
        during = [(i, smp["heads"].get(ln["who"]) or {}) for i, smp in smps if ln["t"] <= smp["t"] <= ln["end"]]
        ok = [bool(h.get("centre") and h.get("seen") and h.get("facing") and h.get("height", 0) >= FACE_MIN)
              for _, h in during]
        share = sum(ok) / len(ok) if ok else 0.0
        why = []
        for i, h in during:
            if not h.get("centre"):
                why.append(f"shot {i}: out of frame or at its edge")
            elif not h.get("seen"):
                why.append(f"shot {i}: something stands in front")
            elif not h.get("facing"):
                why.append(f"shot {i}: the back of the head")
            elif h.get("height", 0) < FACE_MIN:
                why.append(f"shot {i}: the face {h['height']:.0%} of the height")
        rows.append(("PASS" if share >= SEEN_SHARE else "FAIL", "the opening speaker in frame",
                     f"{ln['who']}'s face is seen {share:.0%} of the time they say «{ln['text']}» ({ln['t']}–{ln['end']} s)"
                     + ("" if share >= SEEN_SHARE else f", needs {SEEN_SHARE:.0%}: " + "; ".join(sorted(set(why))) +
                        " — the viewer must see who speaks")))
    # 2. Room for a caption above the heads: a head that reaches the top quarter leaves no band over it, and video-edit
    #    lays the top caption under the face in that shot. A face in frame counts, also one behind a hand or a cup
    #    (found in review); the back of a head and a speck far away do not
    tight = {}
    for i, smp in smps:
        for who, h in smp["heads"].items():
            if h["in"] and h.get("facing", True) and h["height"] >= FACE_BAND and h["top"] < CAPTION_TOP:
                tight[(i, who)] = min(h["top"], tight.get((i, who), 1))
    # two captions at once in such a shot: one goes under the face, the other has only the hat left (once the riddle
    # lay over the subtitle on a close-up) — that shot is refused
    caps = spec["captions"]
    both = {i for i, _ in tight if any(a is not b and max(a["t"], b["t"], shots[i - 1]["t"]) + 1e-6 <
                                       min(a["end"], b["end"], shots[i - 1]["end"]) for a in caps for b in caps)}
    rows.append(("FAIL" if both else "WARN" if tight else "PASS", "a band for the caption above the heads",
                 "; ".join(f"shot {i} ({shots[i - 1]['size']}): {who}'s head from {top:.2f} of the height"
                           for (i, who), top in sorted(tight.items())) +
                 f" — no room over the head in the top {CAPTION_TOP:.0%}: the top caption goes under the face there "
                 "(video-edit)" + (f"; shot(s) {', '.join(map(str, sorted(both)))} hold two captions at once and the second "
                                   "has no place off a face or a hat — aim the camera higher, pull back, or one caption "
                                   "there" if both else ", or aim the camera higher")
                 if tight else f"every head starts below {CAPTION_TOP:.0%} of the height"))
    # 3. Every shot shows a person's face: a shot without one is an insert, unless the brief's event is in it (in a
    #    trial the emotions were not seen: the shovel, the phone and the knob were shot from behind)
    blind = [i for i in range(1, len(shots) + 1)
             if not any(j == i and h["in"] and h.get("seen", True) and h.get("facing", True) and h["height"] >= FACE_MIN
                        for j, smp in smps for h in smp["heads"].values())]
    if blind:
        rows.append(("WARN", "every shot shows a face",
                     f"shot(s) {', '.join(map(str, blind))} show no face — an insert is not a shot unless the brief's "
                     "event is in it (a car that overtakes); merge it into a shot with a person or name the event"))
    # 4. A story thing without its own picture changes between shots (in a trial: the overtaking car)
    for o in spec["objects"]:
        if o.get("role") and not o.get("look"):
            seen = sorted({i for i, smp in smps if smp["objects"].get(o["name"])})
            if len(seen) > 1:
                rows.append(("WARN", f"«{o['name']}» has a picture",
                             f"{o['role']} is seen in shots {', '.join(map(str, seen))} and nothing shows the model "
                             "what it looks like — give it a picture (Seedream, `look`: «Image 2») or it changes between "
                             "shots"))
    # 5. A figure still in the draft gets its action only from the text
    still = []
    for i, s in enumerate(shots, 1):
        inframe = {who for j, smp in smps if j == i for who, h in smp["heads"].items() if h["in"]}
        still += [f"{who} in shot {i}" for who in sorted(inframe) if not moving(spec, who, s["t"], s["end"])]
    if still:
        rows.append(("WARN", "every figure in frame moves", "; ".join(still) + " — no key in the shot: the action comes "
                     "only from the prompt's text; give the figure a key (head, hands, lean) or write the action"))
    # 6. Nobody stands on screen in the gap between two people who move toward each other (in one take the
    #    daughter between her parents turned into a translucent ghost in the shot where her mother leans to her father)
    if any(smp.get("bodies") for _, smp in smps):
        found = sorted(set(previz_place.ghosts(report)))
        rows.append(("FAIL" if found else "PASS", "nobody in the gap of two who come together",
                     "; ".join(f"shot {i}: {c} between {a} and {b} at {t:g} s" for i, c, a, b, t in found) +
                     " — the model melts the third body into a ghost: put them beside or behind, out of the gap"
                     if found else "no third person between two who move toward each other"))
    return rows


# ---------------------------------------------------------------- Blender side (runs inside Blender)

def blender_main(scene_path, out):
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Matrix, Vector

    spec = load(scene_path)
    fps, (W, H), sec = spec["fps"], spec["size"], spec["seconds"]
    place = previz_place.expand(spec)               # the one list of primitives check read

    def F(t):                                       # a shot marker and a measure: a whole frame
        return previz_place.marker_frame(t, fps)

    def KF(t):                                      # a key: its exact time, a subframe kept
        return previz_place.key_frame(t, fps)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    prefs = bpy.context.preferences.edit
    prefs.keyframe_new_interpolation_type = 'LINEAR'
    scene = bpy.context.scene
    scene.render.fps = fps
    scene.frame_start, scene.frame_end = 1, F(sec) - 1
    scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = W, H, 100
    scene.render.engine = 'BLENDER_WORKBENCH'
    sh = scene.display.shading
    sh.light, sh.color_type, sh.show_shadows, sh.show_cavity = 'STUDIO', 'OBJECT', False, True
    world = bpy.data.worlds.new("sky")
    world.color = tuple(spec.get("sky", (0.78, 0.82, 0.87)))
    scene.world = world
    objs, roofs = {}, []

    def finish(o, name, col, parent):
        o.name, o.color = name, (*col, 1)
        if parent is not None:
            o.parent = parent
        return o

    def box(name, size, loc, col, parent=None, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
        o = bpy.context.object
        o.scale = size
        return finish(o, name, col, parent)

    def ball(name, r, loc, col, parent=None):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=20, ring_count=12)
        return finish(bpy.context.object, name, col, parent)

    def cyl(name, r, h, loc, col, parent=None, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, rotation=rot, vertices=20)
        return finish(bpy.context.object, name, col, parent)

    def cone(name, r, h, loc, col, parent=None, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_cone_add(radius1=r, depth=h, location=loc, rotation=rot)
        return finish(bpy.context.object, name, col, parent)

    def empty(name, loc=(0, 0, 0), parent=None):
        e = bpy.data.objects.new(name, None)
        e.location = loc
        scene.collection.objects.link(e)
        if parent is not None:
            e.parent = parent
        objs[name] = e
        return e

    def key(o, path, t, value, hold=False, frame=None):
        """A key at second t (or on `frame`); hold — CONSTANT up to the next key: the value jumps there (a cut)."""
        setattr(o, path, value)
        prefs.keyframe_new_interpolation_type = 'CONSTANT' if hold else 'LINEAR'
        o.keyframe_insert(path, frame=KF(t) if frame is None else frame)
        prefs.keyframe_new_interpolation_type = 'LINEAR'

    def keys(o, path, ch, conv):
        """A channel of previz_place.channel — (frame, value, constant) — as Blender keys."""
        for frame, value, const in ch:
            key(o, path, None, conv(value), hold=const, frame=frame)

    rad = math.radians
    AX = {"z": (0, 0, 0), "x": (0, rad(90), 0), "y": (rad(90), 0, 0)}

    def car(name, col, root):
        """A hollow left-hand-drive sedan, 4.6 m, +Y forward, on the ground at root (the trial reel's car)."""
        dark, light = PALETTE["dark"], (0.78, 0.78, 0.8)
        box(name + "_floor", (1.8, 4.6, 0.08), (0, 0, 0.22), dark, root)
        box(name + "_hood", (1.8, 1.35, 0.62), (0, 1.62, 0.55), col, root)
        box(name + "_trunk", (1.8, 0.95, 0.66), (0, -1.82, 0.57), col, root)
        for sx in (-1, 1):
            box(name + "_door", (0.08, 2.3, 0.62), (sx * 0.9, -0.2, 0.57), col, root)
            box(name + "_pillar_a", (0.07, 0.07, 0.5), (sx * 0.86, 0.9, 1.12), col, root, rot=(rad(-28), 0, 0))
            box(name + "_pillar_c", (0.07, 0.07, 0.5), (sx * 0.86, -1.3, 1.12), col, root, rot=(rad(24), 0, 0))
            box(name + "_rail", (0.06, 1.95, 0.06), (sx * 0.86, -0.25, 1.36), col, root)
            for y in (1.45, -1.5):
                cyl(name + "_tyre", 0.33, 0.22, (sx * 0.92, y, 0.33), dark, root, rot=(0, rad(90), 0))
        roofs.append(box(name + "_headliner", (1.7, 1.9, 0.02), (0, -0.25, 1.34), light, root))
        roofs.append(box(name + "_roof", (1.76, 1.95, 0.06), (0, -0.25, 1.38), col, root))
        box(name + "_dash", (1.7, 0.32, 0.36), (0, 0.84, 0.74), dark, root)
        box(name + "_console", (0.22, 0.75, 0.3), (0, 0.15, 0.4), dark, root)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.18, minor_radius=0.017, location=(-0.37, 0.56, 0.9),
                                         rotation=(rad(62), 0, 0))
        finish(bpy.context.object, name + "_steering", dark, root)
        for sx in (-1, 1):
            box(name + "_seat", (0.5, 0.5, 0.14), (sx * 0.37, 0.0, 0.42), PALETTE["grey"], root)
            box(name + "_seat_back", (0.5, 0.12, 0.62), (sx * 0.37, -0.28, 0.8), PALETTE["grey"], root,
                rot=(rad(-12), 0, 0))
        box(name + "_rear_seat", (1.5, 0.5, 0.14), (0, -0.95, 0.42), PALETTE["grey"], root)
        box(name + "_rear_back", (1.5, 0.12, 0.6), (0, -1.22, 0.8), PALETTE["grey"], root, rot=(rad(-14), 0, 0))
        for anchor, loc in (("seat_l", (-0.37, 0.0, 0.49)), ("seat_r", (0.37, 0.0, 0.49)), ("rear_seat", (0, -0.95, 0.49)),
                            ("wheel", (-0.37, 0.56, 0.9)), ("dash", (0, 0.72, 1.0)), ("console", (0, 0.28, 0.56)),
                            ("rear_window", (0, -1.45, 1.15))):
            empty(f"{name}.{anchor}", loc, root)

    def point(v, parent=None):
        """A point: [x, y, z] as given, or the local location of an anchor (same parent)."""
        if isinstance(v, str):
            return tuple(objs[v].location)
        return tuple(v)

    # the place: every primitive of the list check read is one box (a tree's cone), no Booleans; each object's
    # primitive is a root with its shape. A place's objects are tagged to hide on the other places' seconds
    placed = {}
    for p in place.prims:
        if p["obj"] is not None:
            continue
        col = color(p["color"])
        if p["shape"] == "cone":
            ob = cone(p["name"], p["r"], p["h"], tuple(p["at"]), col)
        else:
            ob = box(p["name"], tuple(p["size"]), tuple(p["at"]), col, None, tuple(rad(x) for x in p["rot"]))
        if p["roof"]:
            roofs.append(ob)
        if p["place"]:
            placed.setdefault(p["place"], []).append(ob)
    things = [p for p in place.prims if p["obj"] is not None]
    for p in things:
        o, col = p["obj"], color(p["color"])
        root = empty(p["name"], (0, 0, 0))
        root.rotation_euler = tuple(rad(x) for x in p["rot"])
        shape = p["shape"]
        if shape == "car":
            car(p["name"], col, root)
        elif shape == "box":
            box(p["name"] + "_mesh", p["size"], (0, 0, 0), col, root)
        elif shape == "ball":
            ball(p["name"] + "_mesh", p["r"], (0, 0, 0), col, root)
        elif shape == "cyl":
            cyl(p["name"] + "_mesh", p["r"], p["h"], (0, 0, 0), col, root, AX[p.get("axis", "z")])
        elif shape == "cone":
            cone(p["name"] + "_mesh", p["r"], p["h"], (0, 0, 0), col, root, AX[p.get("axis", "z")])
        if p["roof"]:
            roofs.extend(c for c in root.children)
        if p["place"]:
            placed.setdefault(p["place"], []).append(root)
    for p in things:                    # every root first, then parents and places: an anchor of a later car resolves
        root = objs[p["name"]]
        parent = objs.get(p["parent"])
        if parent is not None:
            root.parent = parent
        root.location = point(p["at"])
        o = p["obj"]
        keys(root, "location", previz_place.channel(o.get("keys", []), "at", fps, p["at"]), point)
        keys(root, "rotation_euler", previz_place.channel(o.get("keys", []), "rot", fps, p["rot"]),
             lambda r: tuple(rad(x) for x in r))
        if o.get("spin"):                   # around the shape's own axis
            key(root, "rotation_euler", 0, tuple(rad(x) for x in p["rot"]))
            r1 = list(p["rot"])
            r1["xyz".index(o.get("axis", "z"))] += o["spin"] * sec
            key(root, "rotation_euler", sec, tuple(rad(x) for x in r1))

    # people: their place from previz_place (z from `on`, a car seat makes the car their parent)
    people = {}
    for p in spec["people"]:
        where = place.people[p["name"]]
        parent = objs.get(where["parent"])
        col = color(p["color"])
        sit = p.get("pose", "stand") == "sit"
        root = empty(p["name"], point(where["at"]), parent)
        root.rotation_euler = (0, 0, rad(p.get("facing", 0)))
        hip = empty(p["name"] + ".hip", (0, 0, 0.05 if sit else 0.85), root)
        tz, hz, shz = (0.3, 0.68, 0.52) if sit else (0.3, 0.75, 0.55)
        parts = [box(p["name"] + "_torso", (0.38, 0.22, 0.55), (0, -0.05 if sit else 0, tz), col, hip)]
        head = ball(p["name"] + "_head", 0.115, (0, 0, hz), col, hip)
        parts.append(head)
        objs[p["name"] + ".head"] = head
        cone(p["name"] + "_nose", 0.03, 0.09, (0, 0.14, -0.01), (1, 1, 1), head, (rad(-90), 0, 0))
        if sit:
            for sx in (-1, 1):
                parts.append(cyl(p["name"] + "_thigh", 0.06, 0.45, (sx * 0.1, 0.22, 0.0), col, root, (rad(90), 0, 0)))
                parts.append(cyl(p["name"] + "_shin", 0.05, 0.45, (sx * 0.1, 0.45, -0.22), col, root))
        else:
            for sx in (-1, 1):
                parts.append(cyl(p["name"] + "_leg", 0.07, 0.85, (sx * 0.1, 0, 0.425), col, root))
        hands = {}
        for sx, side in ((-1, "l"), (1, "r")):
            hand = ball(f"{p['name']}_hand_{side}", 0.045, (sx * 0.2, 0.25, (0.25 if sit else 1.05)), col, root)
            objs[f"{p['name']}.hand_{side}"] = hand
            arm = cyl(f"{p['name']}_arm_{side}", 0.035, 1.0, (sx * 0.21, -0.03, (hz - 0.17) + (0.05 if sit else 0.85)),
                      col, root)
            arm.data.transform(Matrix.Rotation(rad(-90), 4, 'X'))
            arm.data.transform(Matrix.Translation((0, 0.5, 0)))
            c = arm.constraints.new('STRETCH_TO')
            c.target, c.rest_length, c.volume = hand, 1.0, 'NO_VOLUME'
            hands[side] = hand
        people[p["name"]] = (p, root, hip, head, hands, parts)

    # held things follow a hand; a thing parented to a person (a sign at the chest) moves with them
    for o in spec["objects"]:
        owner = o.get("held_by") or (o.get("parent") if o.get("parent") in people else None)
        if owner:
            root = objs[o["name"]]
            root.parent = objs[owner]
            root.location = tuple(o.get("at", (0, 0, 0)))

    # people's keys, each at its exact time, in time order: an anchor is resolved at its own frame; the key before a
    # `cut` holds (CONSTANT) and the cut key sits on its shot's marker
    for name, (p, root, hip, head, hands, _) in people.items():
        ks = p.get("keys", [])
        start = {"at": place.people[name]["at"], "turn": 0}
        conv = {"at": point, "turn": lambda v: (0, 0, rad(p.get("facing", 0) + v)),
                "head": lambda v: (rad(v[1]), 0, rad(v[0])), "lean": lambda v: (rad(-v), 0, 0)}
        target = {"at": (root, "location"), "turn": (root, "rotation_euler"), "head": (head, "rotation_euler"),
                  "lean": (hip, "rotation_euler"), "hand_l": (hands["l"], "location"),
                  "hand_r": (hands["r"], "location")}
        todo = sorted((frame, prop, value, const) for prop in target
                      for frame, value, const in previz_place.channel(ks, prop, fps, start.get(prop)))
        for frame, prop, value, const in todo:
            ob, path = target[prop]
            if prop.startswith("hand") and isinstance(value, str):
                scene.frame_set(int(frame), subframe=frame - int(frame))
                bpy.context.view_layer.update()
                value = tuple(root.matrix_world.inverted() @ objs[value].matrix_world.translation)
            key(ob, path, None, conv.get(prop, tuple)(value), hold=const, frame=frame)
        for k in sorted((k for k in ks if "laugh" in k), key=lambda k: k["t"]):
            t0, t1 = k["laugh"]
            key(hip, "rotation_euler", t0, tuple(hip.rotation_euler))
            n = int((t1 - t0) / 0.2)
            for j in range(1, n):
                key(hip, "rotation_euler", t0 + j * 0.2, (rad(-5 if j % 2 else 2), 0, 0))
            key(hip, "rotation_euler", t1, (0, 0, 0))

    # a place shows on its own shots' seconds: at every cut the other places' objects hide from the render and from
    # the viewport (Scene.ray_cast skips an object hidden by hide_viewport — the report's rays pass them)
    tagged = {name: [x for ob in obs for x in [ob] + list(ob.children_recursive)] for name, obs in placed.items()}
    for frame, name, hidden in previz_place.place_keys(spec, place):
        for ob in tagged.get(name, []):
            for path in ("hide_render", "hide_viewport"):
                key(ob, path, None, hidden, hold=True, frame=frame)

    # cameras, one a shot, switched by timeline markers
    cams = []
    for i, s in enumerate(spec["shots"], 1):
        data = bpy.data.cameras.new(f"shot{i}")
        data.lens, data.clip_start = s.get("lens", 24), 0.05
        cam = bpy.data.objects.new(f"shot{i}", data)
        scene.collection.objects.link(cam)
        parent = objs.get(s.get("parent"))
        if parent is not None:
            cam.parent = parent
        cam.location = point(s["cam"])
        aim = objs[s["aim"]] if isinstance(s["aim"], str) else empty(f"shot{i}_aim", tuple(s["aim"]), parent)
        c = cam.constraints.new('TRACK_TO')
        c.target, c.track_axis, c.up_axis = aim, 'TRACK_NEGATIVE_Z', 'UP_Y'
        if s.get("cam_end"):
            key(cam, "location", s["t"], point(s["cam"]))
            key(cam, "location", s["end"], point(s["cam_end"]))
        m = scene.timeline_markers.new(f"shot{i}", frame=F(s["t"]))
        m.camera = cam
        cams.append(cam)
    scene.camera = cams[0]

    # measures for the report, every STEP seconds of each shot: each head on screen (any part of it in the frame), how
    # high, how big, whether the face turns to the camera (the nose's way, the back of a head is no face) and whether
    # anything stands between the camera and the head; each person's body as a box on screen (the ghost rule of
    # judge); each story thing on screen
    def cast(dg, eye, d, dist):
        """scene.ray_cast that passes an object hidden on this frame (another place's)."""
        origin, left = eye, dist
        while left > 0:
            hit = scene.ray_cast(dg, origin, d, distance=left)
            if not hit[0] or not (hit[4].hide_viewport or hit[4].hide_render):
                return hit
            step = (hit[1] - origin).length + 1e-4
            origin, left = hit[1] + d * 1e-4, left - step
        return (False,)

    def screen_box(cam, parts):
        """[x0, y0, x1, y1] of the parts' corners in the camera's view (0–1, y up), or None behind the camera."""
        pts = [world_to_camera_view(scene, cam, ob.matrix_world @ Vector(corner)) for ob in parts for corner in ob.bound_box]
        pts = [v for v in pts if v.z > 0]
        if not pts:
            return None
        return [round(min(v.x for v in pts), 3), round(min(v.y for v in pts), 3), round(max(v.x for v in pts), 3),
                round(max(v.y for v in pts), 3)]

    report = {"shots": []}
    for i, (s, cam) in enumerate(zip(spec["shots"], cams), 1):
        row = {"shot": i, "samples": []}
        t = s["t"] + STEP / 2
        while t < s["end"]:
            scene.frame_set(F(t))
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            eye = cam.matrix_world.translation
            smp = {"t": round(t, 2), "heads": {}, "objects": {}, "bodies": {}}
            for name, (_, _, _, head, _, parts) in people.items():
                c = head.matrix_world.translation
                axes = cam.matrix_world.to_3x3()          # the head's outline as the camera sees it: along its own up
                up, right = (axes @ Vector((0, 1, 0))).normalized(), (axes @ Vector((1, 0, 0))).normalized()
                top = world_to_camera_view(scene, cam, c + up * 0.13)    # and right axes, not world Z (a tilted camera
                bot = world_to_camera_view(scene, cam, c - up * 0.13)    # shrank a world-Z offset — found in review)
                xs = [world_to_camera_view(scene, cam, c + right * k).x for k in (0.13, -0.13)]
                y0, y1 = min(top.y, bot.y), max(top.y, bot.y)
                inside = top.z > 0 and bot.z > 0 and y1 >= 0 and y0 <= 1 and max(xs) >= 0 and min(xs) <= 1
                mid = world_to_camera_view(scene, cam, c)
                centre = mid.z > 0 and 0.05 <= mid.x <= 0.95 and 0.05 <= mid.y <= 0.95
                to_eye = eye - c
                ahead = (head.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
                facing = to_eye.length > 0 and ahead.dot(to_eye.normalized()) > FACING
                gap = to_eye.length - 0.13
                hit = cast(dg, eye, (c - eye).normalized(), max(gap, 0.0)) if gap > 0 else (False,)
                blocked = bool(hit[0]) and hit[4].name not in (name + "_head", name + "_nose")
                smp["heads"][name] = {"in": bool(inside), "centre": bool(centre), "top": round(1 - y1, 3),
                                      "height": round(y1 - y0, 3),
                                      "facing": bool(facing), "seen": not blocked}
                body = screen_box(cam, parts)
                if body is not None:
                    smp["bodies"][name] = body
            for o in spec["objects"]:
                if o.get("role"):
                    c = objs[o["name"]].matrix_world.translation
                    v = world_to_camera_view(scene, cam, c)
                    shown = not any(x.hide_render for x in [objs[o["name"]]] + list(objs[o["name"]].children))
                    smp["objects"][o["name"]] = bool(v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1 and shown)
            row["samples"].append(smp)
            t += STEP
        report["shots"].append(row)

    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, "previz.blend"))

    # the places from above, roofs hidden
    top_data = bpy.data.cameras.new("top")
    top_data.type, top_data.ortho_scale = 'ORTHO', spec.get("overhead_scale", 8.0)
    top = bpy.data.objects.new("top", top_data)
    scene.collection.objects.link(top)
    anchor = people[next(iter(people))][1] if people else None
    scene.frame_set(F(min(4.0, sec / 2)))
    bpy.context.view_layer.update()
    centre = anchor.matrix_world.translation if anchor else Vector((0, 0, 0))
    top.location = (centre.x, centre.y, centre.z + 8)
    for r in roofs:
        r.hide_render = True
    bound = [(m, m.camera) for m in scene.timeline_markers]
    for m, _ in bound:                      # a marker's camera would win over scene.camera on this frame
        m.camera = None
    scene.camera = top
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(out, "overhead.png")
    bpy.ops.render.render(write_still=True)
    for r in roofs:
        r.hide_render = False
    for m, cam in bound:
        m.camera = cam
    scene.camera = cams[0]
    frames = os.path.join(out, "frames")
    os.makedirs(frames, exist_ok=True)
    scene.render.filepath = os.path.join(frames, "f_")
    bpy.ops.render.render(animation=True)
    print("PREVIZ FRAMES DONE")


# ---------------------------------------------------------------- videos and the report (plain Python)

def font(size):
    from PIL import ImageFont
    for f in ("/System/Library/Fonts/Helvetica.ttc", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def plate(d, text, f, y, W, fill, bg=(0, 0, 0)):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= W - 40:
            cur = t
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    h = f.size + 6
    for i, ln in enumerate(lines):
        w = d.textlength(ln, font=f)
        x = (W - w) / 2
        d.rectangle([x - 8, y + i * h - 3, x + w + 8, y + i * h + h - 3], fill=bg)
        d.text((x, y + i * h), ln, font=f, fill=fill)


def videos(spec, out):
    """frames/ → the clean draft, its record, the owner's draft with marks and the song, a sheet of the shots."""
    from PIL import Image, ImageDraw
    fps, frames = spec["fps"], os.path.join(out, "frames")
    names = sorted(n for n in os.listdir(frames) if n.endswith(".png"))
    if not names:
        die(f"no frames in {frames} — Blender did not render")
    ff = ["ffmpeg", "-v", "error", "-y", "-framerate", str(fps)]
    clean = os.path.join(out, "previz-clean.mp4")
    subprocess.run(ff + ["-i", os.path.join(frames, "f_%04d.png"), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
                         "-movflags", "+faststart", clean], check=True)
    marked = os.path.join(out, "frames_owner")
    os.makedirs(marked, exist_ok=True)
    big, small = font(22), font(15)
    shots, n = spec["shots"], len(spec["shots"])
    mid_at = {int(round((s["t"] + s["end"]) / 2 * fps)): k for k, s in enumerate(shots)}
    mids = {}
    for j, name in enumerate(names):
        t = j / fps
        im = Image.open(os.path.join(frames, name)).convert("RGB")
        d = ImageDraw.Draw(im)
        W, H = im.size
        k = max(i for i, s in enumerate(shots) if s["t"] <= t + 1e-6)
        d.rectangle([0, H - 22, W, H], fill=(0, 0, 0))
        d.text((6, H - 19), f"{k + 1}/{n} {shots[k]['size']}  {t:4.1f}s", font=small, fill=(255, 220, 0))
        for c in spec["captions"]:
            if c["t"] <= t < c["end"]:
                kind = c.get("kind", "plate")
                y = {"karaoke": 0.62, "lyric": 0.62, "line": 0.56, "thought": 0.3}.get(kind, 0.15)
                plate(d, c["text"].replace("|", " "), big if kind in ("hook", "plate", "question") else small,
                      int(y * H), W, (255, 235, 150) if kind in ("karaoke", "lyric") else (255, 255, 255))
        for ln in spec["lines"]:
            if ln["t"] <= t < ln["end"]:
                plate(d, f"{ln['who']}: «{ln['text']}»", small, int(0.5 * H), W, (160, 255, 200))
        im.save(os.path.join(marked, name))
        if j in mid_at:
            mids[mid_at[j]] = im
    owner = os.path.join(out, "previz-owner.mp4")
    cmd = ff + ["-i", os.path.join(marked, "f_%04d.png")]
    song = spec.get("song")
    if song:
        ms = int(round(song.get("at", 0) * 1000))
        vol = f",volume='{level_expr(song.get('level'))}':eval=frame" if song.get("level") else ""
        cmd += ["-i", os.path.join(spec["_dir"], song["file"]), "-filter_complex",
                f"[1:a]adelay={ms}|{ms},apad{vol}[a]",
                "-map", "0:v", "-map", "[a]", "-shortest", "-c:a", "aac"]
    subprocess.run(cmd + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", "-movflags", "+faststart", owner],
                   check=True)
    if mids:
        w0, h0 = mids[min(mids)].size
        cols = min(5, len(mids))
        rows = (len(mids) + cols - 1) // cols
        tw, th = w0 // 2, h0 // 2
        sheet = Image.new("RGB", (cols * tw, rows * th), "black")
        for idx, k in enumerate(sorted(mids)):
            sheet.paste(mids[k].resize((tw, th)), ((idx % cols) * tw, (idx // cols) * th))
        sheet.save(os.path.join(out, "sheet.jpg"), quality=85)
    shutil.rmtree(marked, ignore_errors=True)
    return clean, owner


def cmd_handoff(scene_path):
    """The scene file's shots, captions, lines and song entry into <reel>/handoff-cd.json (the reel = the folder above
    previz/): one owner for the seconds the take is cut by and the edit is laid by (a review found the scenario, the
    scene, the draft's record and the hand-off holding three layouts of one reel)."""
    spec = load(scene_path)
    bad = check(spec)
    rec_path = os.path.join(spec["_dir"], "previz-clean.json")
    rec = json.load(open(rec_path)) if os.path.exists(rec_path) else {}
    clean = os.path.join(spec["_dir"], "previz-clean.mp4")
    if not rec.get("ready"):
        bad.append(f"{rec_path}: no READY build — `previz.py build` first")
    elif not os.path.exists(clean) or sha256(clean) != rec.get("sha256"):
        bad.append(f"{clean} is not the file its record describes — build again")
    elif rec.get("scene_sha256") != sha256(scene_path) or \
            rec.get("song_sha256") != sha256(os.path.join(spec["_dir"], spec["song"]["file"])):
        bad.append("the scene or the song changed since the build — build again, show the owner, then hand off")
    reel = os.path.dirname(spec["_dir"])
    path = os.path.join(reel, "handoff-cd.json")
    if not os.path.exists(path):
        bad.append(f"no {path} — step 8 starts from the hand-off of the scenario (assets/handoff-cd.example.json)")
    named = json.load(open(path, encoding="utf-8")).get("scenario") if os.path.exists(path) else None
    bad += unread_captions(spec, os.path.join(reel, named or "scenario.md"))
    if bad:
        die("not handed off:\n  " + "\n  ".join(bad))
    cd = json.load(open(path, encoding="utf-8"))
    song, first, hero = spec.get("song") or {}, opening_of(spec), hero_of(spec)
    cd["shots"] = handoff_shots(spec)
    cd["captions"] = [{k: c[k] for k in ("text", "kind", "t", "end", "where", "y", "size", "x") if k in c}
                      for c in spec["captions"]]
    cd["take_seconds"] = spec["seconds"]
    # null — the song opens the reel; else its end is the song's entry, one number for both
    cd["opening"] = {"who": first["who"], "text": first["text"], "end": song["at"]} if first else None
    cd.setdefault("song", {})
    cd["song"].update(file=os.path.relpath(os.path.join(spec["_dir"], song["file"]), reel), song_at=0,
                      enters_at=song["at"])
    for k in ("level", "cue"):
        if song.get(k) is not None and song.get(k) != []:
            cd["song"][k] = song[k]
        else:
            cd["song"].pop(k, None)
    # the hero's line and its pause (check made sure it sits in one); no line in the scene — none in the hand-off
    cd["line"] = {"who": hero["who"], "text": hero["text"], "gap": hero_gap(spec)} if hero else None
    cd["song"]["words"] = os.path.relpath(os.path.join(os.path.dirname(os.path.join(spec["_dir"], song["file"])),
                                                       "words.json"), reel)
    json.dump(cd, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{path}: {len(cd['shots'])} shots, {len(cd['captions'])} captions, take {cd['take_seconds']} s, the song from "
          f"{song.get('at')} s — from {scene_path}")


def unread_captions(spec, scenario):
    """Captions of the scene the scenario does not have, word for word: the owner reads the scenario, the screen shows
    the scene, and the two had drifted apart (found by a cold audit). The scenario is the file the hand-off names."""
    if not os.path.exists(scenario):
        return [f"no {scenario} — the hand-off names the scenario the owner reads (video-edit asks for it too)"]
    words = lambda t: re.findall(r"[a-z0-9]+(?:'[a-z0-9]+)*", t.lower().replace("’", "'").replace("‘", "'"))
    have = " " + " ".join(words(io.open(scenario, encoding="utf-8").read())) + " "
    lost = [shown(c.get("text", "")) for c in spec["captions"]
            if words(shown(c.get("text", ""))) and " " + " ".join(words(shown(c.get("text", "")))) + " " not in have]
    return [f"the scenario does not have the caption «{t}» — the owner reads scenario.md and the screen shows the scene: "
            "write the same words in both" for t in lost]


def sha256(path):
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def blender_bin():
    b = os.environ.get("BLENDER") or "/Applications/Blender.app/Contents/MacOS/Blender"
    if not (os.path.exists(b) or shutil.which(b)):
        die(f"no Blender at {b} — install it or set BLENDER")
    return b


def cmd_build(scene_path, out):
    spec = load(scene_path)
    bad = check(spec)
    if bad:
        die("the scene file does not pass check:\n  " + "\n  ".join(bad))
    out = os.path.abspath(out or spec["_dir"])
    os.makedirs(out, exist_ok=True)
    shutil.rmtree(os.path.join(out, "frames"), ignore_errors=True)
    if os.path.exists(os.path.join(out, "previz-clean.json")):   # a failed build leaves no READY record behind
        os.remove(os.path.join(out, "previz-clean.json"))
    r = subprocess.run([blender_bin(), "-b", "-P", os.path.abspath(__file__), "--", "--blender",
                        os.path.abspath(scene_path), out], capture_output=True, text=True)
    open(os.path.join(out, "blender.log"), "w").write(r.stdout + r.stderr)
    if r.returncode or "PREVIZ FRAMES DONE" not in r.stdout:
        tail = "\n".join((r.stdout + r.stderr).strip().splitlines()[-15:])
        die(f"Blender failed (log: {out}/blender.log):\n{tail}")
    clean, owner = videos(spec, out)
    rows = previz_place.physics_rows(spec["_physics"]) + judge(spec, json.load(open(os.path.join(out, "report.json"))))
    lines = [f"{lvl:4}  {name} — {why}" for lvl, name, why in rows]
    fails = sum(lvl == "FAIL" for lvl, _, _ in rows)
    # the record is the draft's identity: its bytes (sha256), its cuts and who each coloured figure is — seedance-video
    # reads the draft only through it (before this record, a stale draft, the owner's version with captions and the
    # song, and people guessed from the prompt's words all reached a paid run)
    json.dump({"seconds": spec["seconds"], "fps": spec["fps"], "cuts": [s["t"] for s in spec["shots"][1:]],
               "shots": handoff_shots(spec), "people": [{"name": p["name"], "color": p["color"]} for p in spec["people"]],
               "sha256": sha256(clean), "scene_sha256": sha256(scene_path),
               "song_sha256": sha256(os.path.join(spec["_dir"], spec["song"]["file"])), "ready": not fails},
              open(os.path.join(out, "previz-clean.json"), "w"), ensure_ascii=False, indent=1)
    for d in ("frames", "frames_owner"):           # 200 MB of PNG a 20-s draft; the videos and the .blend stay
        shutil.rmtree(os.path.join(out, d), ignore_errors=True)
    if os.path.exists(os.path.join(out, "previz.blend1")):   # Blender's backup of the last save
        os.remove(os.path.join(out, "previz.blend1"))
    lines.append("READY to show the owner" if not fails else f"NOT READY — {fails} FAIL: fix the scene file, build again")
    open(os.path.join(out, "report.txt"), "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"for the model: {clean}\nfor the owner: {owner}\nshots: {os.path.join(out, 'sheet.jpg')}, from above: "
          f"{os.path.join(out, 'overhead.png')}")
    sys.exit(1 if fails else 0)


def main(argv):
    if "--blender" in argv:                         # inside Blender: -- --blender <scene> <out>
        i = argv.index("--blender")
        blender_main(argv[i + 1], argv[i + 2])
        return
    if len(argv) < 3 or argv[1] not in ("check", "build", "handoff"):
        die(__doc__.split("\n\n")[1])
    if argv[1] == "check":
        spec = load(argv[2])
        bad = check(spec)
        print("\n".join(bad + [f"WARN {rule}: {why}" for _, rule, why in warnings(spec)]) or "OK")
        sys.exit(1 if bad else 0)
    if argv[1] == "handoff":
        cmd_handoff(argv[2])
        return
    out = argv[argv.index("--out") + 1] if "--out" in argv else None
    cmd_build(argv[2], out)


if __name__ == "__main__":
    main(sys.argv)
