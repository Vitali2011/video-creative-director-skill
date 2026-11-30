---
name: creative-director
description: >
  Turns a brief into a short vertical video (Reels, TikTok, YouTube Shorts, Meta ads) that an AI video model can
  shoot, and takes it to the shoot: brief → scenario in plain words and by stages → song lyrics → a music cut →
  seconds timed to the sung words → a grey 3D previz draft in Blender → one cold review by a fresh subagent → a
  hand-off file for seedance-video. Brand decisions come from a project profile. On request: idea batches, hooks,
  competitor and trend teardowns, writing in a creator's style, scoring an idea before money is spent, diagnosing a
  published reel, the caption question and first comment. Use when the user says "make a reel", "write a TikTok
  script", "video script for an ad", "storyboard this", "hook ideas", "the creative burned out", "will this idea
  work", "why did my reel flop", "what are competitors running", "write like @creator", "the song and the video don't
  match". Not for: the take and its prompt (seedance-video), editing and the final file (video-edit), publishing.
---

# Creative director — make a short video

The skill turns a brief into a scenario with a song and exact seconds that the user understands on first reading and a
video model can shoot, and hands it to the shoot. A good scenario is one a stranger can retell after watching the reel
with the sound off. "The user" below is the person who approves spending and the result (the scripts call this person
the owner, e.g. `previz-owner.mp4`).

The road uses two sibling skills installed beside this one in `~/.claude/skills/`: `seedance-video` (the take, the
first-frame photo; https://github.com/Vitali2011/seedance-video-skill) and `video-edit` (beat grid, finished-file
rules; https://github.com/Vitali2011/video-edit-skill). If one is missing, say so and link its repo.

**First decide the task.** A whole reel, a scenario, a brief, a reel from a ready idea — follow the road below. Any
other request — open the file in the table and work by it.

| Request | File |
|---|---|
| The edit returned: a spoken line over the singing, or the line is not heard over the song (`ve intake` or `ve check`) | Step 5 below. Models say a line 0.35–1.2 s off its planned second (in both takes of one reel — early), and the FAIL line names the shift of the song window that puts the pause under the voice: run `cut_song.py` (point 2) with every from-to moved by that number and without `--line` — the voice is already measured in the take, the spare is only needed before the shoot — then redo "What is sung", the captions and `line.gap` from the new `words.json`. No shift — a shorter line, another cut of the pause, or a line with a quieter pause. Then a new `handoff-cd.json` (step 8) |
| The edit returned: a gap between the opening line and the song, or the song over the line (`the song comes in on time and on sound`) | The voice in the take ends somewhere else than `opening.end`. The take's seconds are right — step 5, point 2: `cut_song.py` again with `--opening` = the end of the voice from the FAIL line; "What is sung", shots, captions and the line's pause — shifted; then a new `handoff-cd.json` (step 8), `opening.end` = `song.enters_at` = that number. The take's seconds are wrong — that is `seedance-video` |
| A batch of ideas, "creatives", ideas from trend findings, several scenarios to choose from | `references/ideation.md` |
| Hooks: openings for a ready idea, "the creative burned out" | `references/hooks.md` |
| What competitors run, tear down someone else's reel | `references/competitors.md` |
| What is trending now | `references/trends.md` |
| "Write in the style of @creator", learn a creator | `references/author-style.md` |
| Score an idea or someone else's scenario: shoot it or not | `references/shootable.md` |
| Why a published reel did not work | `references/review.md` |
| "The song and the video don't match", "the reel doesn't feel whole" | `references/sound-and-picture.md` |
| A caption question, the first comment | `references/comments.md` |

**Every result goes to the user at once,** with one line on what it is and what is not checked yet: the story as text
in the chat, everything else as a file. When the user saw only finished work, they found the mistake after the paid
take.

## The road

Copy the list into your answer and tick the steps; the next one starts when the previous one's "Done when" holds.

```
- [ ] 1. Brief: top of scenario.md, the line "The viewer must understand"
- [ ] 2. Scenario by the profile's reel rulebook and the rules table; the user's block in the chat; first-frame photo checked and with the user
- [ ] 3. Two lyric variants for $0, one picked
- [ ] 4. A piece of music, the spend logged
- [ ] 5. cut_song.py with no refusal, seconds from words.json shifted by the song's entry
- [ ] 6. 3D draft: previz.py build — READY, the marked draft with the user
- [ ] 7. Cold review — one round, blocking findings fixed, the round file to the user
- [ ] 8. handoff-cd.json; to the user — what is ready and what was spent
```

## 1. Brief

**Input:** the user's request, an item of your publishing plan, or a card from an idea batch; the project profile
`<project>/.claude/creative-director/profile.md` (look upward from the current folder) and whatever it says to read
with it.

Everything about the brand and the reel rulebook — who watches, what is off limits, who films, the country object, how
many shots, how the reel opens, the first caption, how many captions at once, the ending, the song commands, the reel
folder — comes only from the profile: the skill holds the craft (what the model shoots and how sound and picture meet),
and the user's decisions retold inside the skill drifted from the profile (once one rule sat in 4–12 places and the
copies disagreed). If the profile has "What worked for us" and a sample scenario, read them before the first line: a new
reel is built like what already worked for the brand.

