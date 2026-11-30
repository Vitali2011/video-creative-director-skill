# Competitors and the market: see → tear down → rebuild

This file finds out what competitors run, tears down someone else's reel and rebuilds a finding into your own idea.
From a competitor we take **the reason it works**, not the picture: if the reason cannot be said in one sentence, the
idea is not taken — it would be a copy of the surface. The project profile is read here too: it names the competitors
and the research budget.

## Tools

| Tool | What it gives | Price | How |
|---|---|---|---|
| Meta Ad Library website | Who advertises, the page, the ad text and the creative as the viewer sees it, the start date (so how long it has run), how many ads use the same creative; for ads delivered in the EU or the UK, their reach there | $0; in a browser, no login needed | `facebook.com/ads/library/?active_status=active&ad_type=all&country=US&q=<niche phrase>&search_type=keyword_unordered`; one advertiser: `…&view_all_page_id=<id>`; sorting by impressions is in the page's filters |
| Meta Ad Library API | Only ads about social issues, elections or politics, and ads delivered in the EU and the UK — not commercial ads in the US | $0, needs a developer app | facebook.com/ads/library/api |
| A competitor's Reels in the browser | View counts per reel on the account's Reels tab: a reel far above the account's own median is that account's hit | $0; logged out, Instagram shows only part of a profile | sort out the hits by hand: each reel's views against the account's median |
| Teardown by seconds | One frame a second on sheets, a transcript of the sound with times → a table "second · frame · caption · sound" | $0, local | `yt-dlp -o v.mp4 <link>`; `ffmpeg -i v.mp4 -vf "fps=1,scale=240:-2,tile=5x4" s%02d.jpg`; subtitles if the platform has them: `yt-dlp --skip-download --write-auto-subs --sub-langs "en.*" <link>`, otherwise transcribe with Whisper (`faster-whisper`); then look at the sheets with your own eyes (Read) |
| Customer voice: YouTube, Reddit, reviews | Verbatim phrases about pain and desire — the best raw material for hooks | $0 | YouTube subtitles via `yt-dlp --skip-download --write-auto-subs <link>`, comments via `yt-dlp --skip-download --write-comments --write-info-json <link>` (they land in the `.info.json`); Reddit threads and review sites in a browser |
| Demand: Google Trends, Keyword Planner | How much people search for the occasion or the gift by month — when to start a wave | $0 (Keyword Planner needs a Google Ads account) | trends.google.com; ads.google.com → Tools → Keyword Planner |
| TikTok Creative Center, Google Ads Transparency | A selection of top TikTok ads; in Top Ads → See Analytics, a second-by-second chart of someone else's ad: at which second it hooks and loses people (official); Google ads by domain | $0, browser; logged out you see only part of the list | `ads.tiktok.com/business/creativecenter`, `adstransparency.google.com/?domain=<site>` |
| Someone else's hook in two frames | A frame at 0.2 s (what stops people) and at ~2.5 s (which question is open by 3 s): frame, caption, sound, the opening type in one sentence | $0, locally or by link in a browser without login | `ffmpeg -ss 0.2 -i v.mp4 -frames:v 1 h0.jpg`; `ffmpeg -ss 2.5 -i v.mp4 -frames:v 1 h3.jpg`; look with your own eyes (Read) |

What you cannot learn: competitors' spend, their conversions, the targeting of commercial ads in the US. Everything else
is indirect signals.

### Depth of research — by money

| Level | When | What | Price |
|---|---|---|---|
| 0 | always, before any idea batch | the Ad Library website for 3–6 phrases and pages from the profile; the competitors' Reels tabs from the profile; 1–2 customer-voice searches | $0 |
| 1 | a new wave, a new occasion, a new market | the Ad Library for one occasion, 100–200 ads scrolled + a teardown by seconds of the 3–5 best reels | $0, an hour of work |
| 2 | before a big decision | a paid ad-data or scraping service | only with the profile's research budget and the user's yes with the amount |

Start at level 0.

## Step 1. What to tear down: "it pays off" signals

| Signal | How to read it | Trap |
|---|---|---|
| Days running | 30+ — probably pays off, 90+ — evergreen (practice). As a basis for your own idea count 90+ days or 3+ variants | a forgotten campaign also lives long |
| Number of variants of one reel | they are scaling it | count by idea, not by file |
| The angle comes back in new versions months later | probably works | a holiday came back — not proof |
| Batches of new ads every 1–3 days | the seller is actively testing | volume ≠ effectiveness |
| Organic: a reel 3× or more above its account's median | that account's hit | likes per view under 0.5% — maybe boosted |
| EU/UK reach in the ad's details | the only real number | only for ads shown there |

Tear down 3–5 objects deeply at a time, the rest as one row in a table.

## Step 2. The teardown card

One per reel or ad; keep it in the project's swipe file (the path is in the profile, outside git).

| Field | What to write |
|---|---|
| Link, date taken, signal | days running / variants / views and how far above the account's median |
| Opening: type | in one sentence, what stops people; frames at 0.2 s and ~2.5 s |
| Hook verbatim (0–3 s) | plate, first sentence, first frame — for the teardown, not for copying |
| Angle | one sentence: through what reason the viewer will buy |
| Persona | who is in frame, who it addresses, the scene |
| Awareness (Schwartz) | unaware / problem / solution / product / most aware |
| Format | length, frame, one take or edited, "on a phone" or studio |
| Emotion and its proof | what they promise and how they prove it in frame |
| Structure by seconds | where the peak is, where the product's name, where the call, how they hold the middle |
| Offer and call | is the price shown? where does it lead? |
| What breaks our rules | fake reviews, timers, invented discounts, deception about who makes it |
| What the comments say | questions, stories, "is this an ad?", complaints; does the brand answer — raw customer voice (Instagram logged out shows part of the comments, Facebook does not) |
| Why it works | the mechanism in one sentence — not a description of the picture |
| Empty space | what they lack and what we can do |

## Step 3. The market map

From the cards — a table "angle × persona × format × who took it × how many days". You see the taken and the empty
cells. An empty cell is a candidate idea; a crowded one — go there only with another mechanism. Plus the customer voice
— phrases no competitor uses.

## Step 4. Rebuilding into your own idea

1. **Mechanism.** Which lever worked (the result before the cause, the detail before the name, an open question, loss
   aversion, "listen first"). Mechanisms and ideas are not protected — they may be taken.
2. **Our truth.** What of the mechanism can we honestly show about our own product? No honest equivalent — not taken.
3. **A shift on at least two axes:** angle, persona, recipient, occasion, scene, format with length, opening type. One
   axis is a variant of someone else's, not your own idea.
4. **A break with the expression.** Neither the frame, nor a line, nor the order of scenes, nor the plate match theirs.
   Put your scenario next to the card: only the mechanism may coincide.
5. **Hypothesis.** "If X for Y, then Z, because of mechanism M; we drop it if …". A link to the source card.

## Limits

| Limit | What we do |
|---|---|
| Copyright protects the expression (frames, text, script, music), not the idea or a general style | We take the mechanism and the angle; frames, texts and music are our own. Other people's reels and screenshots stay only in the teardown folder, not in ads or on the site |
| Meta's terms forbid automated collection without permission | Do not script the Ad Library with your own Facebook account; a paid data service only with the user's yes |
| A competitor does what we must not: invented reviews, timers, "old" prices | We do not repeat it — the "Honesty" section of `SKILL.md` |

An idea very close to someone else's is the user's decision, not yours.
