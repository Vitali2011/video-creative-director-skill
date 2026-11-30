# Hearth Lane Bakery — profile for the creative director

<!-- A filled example for a fictional brand. Copy it to <project>/.claude/creative-director/profile.md and replace
     every value with your own. The skill reads the whole file before the first line of a scenario. Do not repeat what
     already lives in the project's documents — link it and say which file wins when they disagree. Rows marked
     "example" are invented for illustration. -->

## Sources of truth (read together with this file)

| What | File |
|---|---|
| Product, prices, brand voice, honesty rules | `docs/brand.md` |
| The user's decisions (with dates and their words) | `docs/decisions.md` — wins over this file when they disagree |
| Project rules | the project's `CLAUDE.md` |

## The product in one line

Hearth Lane Bakery is a neighbourhood bakery in Columbus, Ohio: sourdough, cinnamon rolls and celebration cakes; a 6"
celebration cake is $38, ordered online and picked up the next day.

## Who watches and who buys

Locals 30–60 within 5 miles, on Instagram and Facebook; parents ordering birthday cakes, grown-up kids buying for their
parents, regulars who come every Saturday. US English, warm and plain, no slang. Occasions: birthdays all year, Mother's
Day, Father's Day, Thanksgiving pies, Christmas. Start each seasonal wave 3 weeks before the day.

The reels are a series, "A song for…": short AI-generated stories (labelled as AI on the platform) in which a family plays
an original song about someone they love — the dad who makes Sunday pancakes, the grandpa who drives ten under the limit
— with a Hearth Lane cake, loaf or box somewhere in the moment. The songs are the bakery's own, made with an AI music
generator. The people are fictional and are never presented as customers.

## Off limits

- No "best bakery in Ohio" or any superlative we cannot prove; no invented reviews, quotes or "customer" stories
  (`docs/brand.md`, Honesty).
- No allergen or health claims in captions ("nut-free", "healthy"): the kitchen handles nuts.
- No price on screen; the only price in post text is "$38 for a 6-inch celebration cake".
- No real customers, faces or voices without written consent.
- Terms allowed in captions: "fresh every morning", "order by 3 pm for tomorrow", "pickup on Lane Ave".

## What worked for us

The skill builds a new reel like what already worked, so this section is read first and updated after every review of
a published reel.

| Date | Reel | Numbers | What worked or not, and how it differed |
|---|---|---|---|
| (example) | "Dad thinks it's the radio" | 3-s skip rate 31% vs account median 48% | riddle caption from frame 0, the song from the first frame, Dad busy at the stove the whole reel |
| (example) | "Mom's birthday cake" | skip rate 55% | opened on the cake, not on a person: the product before the person (hooks.md, H3) |

Rules of the format that works (by our own numbers): the viewer knows the secret, the hero does not; the hero's face is
seen all reel; they are busy with their own thing and realise slowly; the one who knows drinks coffee and laughs after
the line.

Sample scenario: `reels/example-dad-radio/scenario.md` — the skill reads it as an example.

Do not repeat: reels that open on the product; a cake-cutting peak (a knife in hand is a fiddly action the model
breaks).

## Competitors

| Who | Instagram | Meta page_id | Site | Strong at |
|---|---|---|---|---|
| (example) Rise & Roll Bakery | riseandroll.example | 000000000000000 | riseandroll.example | weekly "behind the counter" series |

Phrases for the Ad Library and the customer voice: "birthday cake columbus", "custom cake pickup", "cinnamon rolls near
me".

## Production

- Takes: the `seedance-video` skill (Seedance 2.5); edit, captions and the file check: `video-edit`.
- Works well: 1–3 people, a kitchen, a car, a dinner table, hands and things, a slow handheld push-in.
- Works badly: crowds, screens with text, a knife cutting a cake, a hand passing a box to someone.

## Reel rulebook

The user's decisions the skill does not know; the craft (what the model shoots, how sound and picture meet, what the
file check measures) lives in the skills and is not retold here.

