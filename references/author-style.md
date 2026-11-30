# Writing from one creator's examples

This file takes **principles** from a strong creator — why their reels hook and hold — and writes your own scenarios
about your own product by them. Not templates and not their words. The principles profile is saved and reused.

## Contents
- When
- Step 0. Is there a creator profile already?
- Step 1. Examples: one creator, hits and flops
- Step 2. Teardown of each reel
- Step 3. Principles, not templates
- Step 4. Your own scenarios by the principles
- Step 5. Save the creator profile

## When

The user asks "write like @X", "learn this creator"; or a trends search found a creator with several hits, and you want
to carry the format over. One reel of someone else's or a market map across many creators is another task (the table in
`SKILL.md`).

## Step 0. Is there a creator profile already?

Look for `<project>/.claude/creative-director/authors/<platform>-<handle>.md`. It exists, its status is "full", and the
creator has no new hits after the profile's date — take it and go straight to step 4: tearing down the same reels again
gives the same principles. There are new hits — add only them to the profile. Status "no contrast" or "preliminary" —
first collect the missing flops or hits.

## Step 1. Examples: one creator, hits and flops

- **One creator.** On a mix of creators the model finds the most common and banal; with one, their words and pace show.
- **Hits — 10–20 reels clearly above the creator's usual level** (3× the account's median or more, as in
  `references/trends.md`, section 4). Fewer than ten — top up with the strongest and mark the profile "preliminary".
- **Contrast — 3–5 of their reels below the usual level.** What is in the hits and not in the flops is a candidate
  principle; what is in both is the creator's habit and does not explain the success. Without contrast the profile is
  marked "no contrast".
- **Free first.** The list of posts with views: TikTok and YouTube — `yt-dlp --flat-playlist --print
  "%(id)s\t%(view_count)s\t%(duration)s\t%(title)s" <creator's page>`; Instagram — by hand from the Reels tab. A paid
  export — only with the amount and the user's yes.
- **Teardown:** for each link — the video (`yt-dlp -o <id>.mp4 <link>`), frames of the first seconds and a frame sheet
  (`ffmpeg`, as in `references/competitors.md`, "Teardown by seconds"), a transcript (platform subtitles via `yt-dlp
  --write-auto-subs`, or Whisper). Other people's videos, frames and transcripts stay outside git, in the project's
  teardown folder.

## Step 2. Teardown of each reel

For each reel — a table, by the frames with your own eyes, not by the transcript alone:

| Sec | What is in frame | Caption on screen (verbatim) | What is said or sung |
|---|---|---|---|

Under the table: what hooks in the first seconds — one sentence; where the peak is — the second and what happens; the
post caption — the first line and the call. Save the teardown into the reel's folder right away, not at the end: on
fifteen reels the context runs out before the work does.

## Step 3. Principles, not templates

**A template** is a surface with slots: "the first caption — 'Mom, I should've called you more'". The model will put
other words into the same slots, and every scenario will come out a copy of the creator. **A principle** is what the
creator does and why it works, said so it moves to another product without a single word of theirs: "the first caption
is an admission of guilt the viewer recognises in themselves; plain words, addressed to someone you love".

Check each candidate:
1. **Basis:** in how many hits it appears (reel and second) and whether it is in the flops. In fewer than half of the
   hits — a coincidence.
2. **Why it works** — one sentence: what stops or holds the viewer.
3. **Transfer:** how it would look in a reel about a completely different product. Impossible without the creator's
   words — it is a template.

Where to look: the first seconds (frame, first caption, first sound), the first words, the order of the parts, the
rhythm (seconds per caption, cut frequency), the resolution, the post caption and the call, what the creator changes
from reel to reel and what they keep.

Write down separately:
- **What the creator never does** — 3–7 points: words, devices, intonations that are in none of the hits.
- **What does not transfer** — their voice, song, face, brand, signature phrase: that is their expression.
- **What the creator has and we must not** — by the project profile and the "Honesty" section of `SKILL.md`.

## Step 4. Your own scenarios by the principles

1. **Your own truth first.** Product, buyer, occasion — from the project profile. The principle lies on your truth, not
   your product on the creator's plot.
2. **The scenario — by the `SKILL.md` road** from step 1, with an extra line "Principles" in the brief: which P-numbers
   are used and at which stage each. A principle that cannot be shown at a specific stage is not used.
3. **A break with the expression:** neither a frame, nor a line, nor the order of scenes, nor a caption matches the
   creator's. Mechanically: `python3 ${CLAUDE_SKILL_DIR}/scripts/copy_check.py <scenario.md> <teardown folder>` prints
   every shared run of five words or more. Found one — rewrite the line; a run of common words of the language ("I love
   you so much") — name it in the report. The script usually will not catch the creator's first caption, it is shorter:
   compare yours with their captions by eye. After every edit of the scenario — `copy_check.py` again.

## Step 5. Save the creator profile

`<project>/.claude/creative-director/authors/<platform>-<handle>.md` — in the project's git: only principles and short
bases, no transcripts or frames.

```
# <handle> (<platform>) — the creator's principles
Examples: N hits, K flops · teardown folder: <path outside git>
Status: full / preliminary (fewer than 10 hits) / no contrast
Strong at, in one sentence: …

## Principles
P1 · <where> · <the principle in one or two sentences>
   Basis: 9/12 hits (reel·sec, …); in flops: 1/4 · Why it works: … · Transfer: "in a reel about <another product> it is …"

## What the creator never does
## What does not transfer
## What the creator has and we must not
## Reels (reel · views · how many times above usual · the opening in one sentence)
## Scenarios written by the profile (file · which P · result after publishing)
```

The last section is feedback: when a reel by the principles is out, its numbers go here. A principle that failed for us
twice is marked "does not work for us".
