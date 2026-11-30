# Sound and picture as one

A viewer believes a reel with a song when the sound, the faces and the captions run on one clock. A reaction before the
line it answers, or a spoken line over the singing — and the reel reads as a splice. Here are the rules for step 5 of
`SKILL.md` and a way to find the cause when a finished reel "doesn't feel whole".

## Rules

1. **The picture is built to the song.** First the seconds of the sung words (`words.json`), then what people do.
   Reels where the video was shot first and the song laid under it with a shift looked like a splice.
2. **Cause before effect.** A person answers words after they are heard — about a second after the word they answer:
   they need to hear and understand it. A smile or tears before those words look like acting. A habit the song sings
   about is different: what the hero does anyway (holds the wheel with one hand, stirs the pot) can happen at the same
   time as the line about it — that is how the viewer sees the song is about them.
3. **No silence at the start.** The reel opens with the song from the first frame or with a live line (which one — the
   project profile); after a line the song enters at its end (`song.enters_at` = `opening.end`, by 3.5 s at the latest)
   and sings the name in its first seconds. If the song is started in frame, it enters 0.5–1 s after the touch, never
   earlier (in our trials it started before the tap more than once). Instagram: "Make sure the first 3 seconds of your
   reel are engaging, so that people don't move on" (creators.instagram.com/faq).
4. **From its entry the song plays at full level to the end** and does not dip under a line (the user asked for this
   after four different reels): a dipped song sounds like a dropout, and the subtitle carries the line's words. There is
   one source of the song in frame, or none.
5. **The peak is on the most concrete line,** not on the name: a detail from life moves more than a name.
6. **A hero line in a pause of the song is optional; if there is one, it sits in the pause right after the line it
   answers and fits in it.** Over singing neither the line nor the lyric is heard. The pause sets the line's length
   (`line_gaps` in `words.json`), not a word count. To estimate how long it sounds, use our takes: about 0.3 seconds a
   word (an eight-word line took 2.2 seconds). It does not fit — shorten the line.
7. **A song line shown as a caption stays on screen while it is sung.** A thought caption does not argue in meaning with
   the line being sung at that second.
8. **The reel ends in the pause after a line,** not mid-word; a shot changes at the end of a phrase or a line.
9. **What is sung is what is seen.** The piece of the song is chosen by meaning; if the needed line is not in it, that
   is a fix of the song brief (step 3), not of the edit.
10. **A caption does not speak of what is not in frame** ("the kids knew" when no kids are seen).
11. **The hero's thought as a caption is a hint for those watching with the sound off:** third person, short, one emoji
    ("*she has no idea…* 🤫"). Without it viewers did not understand why an object was shown.

Sound levels, reading speed and caption placement are checked by `video-edit` on the finished file.

## The finished reel doesn't feel whole — how to find the cause

Requests: "the song and the video don't match", "the reel doesn't feel whole". You need the finished reel, the clean song
file and its words with seconds.

1. Write it out by seconds: what is sung, what the hero does, what is written on screen, whether the song is heard.
   Frames and words by seconds come from the `video-edit` skill; take the song's words from its words file — speech
   recognition makes mistakes on singing under music.
2. Go through rules 1–11 on this table and name the second of each breach.
3. Split the answer in two: what the edit fixes for free (shifting the song, trimming, captions) and what needs a new
   take (a reaction before its line in the take itself, a line over singing in the take's sound, no line in the first 3
   seconds).
4. Give the advice "how to build the next one" in the same table on the real song lines, not as a list of principles.
