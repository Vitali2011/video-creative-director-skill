# Short-video trends: where to look, how to tell a real one, when to jump

This file is the weekly scan of formats: what people watch now and what of it the brand should take. Source labels:
**official** — a platform's page, **practice** — what practitioners say, **estimate** — our conclusion. Platform menus
change: check the path in the app with your own eyes. The project profile is read here too.

**The main point.** For a brand a trend is **a format, a hook and an occasion**, not a trending sound: a brand may not
use licensed music from the platforms' libraries in posts and ads (section 6). Instagram itself says trends are defined
"using factors like audio and hashtags", but "We encourage people on Instagram to post content that is original to get
the best reach" (official, creators.instagram.com/faq).

## Contents
1. Built-in trend screens
2. What can be automated for free
3. Weekly routine, ~30 minutes
4. A real trend or a bought post
5. Life cycle: when to jump
6. Music — the rule for brand accounts

## 1. Built-in trend screens

| Platform | Where | What you see | Access | Source |
|---|---|---|---|---|
| Instagram | Professional dashboard → Inspiration / trending audio | reels popular with your audience; save trending sounds | professional account, the app | official, creators.instagram.com/blog/get-inspired (~2024) |
| Instagram | Edits app → Inspiration | a feed of reels with trending audio and templates | an Instagram account | official, about.fb.com, 2025 |
| Instagram | Reel editor → audio → Trending; ↗ next to a sound in someone's reel | the region's sounds, the number of reels with the sound | any account; most music is closed to businesses | practice |
| Facebook | Professional dashboard → Inspiration Hub; reel templates | popular reels, hashtags, topics, music | professional mode or a Page | official, about.fb.com, 2023 — no newer help page |
| YouTube | Studio → Trends | "top searches based on your audience… over the last 28 days"; "Breakout videos" of similar creators; "Content gaps" for Shorts | your own channel | official, support.google.com/youtubecreatorstudio/answer/11962757 |
| TikTok | Creative Center → Trends (Hashtags, Videos), Top Ads, Keyword Insights | a hashtag's curve, related videos, audience, regions; the best ads by country | "a login is not required", but logged out you see only part of the list | official, ads.tiktok.com/help/article/creative-center and how-to-use-trends (updated 2026); the pages are built by script — browser only |
| Pinterest | trends.pinterest.com: Search trends, **Moments** ("how interest builds, peaks, and cools"), age and gender filters | up to 2 years of history — a calendar of "when people start preparing" | basics without login; details and Moments need a login | official, help.pinterest.com/business/article/pinterest-trends |
| Google | Trends → Trending now (updated "on average every ten minutes"), Explore (0–100 over time and by state, the YouTube Search tab) | demand for an occasion and a word | no login | official, support.google.com/trends/answer/3076011 |

The built-in Meta screens have no "what my age group watches" filter (assumption: not found in the documentation) — it
shows indirectly through neighbouring pages of your audience and the Ad Library. YouTube Studio's tabs are built from your
own channel's audience: an empty channel has little data (estimate).

## 2. What can be automated for free

| Source | What it gives | Limit and terms (official) | Status |
|---|---|---|---|
| Instagram Graph API, `business_discovery` | posts of other business and creator accounts with their counts | the app's call limit (error #4 — wait) | needs your own professional account, a Meta app and a token; no script in this skill |
| Instagram Graph API, hashtags (`ig_hashtag_search`, `top_media`, `recent_media`) | popular and fresh posts by tag | "a maximum of 30 unique hashtags" per 7 days; `recent_media` — last 24 h only; `top_media` "Will not return promoted/boosted/ads media"; no username and no views | needs App Review "Instagram Public Content Access" — the user's step |
| YouTube Data API v3, `videos.list chart=mostPopular` | popular by country and category | 1 unit a call, a pool of 10 000 a day | a Google Cloud key |
| YouTube Data API v3, `search.list order=viewCount publishedAfter=…` | fresh videos for a query | a separate bucket of 100 calls a day, 1 unit each | Shorts are not flagged — tell them by duration (assumption) |
| `yt-dlp` | search and transcripts with no key: `yt-dlp "ytsearch20:<query>" --flat-playlist --print "%(id)s\t%(view_count)s\t%(duration)s\t%(title)s"`; subtitles: `yt-dlp --skip-download --write-auto-subs --sub-langs "en.*" <link>` | — | works |
| Google Ads Keyword Planner | monthly search volumes over 12 months | needs a Google Ads account; via the API 1 request a second | in the Google Ads web app, or its API |
| Meta Ad Library | active ads, start dates, variants | — | the website in a browser (`references/competitors.md`) |