**Output:** the "Brief" section of `scenario.md` in the reel folder, by `assets/scenario-template.md` (the occasion and
the details from which step 2 will pick whom the reel asks to send it to), and the line **"The viewer must understand:
…"** — what happened and what it means, in one sentence, as a person with the sound off would see it. Step 2 adds three
template lines beside it: what the viewer waits for by second 3 (curiosity is the known plus the unknown: Loewenstein
1994), how the hero shows they got it, and the last image (a reel is remembered by its peak and its end: Kahneman 1993)
— without them there is a story but no reason to watch it.

**Done when** the fields are filled and the details are concrete ("does the same dance at every wedding", not "loves
his family"). No profile, or a field of its "Reel rulebook" is missing — tell the user which, and offer to build the
profile from the project's documents by `assets/profile.example.md`. A detail is missing — one question to the user.

## 2. Scenario

**Input:** the brief. **Output:** every section of `scenario.md` by the template; the first one, "For the user — in
plain words", goes into the chat as text.

**The brief is the skeleton of the scenario.** The brief's columns (first 2 s, then, last 3 s) or its list of actions
go into the scenario in the same order: every action and every emotion of the brief is written into a stage, and each
has a shot where it shows on a face or in hands. The layout of a previous reel (an outside opening, a side view, object
inserts) is not carried over unless the brief asks for it. Everything changed, added or dropped against the brief goes
into "What changed against the brief and why", with the reason; the user sees that list in the chat before the draft.
In one of our reels the author switched to a third-person angle the brief never asked for: the idea drifted, and the
brief's emotions were nowhere to be seen.

**One main change in a stage and at most two events,** plus what is sung at that time; exact lines and seconds come in
step 5. The video model cuts or loses the rest (vendor: "Assign only one major state change to each stage"; in one take
the model shot three of the six actions the brief put into the last shot). The brief does not fit — the user chooses
what to drop from the list of changes before the draft, not the model on the shoot.

The story rests on what the video model shoots reliably: this table is enough for the scenario; the prompt rules are in
`${CLAUDE_SKILL_DIR}/../seedance-video/references/prompting.md`.

| Rule | Why |
|---|---|
| The meaning does not rest on many similar small things, on order and counting, or on "before and after" in one frame | The model does not hold it: a dozen jars merged, and the user did not understand the reel |
| **Living people.** Everyone in frame is busy for the whole take with a thing, using the whole hand, not the fingers: stirs coffee, strokes the dog, turns the wheel, holds a mug and drinks tea. Nodding or swaying to the beat, a bitten lip, "sits and listens", "hides a laugh" are not an occupation and not a shot's event: `previz.py check` refuses them (step 6). A laugh or a reaction after a line is fine: that is a change | The model does not perform these or small finger moves, and the person stands like a picture (six paid takes; the list and the takes are in `seedance-video`, "living people"); a whole-hand job with a thing holds |
| **Shots.** The "Shots" section runs from 0 to the end with no gaps; how many — the profile (`previz.py check` allows 4–6). A shot exists only if it has its own emotion of a person or an event of the brief: an object insert without a person (a shovel, a phone on the console) is not a shot. Each has seconds, size, angle, camera move — in the Seedance guide's words (size: wide shot, medium shot, medium close-up, close-up; angle: low angle, overhead shot, and from the vendor's examples eye level; move: push in, pull out, pan, track, follow, tilt up, and from the vendor's examples locked-off camera) — and the event that changes the shot; the change falls at the end of a phrase. Place and people are the same in all shots. The peak and spoken lines are a medium shot or closer; a shot that holds two captions at once is not a close-up | The vendor names these camera words in the Camera language section and writes eye level and locked-off camera in its examples ("Shot 1: [Wide shot, locked-off camera, eye-level…]"); for a shot change it says "clearly specify both the trigger point and the transition method" (Seedance guide, Camera language). In a wide shot the face is small and the realisation is not seen |
| **The peak** — the moment the hero gets it — is an action of the hands with a thing or of the whole body: puts the mug down, stops the hairbrush, turns to her. Not a gesture of empty hands | The model confuses empty-hand gestures: "palms toward each other" came out "palms to the camera" both times |
| **Who is where.** In "Place and people" each person is placed against a thing that does not move: inside or outside, in front or behind, facing what, how far ("stands outside by the open trunk, a step from the bumper, facing the trunk"). Not "behind his shoulder", "next to him", "on the left" | The vendor's template: "Describe inside/outside, front/back, orientation, distance, and separation relative to stable objects… Do not rely only on screen-left or screen-right" (Seedance 2.5 prompt guide). "One step behind his left shoulder" twice put the wife inside the car |
| A mouth does not form words without its own voice: nobody sings aloud or belts along with the song; humming under one's breath is fine | A silent person "singing" to someone else's voice looks like a glitch |
| A thing does not change owner, place or state: it is not handed over, carried away, opened or closed. One's own thing — a mug, a spoon, a cap — may be held, raised to the mouth and put down, taken off and put on | A handed-over or moved thing vanishes or doubles |
| Nobody looks into the lens; the hero's face is seen in every shot | A look into the lens breaks the "shot on a phone" feel; without the face the viewer does not see the hero working it out |
| Every shot is filmed from where a phone could be in that place: at eye level by the table, from the car's dashboard | Otherwise the viewer's first question is "who is filming this?" |
| **The phone and the sound follow an action.** Touching a phone or a radio knob is fine; a phone screen and letters in frame are not story and not prompt words: the phone shows its back or its side. A touch starts the song (`song.cue`) — it enters 0.5–1 s after it, never earlier, and no later than 1.5 s after the opening line (without a touch — 0.5 s). An action that makes the sound louder makes the song louder on the same second: `song.level`, the level only rises; turning the song down mid-story is a different cut | The model draws letters and screens its own way: "the screen glows under her finger" gave a light on the phone's back. In our tests the song started before the tap more than once, and a hand turned the volume up while nothing changed; the delay also absorbs the model pressing late (up to 0.65 s) |

**Captions** — the text and the song line or moment each belongs to; a caption is on screen all the time, so the
meaning does not break with the sound off; what comes first, how many at once and how the reel ends — the profile's
rulebook. Every spoken line has its subtitle (`kind: line`), the opening one too: an opening line without a subtitle was
one of the user's notes on a trial reel. Readability and the number of captions at once are measured by `video-edit`.

**The opening** is one of two, the profile says which. *Line first:* in the first 3 seconds a person in frame — the
giver or the hero — says one sentence and is busy with a thing in hand; the line ends by 3.5 s at the latest, the song
enters at its end or after a touch, with no silence. *Song first:* the song and a riddle caption from the first frame,
nobody speaks (`song.enters_at` ≤ 0.5, `opening: null`). **The opening code** from `references/hooks.md`, section 2, goes
into every scenario: openings are compared by it. **The ending** — by the profile (calls to action:
`references/comments.md`). **The hero's line in a pause of the song** — optional or by the profile: an answer to the
sung line, in the pause right after it; seconds come in step 5.

**First frame.** Any take with people, or with a detail of the place the story needs (stripes on a lawn, a shop sign),
is shot from a photo: right after the scenario — a Seedream 5.0 Pro photo of the whole scene with people in their
places, 9:16, by `${CLAUDE_SKILL_DIR}/../seedance-video/references/seedream-photos.md`, "Order of work"; it shows the
faces, the clothes and the whole place (with a draft the photo is a look reference, not frame 0, so it need not match
shot 1's size; it is the first frame only on the fallback road without a draft — then with the same size and angle as
shot 1). How people and the place look, the video model takes from the picture, and from the text only the motion
(BytePlus, Seedance guide: "It is recommended to express spatial relationships through reference images first, reducing
complex text descriptions"): with the photo the first take was accepted without a reshoot; without it every second take
was reshot. The spend follows the profile's photo rule. The exception is a rare task with its own input (a singer with a
song, face and place references, continuing a take): its file in `seedance-video` holds its frame, and the scenario's
"First frame" line says "none".

Before you ask for a yes, the photo is checked not by the author but by a fresh subagent: only the picture, the "Place
and people" section and point 2 of the reviewer's task (`references/cold-review.md`) — everyone in their place and
facing the right way; no extra or missing people; all people and story things fully inside the 9:16 frame; the hero's
face visible; nobody looks into the lens; the camera where a phone would be; skin not glossy or porcelain. The author
sees in the photo what they meant (the author's own check once let Mom stand with her back to the tree). Failed — a new
photo, not a new sentence in the scenario and not a question to the user. Passed — the photo to the user with the
question "yes?"; it goes into the take only after a yes to this picture — as the look reference of the people and the
place (Image 1), while the 3D draft holds the blocking and the camera (step 6). As the first frame (`--first-frame`) the
photo goes only on the fallback road — a reel without a draft.

**Done when** the block for the user is in the chat, every action and emotion of the brief stands in a stage and in a
shot where it shows, the changes against the brief are listed with reasons; every stage names what is seen, what is
sung and which caption; "Shots" has all columns; "Shooting and sound" has the lines "Opening" with its code and "First
frame" ("none" only for a take with no people and no place detail, and for a rare task with its own input); the
first-frame photo passed the check and got the user's yes; and no line of the scenario breaks the table.

**By the profile, without rounds:** the author sets the country object, the tone of the line and the public English
texts by the profile; a remark about them goes to the user and opens no new round (9 of 26 stops in one batch of
reviews were about these, not about the scene).

## 3. Lyrics — $0

From one song brief the session itself writes two lyric variants by the lyric prompt the profile names (commands — the
profile) and picks one: a paid call adds nothing. Put the lines the story needs into the song brief — the name and the
detail for the peak — marked to be sung in the first verse or the first chorus: only that piece goes into the reel. The
name of the person the song is about goes in the first line, not only "Mom" or "Grandpa": the viewer hears that the song
is about this person.

**Done when** the first verse and chorus of the chosen text sing everything the story needs, the peak lands on the most
concrete line, and the scenario's "Song" section records which variant was taken and why. Neither sings what is needed
— fix the song brief and write two more; the second brief fails too — stop and ask the user: maybe the generator does
not sing it that way.

## 4. A piece of music

The only paid step of the road: a piece (the first verse and chorus) only for the chosen text — a long song costs more,
and less than a minute goes into the reel. The command and the price — the profile; any AI music generator works if it
gives an mp3 and the sung words with seconds (ElevenLabs Music word timestamps, or a plain `[[start, end, word], …]`
file, e.g. from Whisper word timestamps — step 5 says what each gives). The request forbids paid calls — write the
command and the price instead of the call, and stop.

**Permission.** Show the user the chosen text and in the same message ask for a yes with the amount. Without asking —
only if the profile names a standing budget written in the user's own words: then order under that budget's name and do
not record your own approval. The session never issues or records approvals on the user's behalf: only the user's own
words from the chat go into the spend log, verbatim.

**Done when** there is an mp3 of the piece and a words file with seconds, and the spend is logged in the project's
spend log by the profile's command.

## 5. Seconds by the sung words

The scenario adapts to the song: the viewer believes a person who answers what is heard in that second. Rules —
`references/sound-and-picture.md`.

1. Choose a window for the reel's length so that the name is sung in the first seconds of the song, preferably in one
   part of the piece: it may start and end in any pause between words. The song plays to the end of the reel: if the
   verse is short, the second part is the same song's instrumental ending, joined on a beat, not silence after the last
   line (a reel whose music faded before the end got the note "it could have kept playing"). Parts are joined only on
   whole bars and without a change of speed: a seam off the bar is heard, slowed-down people look fake. For the join,
   save the beat grid with the `video-edit` script:
   `uv run --no-project --python 3.12 --with numpy --with scipy --with pillow --with librosa python ${CLAUDE_SKILL_DIR}/../video-edit/scripts/ve.py beats <piece.mp3> > beats.txt`
2. Cut it with the script; seconds are never written by hand:
   `python3 ${CLAUDE_SKILL_DIR}/scripts/cut_song.py <piece.mp3> <words file> <from-to>[,<from-to>…] --opening <second the song enters> --out <reel folder> [--beats beats.txt] [--line <how long the hero's line sounds, s>] | tee <reel folder>/cut-song.txt`
   It puts `song-cut.mp3` and `words.json` into the folder — the words in seconds of the cut, the pauses in singing
   (`gaps`) and between lines (`line_gaps`) — and prints how loud the music is in the voice band in each pause between
   lines (second by second in a long one) against the piece's median, marking the quietest; `cut-song.txt` keeps this
   output for step 7. It refuses, with the reason, a seam not on whole bars and an opening line with a window longer
   than 30 seconds (one take of the video model).
   The words file: ElevenLabs Music `words_timestamps` with the song's composition plan gives `line_gaps`; a plain
   `[[start, end, word], …]` list (e.g. Whisper) has no lines, so `line_gaps` is null — fine for a reel with no hero
   line; for one, wrap the words with the lyrics as the plan (format in the docstring of `cut_song.py`).
   With a hero line — `--line` (about 0.3 s a word): `line_gaps` then keeps only the pauses between lines that are at
   least a second longer than the line, and if there are none it refuses. Models say a line up to 1.2 s off its
   planned second: a 1.0-s line planned in a 1.04-s pause landed on a sung word, and the song had to be re-cut.
   `--opening` is the reel second the song enters: the end of the opening line, 0.5–1 s after the touch, or 0 if the
   song opens the reel. A reel second = a `words.json` second + `--opening`; "What is sung", the shots, the captions and
   the line's pause in `handoff-cd.json` are written that way.
3. Rewrite the stages: boundaries by the lines in `words.json`, actions by the table of step 2. The hero's line, if
   there is one, sits in the pause right after the sung line it answers; it does not fit — a shorter line, not another
   pause. The levels help choose **which line the hero answers** — better the one followed by a quieter pause — and, in
   a long pause, the quietest seconds: the song does not dip under the line, the subtitle carries the words, and the
   quieter the music, the clearer the voice. Write the music level under it into the scenario's line (for a long pause
   — of its seconds).

**Done when** the script ran with no refusal and no warning about a split word; the name is sung in the first seconds
of the cut; the lines and seconds of "What is sung" come from `words.json` shifted by the song's entry; the hero's line,
if any, sits wholly in a pause from `line_gaps` after the line it answers, and that pause is at least a second longer
than the line: before the shoot the cut is made with `--line`, and `line_gaps` keeps only such pauses (on a return from
the edit `--line` is not passed — the voice is already measured in the take); the reel ends in the pause after a line.
A hero line needs `line_gaps`: if it is empty or null — stop and ask the user: you need a words file where the song is
split into lines.

## 6. 3D draft

Reels are shot from a grey 3D draft made in Blender: in our trial two video models repeated a 10-shot draft within
0.08 s, and a blind judge ranked both takes above takes shot without a draft. The vendor recommends such a reference
built from simple shapes (Seedance 2.5 guide, "3D clay-model reference/rendering").

**The storyboard** is the scene file `<reel folder>/previz/scene.json`, by the format at the top of
`${CLAUDE_SKILL_DIR}/scripts/previz.py`: the place from simple shapes, people as figures of different colours in their
places, the story things, and for every shot of "Shots" — seconds, size, angle, move, event and the camera (where it
stands, where it looks, the lens), the lines, the captions and the song with `song.enters_at`.

**Build the place, and build it from the look photo: ceiling, openings, doors, windows, and every staircase leads
somewhere** — to a landing or an open stairwell, not into the ceiling. The model takes the layout of the place from the
draft, not from the photo: a flat draft ceiling over the stairs became "stairs into the ceiling" in the take, and the
room no longer matched. So the place is made of blocks, not bare boxes: rooms `rooms` (outline, floor level, height,
wall thickness, each side solid, open or with openings — door, window, arch; ceiling or not; a room above a room stands
on its ceiling), stairs `stairs` (from which room, from where, which way, width and where to — a room above or a landing
`landings`; the script builds the steps, the stairwell in the slab and the banisters itself, and refuses if the stairs
do not fit or do not reach), a street `street` (a road along an axis, sidewalks, rows of houses, shops and trees with a
setback and spacing). Put a thing or a person `on` a support — a room's floor, a step `stairs:<n>`, a landing, another
thing, a car seat: the height comes from the support; a photo, a wreath, a sign — `hang` on a wall. Several places in one
reel — `places`: each shot has its own, other places are hidden on its seconds. A thing jumps only on a cut: a key with
`cut: true` on the shot's first second. From the look photo first write down what it shows — where the ceiling is, where
a stairwell is open and to what, where the doors and windows are, where the stairs lead — and build it the same way.
Then:
```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/previz.py check <reel folder>/previz/scene.json
uv run --no-project --python 3.12 --with pillow python ${CLAUDE_SKILL_DIR}/scripts/previz.py build <reel folder>/previz/scene.json
```
`build` (Blender, free, about a minute) puts beside the scene `previz-clean.mp4` — the one the video model gets,
`previz-clean.json` — the shots and cuts, `previz-owner.mp4` — the same with shots, captions, lines and the song, for the
user, `sheet.jpg` and `overhead.png` — the shots and the blocking from above, and prints a report. It checks the lessons
of our trials itself:

| Report line | Why |
|---|---|
| FAIL `the opening speaker in frame` — the speaker's face is not in the shots of their opening line | Whoever speaks in the first 3 seconds is seen; in a trial the line was said off screen over a wide shot of the car |
| WARN `a band for the caption above the heads` — a face (also behind a hand or a cup; not the back of a head or a speck far away) reaches the top quarter of the frame | There is no band above the head, and `video-edit` will put the top caption under the face; FAIL when such a shot holds two captions at once: there is one place under a face, the second lands on a hat (once three captions lay on hats) — camera higher, a wider shot, or one caption |
| WARN `«…» has a picture` — a story thing (`role`) is seen in two shots and has no picture (`look`) | An overtaking car without its own photo changed from shot to shot: it needs its own Seedream photo (Image 2), or it stays in one shot |
| `check` refuses: fewer than 4 or more than 6 shots; a shot's event asks for what the model does not perform (nodding to the beat, a bitten lip, a phone screen); WARN `every shot shows a face` — a shot without a person's face | 10 shots were too many for the viewer; 5 read well. A shot without a face is an insert unless the brief's event is in it — in a trial the brief's emotions were not seen. The unperformable was asked in a brief and in both prompts of one reel — none of it was shot |
| WARN `every figure in frame moves` — a figure without a key in the shot | A figure that stands still in the draft gets its action only from the prompt's text: give it a key (head, hands, lean) or write the action into the prompt |
| `check` refuses: captions break the finished-file rules — a hole with no caption, more than two at once, faster than 20 characters a second, a plate or a thought held shorter than reading it aloud plus 1 s, two captions on a close-up | The numbers are `video-edit`'s (`${CLAUDE_SKILL_DIR}/../video-edit/references/final-check.md`): such captions once passed the draft and the intake and failed on the finished file, after a paid take |
| `check` refuses: `keys a frame apart, jumps on cuts` — two keys of one property closer than a frame without `cut`, a `cut` not on the shot's first second | Keys at 16.58 and 16.6 s fell on one frame, and a car drove 5.6 s through a shopping mall; a jump happens only on a cut |
| `check` refuses: `the place is built from blocks` — a block that cannot stand: stairs that do not fit or do not reach the floor above, an opening wider than the wall, rooms inside each other | The script does not repair the place, it refuses: fix the block |
| `check` refuses: `every shot in its place` — the scene has places and a shot names none | A mall the last shot needed stood in the traffic-light shot, and the street turned into it in the take |
| `check` refuses: `solids do not interpenetrate` — bodies go more than 2 cm into each other; WARN if one of them is a bare box of an old scene | The model draws what the draft shows: a thing through a thing in the draft is through it in the take too |
| `check` refuses: `every thing rests on a support` — a thing that is not on a support (±2 cm), not hung and not held; a raw box of an old scene too | A thing hanging in the air falls or vanishes in the take |
| `check` refuses: `headroom over steps, landings and people` — less than 2.03 m over a step, a landing or a person | Stairs ran into the ceiling; 2.03 m is the minimum over a step by the IRC (6 ft 8 in) |
| `check` refuses: `a moving thing enters no solid` — a moving thing inside a wall or a house on any frame | A car drove through a building |
| `check` refuses: `nothing stands on the road` — a static thing on the roadway | A car has nowhere to go; a parked car has keys or stands in a lot |
| `check` refuses: `vehicles drive along their axis, under the limit` — a car moves sideways or faster than 25 mph (or its own `limit_mph`) | A car does not slide sideways: turn it with `rot` keys |
| `check` refuses: `people stand apart, on a support, in no solid` — people closer than 0.1 m, a person in a wall or a thing, feet not on a support | The model melts bodies inside bodies into one |
| `check` refuses: `the camera in its place, in no solid` — the camera in a wall, under the floor or outside its shot's place | From inside a wall or under the floor the model shoots the wrong place |
| WARN `architecture is built as a room / street` — a bare box longer than 5 m or taller than 2.4 m | That is a wall, a floor or a house: build it as a room or a street, then the script knows what it is |
| FAIL `nobody in the gap of two who come together` — a third person on screen between two who reach toward each other | The daughter between her parents became a translucent ghost — put the third person to the side or behind them |
| `check` refuses: the song not 0.5–1 s after the touch (`song.cue`); later than 0.5 s after the opening line (with a touch — 1.5 s); nobody speaks before the song and it does not start from the first frame; it ends more than a second before the draft; a line without a subtitle | The user's notes from trial reels (step 2, "The phone and the sound follow an action", and step 5): small things nobody wants to see again |

Size, angle and where the phone is — the same rules as "Shots" in step 2. From this step on, the seconds of shots,
captions and lines live in one place — `scene.json`: the scenario's "Shots" table is rewritten from it, and
`handoff-cd.json` gets them through `previz.py handoff` (step 8); it refuses if a caption of the scene is not in
`scenario.md` word for word: the user reads the scenario, and the screen shows the scene.

**Done when** `build` ended with the line `READY to show the owner`, `sheet.jpg` was looked at (people in their places,
faces visible, story things where the scenario puts them), and `previz-owner.mp4` went to the user with one line: what
it is and what to check — the order of shots, where the camera looks from, who is where. "Shooting and sound" has the
lines "3D draft: previz/previz-clean.mp4 — the user watched it <date>" and "Look: <photo from step 2>". The user
corrected it — edit `scene.json` and build again: a rebuild is free, a take is not. The cold review (step 7) changed
`scene.json` — build again and send the new draft: "the user watched it" is about the latest build.

## 7. Cold review — one round

A fresh subagent checked the first-frame photo in step 2; here — the scenario and the draft (`sheet.jpg`). The author
fills in from their head what is not in the text, so the scenario is read once by a fresh **reviewer** (task —
`references/cold-review.md`): it looks at the first frame and names what in the scenario the video model will not
shoot.

**Blocking** is a breach of a row of the step-2 table, of the "Honesty" section or of a brand rule from the profile, a
change against the brief without a reason in the scenario, and a first frame that does not hold the place. Fix the
blocking findings and go to step 8: a fixed sentence is not checked twice — what comes out in frame is decided by the
first frame and the take, not by another round over the text. Everything else goes to the user as a short list: taste
is the user's call.

**A second round — only after the scene is rebuilt:** another place, angle, number of people or a new photo — not after
a free rebuild of the draft with `previz.py build`. That is how you fix what a sentence cannot (vendor: "Break the
complex task into several simpler tasks"). The second round blocks again — stop and ask the user one question with
options.

**A viewer** — a second fresh helper in the same message — is needed only when the captions work differently from the
profile's sample scenario (a new device, the meaning rests on a caption). It gets what is seen and written on screen
(`python3 ${CLAUDE_SKILL_DIR}/scripts/panel_text.py scenario.md`) and retells it; a retelling that misses "The viewer
must understand" — rewrite the captions; the round is not repeated for that.

**Output:** the round file `<reel folder>/review/r<N>.md` with the list of remarks for the user at the end, and a summary
line in the scenario's "Check" section. **Done when** the blocking findings are fixed and the scenario has not changed
since.

## 8. Hand-off to seedance-video

**Output:** `handoff-cd.json` in the reel folder by `assets/handoff-cd.example.json` (the fields are explained in its
`_comment`); `seedance-video` and `video-edit` read it. First fill the other fields by the example (`scenario`,
`hook_code`, `post`, `spend_usd`, `song.words`); then shots, captions, lines, the song's entry and level and the take's
length are written by `python3 ${CLAUDE_SKILL_DIR}/scripts/previz.py handoff <reel folder>/previz/scene.json` — it
refuses without a READY build or if the scene changed since; these fields are never edited by hand.

**After the hand-off only this skill changes the story:** a take does not work and needs another scene — the work comes
back here, to step 2 or to the draft (step 6). A fallback shot without coming back once produced a reel the user did not
understand.

**The user's verdict** on the scenario or the finished reel goes word for word into the "Check" section. A reel the user
called "I don't get it" or "reshoot" is not ready and is not offered for publishing until the scenario is rewritten from
step 2.

**Done when** every field of the example is filled, the paths open, `song.song_at` is 0, `song.enters_at` equals
`opening.end` (or `opening` is null: the song opens the reel), `take_seconds` is the draft's length (the scene's
`seconds`), and the song ends no earlier than a second before it; `spend_usd` holds every spend of the scenario under its
own key: `lyrics`, `music` and `first_frame` (the first-frame photo; `video-edit` names each to the user in its reel
notes); and the user gets one line: what is ready to shoot, the paths, how much was spent.

## Honesty

Holds even if the profile says nothing; a profile may be stricter, never softer.

- No invented reviews, quotes or "real customer": a generated person is not a customer (FTC, 16 CFR 465).
- No invented old prices or false "limited" offers (FTC, 16 CFR 233).
- No claims about the viewer's personal attributes from Meta's list (religion, age, health, finances…).
- The call at the end is only the one the profile names (the phrase is `post.send_call`); a reel about a loss has none.
  A code word in the comments, a giveaway, tag a friend, vote with a reaction — we do not ask: Meta demotes such posts
  as engagement bait; what is allowed and what asking to send it risks — `references/comments.md`.
- Real people, faces and voices — only with written consent; AI-made video carries the platform's label.
- Other people's footage, music and lyrics do not go into our reels.
