# AI creative director skill for Claude Code — short-form video scripts that video models can shoot

**A Claude Code skill (Agent Skill) that turns a brief into a short vertical video scenario — story, song, seconds and
a grey 3D previz — that an AI video model like Seedance can actually shoot, for brands and creators making Reels,
TikTok and YouTube Shorts.**

Most AI video scripts fail on the shoot, not on paper: the model freezes people who "just listen", loses a thing that is
handed over, sings the song over a spoken line, and nobody understands the reel with the sound off. This skill writes
the AI video script around what video models reliably perform, times every action to the sung words of an original
song (an AI music video, in effect), builds a Blender previz storyboard, has a fresh subagent review it cold, and hands
a machine-readable file to the next skill. It also covers the creative work around it: hook ideas, idea batches, UGC ad
concepts, competitor teardowns, trends, and scoring an idea before you pay for video.

## Made with this pipeline

Real reels from [Write a Song for Me](https://www.instagram.com/writeasongforme/), a personalized-song gift brand, made
with earlier versions of these three skills: the scenario and the song cut by creative-director, the takes on
Seedance 2.5 by seedance-video, the assembly and captions by video-edit. The previews are 8 silent seconds; click one
to watch the reel with sound on Instagram. All reels: [@writeasongforme](https://www.instagram.com/writeasongforme/).

<table>
<tr>
<td align="center" width="33%"><a href="https://www.instagram.com/reel/Dfz3mNnCI1j/"><img src="docs/examples/grandpa-radio.gif" width="240" alt="Grandpa thinks it's the radio — AI short video made with Claude Code and Seedance 2.5"></a><br><b>Grandpa thinks it's the radio</b><br>A grandson's song for his grandpa's 80th, played in the truck</td>
<td align="center" width="33%"><a href="https://www.instagram.com/reel/Dfim7rbjMKM/"><img src="docs/examples/soldier-home.gif" width="240" alt="Dad doesn't know I'm home — AI short video made with Claude Code and Seedance 2.5"></a><br><b>Dad doesn't know I'm home</b><br>A soldier surprises his dad while a singer performs the song</td>
<td align="center" width="33%"><a href="https://www.instagram.com/reel/DgRKG81o0u5/"><img src="docs/examples/trucker-last-day.gif" width="240" alt="His last day trucking — AI short video made with Claude Code and Seedance 2.5"></a><br><b>His last day trucking</b><br>A son's song for his dad's final run</td>
</tr>
</table>

## Part of a 3-skill AI short-video pipeline

```mermaid
flowchart LR
    A["creative-director<br/>(this repo)<br/>brief → scenario, song cut,<br/>3D previz, cold review"] -- "handoff-cd.json" --> B["seedance-video<br/>prompt, lint, price,<br/>generate on Seedance 2.5,<br/>frame review"]
    B -- "handoff-sv.json" --> C["video-edit<br/>assemble, captions, checks,<br/>1080×1920, post copy"]
    C --> D["final/"]
```

| Skill | What it does | Repo |
|---|---|---|
| **creative-director** (this repo) | Brief → scenario in plain words and by stages → lyrics → music cut timed to the sung words → Blender previz → cold review → `handoff-cd.json` | https://github.com/Vitali2011/video-creative-director-skill |
| seedance-video | Writes the Seedance 2.5 prompt, lints it, prices it, generates after your yes, reviews the take frame by frame | https://github.com/Vitali2011/seedance-video-skill |
| video-edit | Assembles the reel, lays the song and captions, checks the finished file, 1080×1920, post copy | https://github.com/Vitali2011/video-edit-skill |

## Install

All three side by side (recommended — the skills read each other's files through `~/.claude/skills/<name>/`, so the
folder names must match the skill names):

```bash
git clone https://github.com/Vitali2011/video-creative-director-skill ~/.claude/skills/creative-director
git clone https://github.com/Vitali2011/seedance-video-skill ~/.claude/skills/seedance-video
git clone https://github.com/Vitali2011/video-edit-skill ~/.claude/skills/video-edit
```

Or with the [skills CLI](https://github.com/vercel-labs/skills), which puts Claude Code skills into `~/.claude/skills/`
(the `git clone` lines above are the route we test):

```bash
npx skills add Vitali2011/video-creative-director-skill -g -a claude-code
npx skills add Vitali2011/seedance-video-skill -g -a claude-code
npx skills add Vitali2011/video-edit-skill -g -a claude-code
```

This skill only: run the `creative-director` line of either block. Scenarios, hooks, ideas and reviews work alone; `previz.py check` needs
`seedance-video` beside it (it reuses that skill's list of moves the model does not perform), and the beat grid for
song seams comes from `video-edit`.

One project only: clone into `<project>/.claude/skills/creative-director` (and the siblings into
`<project>/.claude/skills/`). Claude Code picks skills up automatically
([Agent Skills in Claude Code](https://code.claude.com/docs/en/skills)).

Then give the skill your brand: copy `assets/profile.example.md` to `<project>/.claude/creative-director/profile.md`
and fill it in (who watches, what is off limits, the reel rulebook, the music command and the spend rule).

**Requirements**

- Python 3.9+ (the scripts use the standard library; tests ran on 3.9 and 3.12), `ffmpeg` and `ffprobe` (cutting the
  song, rendering the draft).
- [Blender](https://www.blender.org/download/) for `previz.py build` — built and run with Blender 5.3; the script uses
  only the Workbench engine, primitive meshes and keyframes and does not check the version. It looks for
  `/Applications/Blender.app` (macOS) or the `BLENDER` environment variable (`BLENDER=blender` on Linux).
  `previz.py check` and `handoff` need no Blender.
- [uv](https://docs.astral.sh/uv/) to run the Pillow-marked draft (`uv run --with pillow …`) and `video-edit`'s beat
  grid (numpy, scipy, librosa).
- An AI music generator of your choice. This skill calls no paid API itself; keys for your music tool and for
  `seedance-video` live in your environment or your project's `.env` — never in the repo, never printed.

## Quick start

> **You:** Make a 25-second Reel for our bakery: Dad flips pancakes on a Sunday, his daughter plays him a song about
> his smiley-face pancakes from the kitchen radio, and he slowly realises it's about him.

Claude will:

1. Read your profile and write the brief with one line: "The viewer must understand: …".
2. Write the scenario by your reel rulebook — 5 shots in Seedance's camera words, every person busy with a thing, the
   peak as a hand action — and paste the plain-words version into the chat. A fresh subagent checks the first-frame
   photo before you are asked for a yes.
3. Write two lyric variants for $0 and pick one; ask your yes with the amount before ordering the music piece.
4. Cut the song with `cut_song.py`: words in seconds, pauses between lines, music levels in each pause — so the
   spoken line lands in a pause, not over the singing.
5. Build a grey 3D draft in Blender (`previz.py build`), which checks about twenty rules (the speaker's face in frame, captions
   above heads, no car through a wall, the song 0.5–1 s after the tap) and sends you the marked draft.
6. Run one cold review by a fresh subagent and fix what blocks.
7. Write `handoff-cd.json` for `seedance-video` and tell you what is ready and what was spent.

## What it does

- Writes short-form video scenarios a video model can shoot: one change per stage, whole-hand actions with things,
  positions against fixed objects, phone-height cameras, no looks into the lens.
- Times picture to song: `cut_song.py` cuts a music piece on whole bars, writes `words.json` (words, gaps, gaps between
  lines) and refuses a take longer than 30 s or a spoken line with no pause to hold it.
- Builds a Blender previz storyboard from a JSON scene (rooms, stairs, streets, people, cars, cameras) and refuses
  impossible places: stairs into a ceiling, things floating, a car sliding sideways or through a building.
- Runs a cold review with a fresh subagent and a muted-viewer retelling (`panel_text.py`).
- Hook ideas: a catalogue of 30 coded openings (song first, picture, story, text, sound, format) and 12 common failures.
- Idea batches by ten generators and a sieve; UGC ad and organic concepts as cards with a hypothesis.
- Competitor teardowns with the Meta Ad Library, TikTok Creative Center and `yt-dlp`; weekly trend scan.
- Writing in a creator's style by principles, not templates, with `copy_check.py` against verbatim copying.
- Diagnoses a published reel by its first-seconds numbers; writes the caption question and first comment without
  engagement bait.

## Cost

The skill itself is free to run beyond your Claude usage: lyrics are written in the session ($0); `cut_song.py`,
`previz.py` and the checks run locally ($0). Paid steps, each only after your yes with the amount:

- **Music piece** — your generator's price; check your plan.
- **First-frame photo and the video take** — priced by `seedance-video` before any spend; its README lists Seedance 2.5
  on OpenRouter at ≈ $0.103 per second at 480p, Seedance 2.5 Flash at ≈ $0.067 (checked 2026-11-30).
- **Editing** — `video-edit` is local and free.

## Honest limits

- The rules come from one brand's reels: US audience, family moments with an original song, Seedance 2.5 takes (and a
  trial on one other video model). Other models and formats may need other rules.
- It does not generate video, music or photos itself, and it does not publish.
- A spoken line in a pause of the song needs a words file split into lyric lines (ElevenLabs Music's composition plan,
  or a Whisper word list wrapped with the lyrics); a plain word list works for reels without such a line.
- Caption timing rules (characters per second, reading speed) are tuned for English.
- `previz.py build` needs Blender; `previz.py check` needs `seedance-video` installed beside it.
- It was written for and tested in Claude Code only.

## How it works

1. Brief — the line "The viewer must understand".
2. Scenario by the profile's reel rulebook and the shootability table; the plain-words block to you; the first-frame
   photo checked by a fresh subagent, then your yes.
3. Two lyric variants for $0, one picked.
4. A music piece — the only paid step of the road, after your yes.
5. `cut_song.py` — seconds from the sung words, shifted by the song's entry.
6. 3D draft: `previz.py build` — READY, the marked draft to you.
7. Cold review — one round; a second only after the scene is rebuilt.
8. `previz.py handoff` → `handoff-cd.json` for `seedance-video` and `video-edit`.

## Files

```
SKILL.md                     the road (steps 1–8), the shootability rules, honesty
references/                  side tasks: ideation, hooks, competitors, trends, author-style, shootable, review,
                             sound-and-picture, comments, cold-review (reviewer and viewer tasks)
scripts/                     cut_song.py, previz.py + previz_place.py (Blender previz), panel_text.py, copy_check.py,
                             and their tests (test_*.py)
assets/                      profile.example.md (a filled example for a fictional bakery), scenario-template.md,
                             handoff-cd.example.json
evals/                       evals.json and the scenarios and words file they use
docs/examples/               preview GIFs of reels made with the pipeline (README only)
```

Tests: `python3 -m pytest scripts -q` — with the three skills installed side by side, 142 pass; this repo alone, 45 pass
and the two previz test modules are skipped (they need `seedance-video` beside it). No Blender is needed for the tests:
the Blender side runs against a stand-in.

## FAQ

**What is a Claude Code skill?** A folder with a `SKILL.md` that Claude Code loads when your request matches its
description. You talk normally ("write a TikTok script for…") and Claude follows the skill's steps and scripts.

**Do I need Blender?** Only for the 3D previz draft (`previz.py build`). Ideas, hooks, scenarios, reviews and the song
cut work without it.

**Which AI music generator does it work with?** Any that gives an mp3. For timing it needs the sung words with
seconds: ElevenLabs Music word timestamps, or a plain `[[start, end, word], …]` list, for example from Whisper word
timestamps.

**Does it work with Veo, Kling, Runway or Sora?** The scenario rules are about what video models perform, but they were
measured on Seedance 2.5, and the hand-off file is read by `seedance-video`. Other models are untested.

**Does it make the video?** No. It writes the scenario, cuts the song and builds the previz; `seedance-video` shoots the
take and `video-edit` assembles the final file.

**Can I use it for UGC-style ads and TikTok ads?** Yes — the hooks catalogue, idea cards and competitor teardowns cover
ads, and the honesty rules keep generated people from being passed off as customers (FTC 16 CFR 465).

**What does it cost?** See Cost: the skill's own steps are free; you pay only for the music piece, the photo and the
take, each after your yes with the amount.

## License

MIT — see `LICENSE`. Issues and pull requests are welcome.
