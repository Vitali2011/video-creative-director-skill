# Reel "<title>" — scenario v<N>

<!-- Template for steps 1–6 of SKILL.md. Do not rename sections, lines or columns: scripts/panel_text.py cuts the
     viewer's excerpt by them, and seedance-video checks the take against "The viewer must understand" and takes
     "Shots", "Opening" and "First frame". Write in plain words, only what is seen and heard, in the present tense.
     Captions, lines and song lines are in the reel's language, word for word. -->

## For the user — in plain words

<!-- This whole section goes into the chat as text as soon as it is written. -->

**The viewer must understand:** <what happened and what it means, in one sentence, as a person with the sound off sees it>

**By second 3 the viewer waits for:** <one question, the same for everyone: "will he hear his name">. **The hero shows
they got it:** <by an action, and by what — a word, a thought caption>. **The last image:** <what stays in frame after
the last line>

What is seen from the first frame to the last: <3–6 sentences in a row, as told by someone who watched the reel>

What the song sings: <genre and voice; what the lines that go into the reel are about>

Captions on screen: <each one word for word, and its translation if the user reads another language>

What changed against the brief and why: <every departure from the brief's actions, emotions and order — with the reason:
names, first caption, lines, scene, shots — or "nothing">

## Brief

- Occasion, who the song is about and from whom: …
- Details about the person for the song (2–3, concrete, as the family would say them): …
- Platform and length: …
- Brief from: the user / the publishing plan (item, date) / an idea card (path)
- Call at the end: <phrase by the profile's rule> — why this addressee, in one line / none (a reel about a loss)

## Place and people

<Where and when, the light; what stands in frame from the first second, including the profile's country object — in the
background. People: NAME, age as a number, 2–3 features, clothes; where at the start — against a thing that does not
move: inside or outside, in front or behind, facing what, how far; what the hands are busy with the whole take — the
thing and what they do with it.>

## Shooting and sound

<!-- Step 2 of SKILL.md: the opening — by the profile, with a code from references/hooks.md; any take with people or
     with a place detail the story needs — with a look photo. -->

- Opening, code <code from the references/hooks.md catalogue>: «…» — <NAME>, 0–<end of the line, by 3.5 at the latest> s;
  <what the hands are busy with>; the song enters at the end of the line | the song from the first frame, no opening line
- Sound by action: <the touch that starts the song — its second; the song 0.5–1 s after it> | none
- First frame: <path to the photo> — the user's "yes" <date, verbatim> | none (no people and no place detail in frame;
  a singer with a song as input)
- 3D draft: previz/previz-clean.mp4 — the user watched it <date> (step 6)
- Look: <path to the photo above> — goes into the take as the look reference (Image 1), not as the first frame
- Song source: <a thing in frame — a speaker, a radio — or "off screen">
- Hero line in a pause of the song: «…» — <NAME>, in the pause right after the line «…» it answers (after step 5: the
  pause's seconds in reel seconds and the music level under the line from cut_song.py, "−N dB from the median") | none

## Shots

<!-- Step 2 of SKILL.md, the "Shots" row: the number of shots — the profile; reel seconds from 0 to the end with no
     gaps; size, angle and move in the Seedance guide's words, with the angle saying where the phone films from. The
     change falls at the end of a phrase; the last shot's last column says "end". -->

| Shot, s | Size | Angle | Camera move | Change — event |
|---|---|---|---|---|
| 0–… | <medium shot — who is seen down to where> | <eye level, from the car's dashboard> | <locked-off camera> | <what happened that brings the next shot> |
| …–… | … | … | … | end |

## Song

Song brief: genre, voice, details. Lyrics A and B — took <A/B>, because <which lines of the story it sings and where the
peak is>. Piece: <file>, <price>, permission: <the user's words>. Window and seams: <cut_song.py output in one line>.

## Stages

<!-- Stages follow the song's lines, each with one main change and at most two events. Before step 5 the seconds are
     approximate, after it — from words.json shifted by the song's entry. Write the second of a reaction in "What is
     seen" as a number ("≈12.5 s"), and the word it follows only in "What is sung": viewers do not get that column. -->

| Stage, s | What is seen | What is sung | Captions on screen |
|---|---|---|---|
| 0–… | <who says the opening line, if there is one; everyone has a thing in hand and does something with it> | — (line «…») | <the first caption — by the profile> |
| …–… | <what changes by the end of the stage> | «…» | <caption text; the song line if it stands on screen> |

## Check

- Round 1: `<reel folder>/review/r1.md` — blocking …, fixed: …
- Blocking fixed: `<reel folder>/review/r<N>.md`
- The user's verdict: <date, verbatim>