The Instagram, Facebook and TikTok Creative Center screens have no API — by hand only. Paid services (vidIQ, Tokboard,
Pentos, Exploding Topics, Foreplay, Atria) are not needed at $0; they make sense if the brand seriously runs TikTok
(estimate).

## 3. Weekly routine, ~30 minutes

| # | What | How | Min |
|---|---|---|---|
| 1 | Outliers among competitors and neighbouring pages of your audience | their Reels tabs from the profile: reels far above the account's median in the last 14 days | 3 |
| 2 | Not an ad? | check the top 5 outliers against the Meta Ad Library | 4 |
| 3 | YouTube for the week | `yt-dlp "ytsearch20:<niche phrase>"` for 5–10 phrases, or `search.list` with `publishedAfter` = 7 days, `order=viewCount` | 2 |
| 4 | Demand by occasion | Google Trends Explore for the profile's country, 90 days; once a month — Keyword Planner | 5 |
| 5 | Meta screens | phone: Inspiration in Instagram, Edits, Inspiration Hub in Facebook — write down 3 **formats**, not sounds | 6 |
| 6 | TikTok | browser without login: Creative Center → Hashtags (country, 7 days), Songs → Breakout, Top Ads for a niche word | 5 |
| 7 | Pinterest | Moments for the nearest occasion, Search trends for the niche words from the profile | 3 |
| 8 | Log | one row: format, 2–3 links, how many independent accounts, decision "take / wait / skip" | 2 |

Steps 1–3 can be scripted and live in the project's morning summary (estimate). The log goes into the folder from the
profile.

## 4. A real trend or a bought post

| Sign | How to read it | Label |
|---|---|---|
| Likes to views | a live reel usually has 1–5%; 0.05% (100k views, 48 likes) is almost certainly an ad | practice; the example — estimate |
| The same creative in the Ad Library | active as an ad — the views were probably bought | estimate (officially only that `top_media` by hashtag excludes ads itself) |
| Many independent accounts | a format at 5+ unrelated creators within 2 weeks is a trend; one account with a series is its own device | estimate |
| Outlier against the account's own median | ×3 and above matters more than absolute views (practitioners: "3x or 4x"; outlier tools flag ×10 over 90 days); the best signal is a small account: "the only thing that explains it is the concept" (a YouTube creator-coach, 2026) | practice |
| The number of uses grows | a hashtag's curve and Breakout for songs on TikTok; the count of reels on a sound's page week over week | official (TikTok) / practice (Instagram) |

From an outlier copy **the story arc** in one line, not the look; move the arc onto your own product.

## 5. Life cycle: when to jump

No platform publishes an official trend life cycle. Practice: sound memes live 1–3 weeks, get in on the rise, in the
first 3–7 days; **formats** ("thought we forgot", "watch his face when he gets it") live for months. If the profile's
audience does not follow sound memes, bet on formats (estimate; who watches — the profile, "Who watches and who buys").
A seasonal occasion — prepare the reels 2–3 weeks before the wave starts; see when it starts on past years' Google
Trends and Pinterest Moments curves (assumption — check the curve, not memory).

## 6. Music — the rule for brand accounts

**Brand ads and posts carry only their own music (own recording, own licence). A trending sound is a hint about the
format, not the track.** Your own track in a reel becomes the brand's "Original audio", and others may reuse it.

| Platform | Rule | Source |
|---|---|---|
| Meta, general | music for commercial purposes without a licence is forbidden; the rights holder may block it | Music Guidelines (wording as reported by the press — practice) |
| TikTok | "Businesses cannot use the general music library for commercial usage"; businesses get the Commercial Music Library for everything commercial, organic posts, duets and stitches included | official, ads.tiktok.com/help/article/commercial-music-library (updated 2025) |
| YouTube Audio Library | "copyright-safe" on YouTube; outside YouTube — no guarantees; Creative Commons requires credit | official, support.google.com/youtube/answer/3376882 |

The advice "switch the business account to a creator account for trending music" (practice) does not fit: a brand's post
is commercial use, and the platforms' licences are not made for it.
