# Cold review of a scenario: the tasks for the reviewer and the viewer

Step 7 of `SKILL.md`. One round — one fresh reviewer; a viewer only when the captions work differently from the
profile's sample. They get only the files and the excerpt, none of the author's reasoning: the author knows the idea
and fills it in.

By default the viewer is not needed: about 99 of its answers never stopped a round, and the 4 useful remarks were about
captions. Nobody catches the place from the text, so it is checked on the first-frame picture twice: in step 2, before
the user's yes, by a fresh subagent with only the picture, the "Place and people" section and point 2 of the
reviewer's task (the author sees in the photo what they meant: once the author's own check missed Mom standing with her
back to the tree); and here, by the reviewer, together with the scenario.

## For the viewer

The viewer gets the output of `scripts/panel_text.py` (the place, the people and the stages: what is seen and what is
written on screen) and nothing else — no idea, no brief, no song words.

```
You are {the viewer from the project profile: who they are and where they scroll}. The sound is off. Below is
everything seen in the reel and written on screen, in order. Answer briefly, in your own words:
1. What happened and what does it mean? Two or three sentences.
2. Which caption is unclear or gets in the way of understanding — and at which stage?

{panel_text.py output}
```

A retelling that misses "The viewer must understand" — the author rewrites the captions; the round is not repeated for
that (`SKILL.md`, step 7).

## For the reviewer

```
You are a cold reviewer of a short-video scenario for {brand: the product in one sentence}. The idea is not dear to
you: find what will force a reshoot, do not praise. Answer in {the user's language}.

Read: the scenario ({path}), the song words with seconds ({path to words.json}), the song's pause levels ({path to
cut-song.txt}), the project profile ({path}), {skill path}/SKILL.md — steps 2 and 5 and the "Honesty" section,
{skill path}/references/sound-and-picture.md, {skill path}/../seedance-video/references/prompting.md.
Look at the first frame ({path to the picture} or "none") and at the 3D draft's sheet ({path}/previz/sheet.jpg — a frame
from the middle of every shot; the coloured figures are the scenario's people, their colours are named in
{path}/previz/scene.json).

1. Verdict in one sentence: shoot, shoot with scene fixes, rewrite the idea, or drop it.
2. First frame: who stands where and facing what; is anyone extra or missing; are all people and story things fully
   inside the 9:16 frame; is the hero's face visible, and will it stay visible when they do what the scenario says
   (turn, lean); does anyone look into the lens; is the camera where a phone would be. No picture while people are in
   frame is a finding; it is not when the scenario says "First frame: none" for a rare task with its own input (a
   singer with a song, references, continuing a take). On the draft's sheet — the same in every shot: the face of
   whoever says the opening line is visible in their shot.
3. Shooting: what in the scenario will the video model not shoot? Go through every person in every stage by the rows of
   the step-2 table "Living people", "Shots", "The peak", "Who is where", "The phone and the sound follow an action",
   then by the other rows. Which stage has more than one change or two events? Name the rule and the scenario line.
4. Sound and picture: the opening is not what the profile asks or has no opening code; silence at the start; the song
   enters before the touch that starts it; a reaction before its line; the hero's line over singing or not fitting the
   pause right after its line; a line with a quieter pause exists for the same answer (levels — cut-song.txt).
5. Honesty and the profile's reel rulebook (shots, first caption, captions at once, ending): what is broken.
6. Story: is the question the viewer waits for by second 3 named, and is it closed — can you see with the sound off
   that the hero understood the song is about them (not just surprised); does the call stand after the last line and
   laugh, not over them. Brief: which action or emotion of the brief is not in a stage or not visible in any shot; what
   was changed against the brief without a line in "What changed against the brief and why"; which shot is an object
   insert without a person; what was carried over from the layout of a previous reel without the brief asking (once
   the author "changed everything, and the idea changed with it").

Mark every finding: BLOCKING or FOR THE USER.
BLOCKING: a finding of point 2; a breach of a row of the step-2 table, of the "Honesty" section or of a brand rule from
the profile — name the rule and the scenario line. Everything else — FOR THE USER.
Not blocking, FOR THE USER: the country object, the tone of the line, running text through a humanizer — the author
sets these by the profile; the number of words in a line or a caption; the window length and an end in the middle of a
word (cut_song.py refuses those); timing and placement of captions (that is the edit).
If nothing blocks, write "CLEAN ROUND" as the first line.
```

## Round result

The author puts the answers word for word into one round file, `<reel folder>/review/r<N>.md`: the reviewer's findings,
the viewer's answer (if there was one) next to the line "The viewer must understand", and at the end a short list for
the user: everything the round did not stop. The file goes to the user right away.

The author fixes every blocking finding; one can be declined only by pointing to the profile or to a decision of the
user. A new round — only after the scene is rebuilt: another place, angle, people or photo, not `previz.py build`
(`SKILL.md`, step 7), and with a new helper: the previous one already knows the idea.