| What | Rule | Why |
|---|---|---|
| Length and shots | 20–25 s, 5 shots (4–6 allowed); one change and at most two events in a shot; the same people and place | 10 shots were too many for the viewer; 5 read well |
| Who films | Every shot from where a phone could be: in a family member's hand at chest level; in a moving car, on the dashboard; the filmer and the phone are not seen | "Shot on a phone" is the series' look |
| Country object (US) | A small US flag in the background, partly visible all reel: a flag in a vase, a flag on the porch outside the window | The audience is American; it sets the place without a caption |
| Brand object | A Hearth Lane paper box, loaf or cake is in the scene from the first frame, held or on the table — never named in a caption | The product is part of the moment, not an ad |
| Opening | Two openings in turn, reel after reel: **song first** (code `S1`: the song and a riddle caption from the first frame, nobody speaks) and **line first** (a person in frame says one short sentence that ends by 3.5 s, then the song). Whose turn: if the last shot reel was `S1`, take a line, otherwise `S1`. After ten such reels (five per opening) are 72 hours old, compare median views per platform and keep one | Neither has numbers for or against yet |
| First caption | From second 0, on top, a riddle ("Dad thinks it's the radio."), not "who, to whom, occasion". Whose song and why — one caption by second 6 ("His daughter's song for Father's Day.") | A riddle opens a question; the occasion alone does not |
| Song lines | Every sung line stands as a caption while it is sung; the name is sung in the first seconds | Most people watch on mute |
| Peak | One, on the most concrete line; the hero does something with their hands and a thing, or turns with the whole body; one thought caption at the peak ("*wait… the pancakes?!*") | — |
| Captions | At most two at once; if two do not fit, the song line stays, at the end the plate. Hook and plate at least size 22 | Small captions were not read on a phone |
| Hero line in a pause | Optional; quiet, warm or laughing, no pathos: "You did this?", "Is that my name?", "Oh, stop." | — |
| Sound | The song plays to the end at full level and does not dip under a line; started in frame — it enters 0.5–1 s after the touch | A song that dips or starts before the touch reads as an edit |
| Ending | The last 3 s, after the last line and laugh: one white plate "Send this to <whom>"; no question, no website, no code word on screen. Whom: the first case that fits — **accomplice** (who would make such a song with the viewer: grandkids for grandpa → "your cousins"), **hint** (from whom the viewer would like one: "your husband"), **recognition** (who sees themselves in the hero: "a pancake dad"), **straight to them** (the hero is the addressee: "your mom"). A reel about a loss: no send call | Meta counts "share" requests as bait on Facebook; reach there is watched |
| No plastic | People look natural: a smooth "waxy" or "porcelain" face goes to the user before publishing | Natural beats sharp |
| Under the reel | The caption and the first comment by `docs/brand.md`, "Caption style"; the question to the viewer only in the first comment | — |

| Field | Value |
|---|---|
| Song: lyrics ($0) | Song brief — `<reel folder>/song-brief.md`; the session writes two variants by `docs/lyrics-prompt.md` and saves them as `lyrics-a.md` and `lyrics-b.md` |
| Song: music piece | `python3 tools/music.py <reel folder>/lyrics-a.md --verse-and-chorus --out <reel folder>/piece` — the project's own wrapper around its AI music generator (example); it orders only the first verse and chorus, up to 60 s, about $0.15 a piece on our plan (example — check yours), and writes `piece.mp3` and `piece.words.json`. Any generator that gives an mp3 works. Words with seconds: ElevenLabs Music word timestamps (with its composition plan) — or transcribe the mp3 with Whisper: `whisper piece.mp3 --model small --word_timestamps True --output_format json`, then `python3 -c "import json,sys; d=json.load(open(sys.argv[1])); json.dump([[w['start'], w['end'], w['word'].strip()] for s in d['segments'] for w in s.get('words', [])], open('piece.words.json', 'w'))" piece.json`. A plain Whisper list has no lines: for a hero line in a pause, wrap it with the lyrics (`cut_song.py` docstring) |
| Spend rule: music | Ask for a yes with the amount for every piece |
| Spend rule: takes and photos | Video takes: ask for a yes with the amount each time. First-frame photos: a standing budget of $2 a month, written in the user's own words in `docs/decisions.md` — over it, ask |
| Spend log | `docs/spend-log.md`: date, what, amount, the user's words verbatim |
| Reel folder | `reels/<YYYY-MM-DD>-<name>/` — `scenario.md`, `song-cut.mp3`, `words.json`, `handoff-cd.json`; audio and video stay out of git |

## Numbers

Instagram Insights (3-second skip rate, sends, saves) and Facebook Reels insights; the main ones are the skip rate
against the account's median and sends. Account median skip rate: 48% (example).

## Research and money

Research is free (the Ad Library website, TikTok Creative Center, `yt-dlp`); any paid data service only after a yes with
the amount.

## Where to deliver and store

- Ideas, scenarios, teardowns — `reels/` and `research/` (text in git, media outside).
- Other people's reels, frames and teardown cards — `~/Documents/hearth-lane-research/` (outside git).
- To whom: the user; the publishing plan in `docs/content-plan.md`; video takes — `seedance-video`; the edit — `video-edit`.
- Public English texts: written plainly; a humanizer pass is optional.
