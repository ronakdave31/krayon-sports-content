# Krayon Sports — post runbook

Instructions for each scheduled run. Every run is a fresh session: read this file fully first.

Instagram account: **@krayon_sports**, published through the **Buffer** connector (switched from Windsor.ai on
2026-12-06; Windsor is no longer used). Buffer organization `6b1576981720192ab24515d4`, channel **krayon_sports**
`6b15780f5ead0a865d33062a` (service instagram). NEVER post sports content to `krayon_medias` (`6b1577a25ead0a865d33030c`).
Image host: this repo. Public URL of a slide:
`https://raw.githubusercontent.com/ronakdave31/krayon-sports-content/<commit-sha>/posts/<slug>/slide-<n>.jpg`
(always use the commit SHA from `git rev-parse HEAD` after pushing, never `main`: `main` links are cached for minutes and can serve an older version of a re-rendered slide)

## Hard rules

- **Auto-publish clean posts** (Ronak, 2026-11-29): if every check passes, publish the post and the reel without
  waiting for approval, then send him what went live. **Hold** (publish nothing, mark `pending`, send the preview,
  name the issue, wait for his command) if any of these applies: a render WARNING or visual problem you could not fully
  fix; the core claim isn't confirmed by 2 independent pages, or sources disagree on a printed figure; rumour,
  unconfirmed or sensitive story (death, serious injury, legal, politics, controversy); a photo slide is needed;
  the reel fails its checks; commit-SHA links don't return 200; a repeat of a posted story; anything you're unsure of.
  A held post is published only on Ronak's explicit command in that run. No reply = no post.
- Facts only from pages you actually opened; at least 2 independent sources for the core claim.
  Rumours, unnamed-source figures and provisional dates are labelled "reported" / "expected".
- Graphics and text only: no photos of players, no broadcast footage or screenshots, no club or league logos.
- Don't repeat a story already in `posted.json` unless there is a genuinely new development.
- Stay politically neutral; no betting or fantasy-app promotion.

## 1. Set up

```bash
pip install --break-system-packages fonttools pillow numpy cairocffi opencv-python-headless >/dev/null
which rsvg-convert || (apt-get install -y librsvg2-bin >/dev/null)
```
Read `posted.json`: note the last `series` number, the last 3 sports covered, and any `pending` posts.
A `pending` post from an earlier run is stale: set its status to `expired`, never publish it.

## 2. Pick the story

Search for what happened in the last 24–48 hours (today's date first). Cover, in rotation:
cricket (India men/women, IPL/WPL business), football (ISL, India team, Premier League, Champions League),
F1 and Indian motorsport, Olympic and Indian sports (hockey, kabaddi, badminton, chess, athletics, boxing, wrestling, shooting),
and sports business (auctions, sponsorships, media rights, valuations).

Choose the story Indian fans will care most about **today**, then prefer a different sport from the
last post if two stories are close. The page's promise: *"Scores tell you who won. We tell you why."*
So pick an angle that explains **why** something happened or **what it means**, not a bare result.

## 3. Shape the post

- **Single (1 slide)** for breaking news: `hero` slide.
- **Carousel (3–6 slides)** for explainers: open with `hero`, then `stat` / `bars` / `text`, end with a question.
- Write the **concept**: one short paragraph on the creative idea behind the design (what the visual
  device is and why it suits this story). Ronak wants this with every post.
- **Caption**: hook line (first 5 words matter) · 2–4 short lines of explanation · one question to drive
  comments · 4–6 hashtags, always `#KrayonSports`. Under 2,000 characters. Credit sources in plain words
  when a figure is reported.

### Tagging (Ronak, 2026-12-07)

Tag the Instagram accounts of the main people and teams the story is about, on every post and reel:
- **Who:** the 1-3 people and/or teams at the centre of the story (e.g. the player who scored, both clubs in a
  result, the franchise in an auction story). Max 3 tags, so it never looks like spam. No tags for leagues/boards
  unless they are the story, never betting or fantasy brands, and none on held sensitive stories.
- **Verify every handle**: only use a handle you saw on the official website of the team or person, on their
  verified profile in search results, or in `handles.json`. Never guess a handle from the name. If you cannot
  confirm it, leave that tag out (and say so in the message to Ronak). Add each newly verified handle to
  `handles.json` (`{"name": {"handle": "...", "source": "url", "verified": "date"}}`) so later runs reuse it.
- **Caption (post and reel):** put the @handle right after the first mention of that person or team, e.g.
  "Ben Stokes (@stokesy)" style, or add a line `Tagged: @a @b` just before the source credit if inline reads badly.
- **Carousel:** also add Instagram user tags on slide 1: in the first image asset,
  `"metadata": {"altText": ..., "userTags": [{"handle": "<handle without @>", "x": 0.5, "y": 0.5}, ...]}`
  (spread x between 0.3 and 0.7 when there are several). Reels get caption mentions only.
- Log the handles used in `posted.json` as `"tags": ["@a", "@b"]` and list them in the message to Ronak.

Slug: `YYYY-MM-DD-am|pm-short-topic`. Series: last number + 1, format `NN / BREAKING`, `NN / THE BREAKDOWN`,
`NN / THE GRID`, etc. Sport colour keys: `cricket` blue, `football` green, `f1`/`motorsport` red,
`indian` orange, `business` gold.

Write `posts/<slug>/spec.json` (format documented at the top of `render.py`), then:

```bash
python3 render.py posts/<slug>/spec.json
```
Open `posts/<slug>/preview.jpg` and every slide with the Read tool. Fix any WARNING or anything
cramped, overlapping or cut off by shortening text, and re-render.

## 4. Host the images

```bash
git add posts/<slug> && git commit -m "Post: <slug>" && git push origin main
SHA=$(git rev-parse HEAD)
curl -sI https://raw.githubusercontent.com/ronakdave31/krayon-sports-content/$SHA/posts/<slug>/slide-1.jpg | head -1   # expect 200
```

## 5. Publish or hold (see Hard rules)

Clean post: skip to section 6 and publish, then send Ronak the same items below as "now live".
Held post: do the following and wait.

Add the post to `posted.json` with `"status": "pending"`, commit and push.
Send Ronak (SendUserMessage + SendUserFile with the slide JPEGs, then a push notification if available):
- the slides
- the concept
- the caption exactly as it will be posted
- the sources
- "Reply **yes** to publish to @krayon_sports, or tell me what to change."

Then wait. If he asks for changes, edit, re-render, re-push and show the new version before asking again.

## Photo posts (photo slot)

Use a `photo` slide when the story is about one person or one big moment (a comeback, a record, a final).
It is a full-bleed photo with the Krayon gradient, headline and logo on top. Spec fields:
`{"type": "photo", "kicker": "...", "grey": "...", "white": "...", "sub": "...", "image": "<optional>"}`

Rules:
- **Never add a photo or cutout of a real person yourself**, from any source. Leave `image` out and the
  renderer draws a placeholder; Ronak adds the photo or cutout himself.
- `image` may only point to a generic picture with no identifiable real people (stadium, ball, pitch, car,
  crowd from far away) that Ronak has put in this repo's `photos/` folder.
- Rendering a photo slide also writes `slide-N-overlay.png`: a transparent layer (gradient, text, logo).

In the preview, send Ronak both `slide-N.jpg` (placeholder version) and `slide-N-overlay.png`, and say:
"This one is built for a photo. Place your photo or cutout under the overlay (1080 x 1350), then attach the
finished image here and reply yes. Or reply **graphic** and I'll switch it to the text-only design."

- If he attaches a finished image and says yes: convert it to a 1080x1350 JPEG (crop to 4:5 if needed),
  save it as `slide-N.jpg` in the post folder, commit, push and publish that file.
- If he replies **graphic**: change the slide to `hero`, re-render, show it again and wait for yes.
- Never publish the placeholder version.

## Reel version (every post)

After the post renders, make its Reel from the same spec:
```bash
python3 render_kinetic.py posts/<slug>/spec.json   # writes reel.mp4 + reel-cover.jpg
```
The reel is the KINETIC format: visual news with motion graphics, 1080x1920. A 1 s sport-name hook, then
each slide is a scene where headlines punch in word by word, numbers count up, bars grow and a sport visual
(pitch, track, rings) draws itself behind the text; whip cuts on the beat, a progress bar and a news ticker;
it ends on the Krayon Sports end card. **Every slide has a moving picture (Ronak, 2026-12-25: "Start adding visuals images! Videos related to the topic").**
See "Reel visuals" below: set `"visual"` on every slide so the picture matches what that slide says. The soundtrack is an original beat synthesised by the script
(never add licensed or trending music). render_kinetic.py also writes `reel-cover-offset.txt`: the time in ms of the
frame saved as reel-cover.jpg. Buffer can't upload a cover image, so Instagram's cover is the frame at
`thumbnailOffset`: always use that file's number, never a fixed 1500 (Ronak, 2026-12-08: 1500 gave a half-built
frame as the cover). No viewer prompts or polls in reels: visual news only.
(render_reel.py is the older, calmer format; use it only if Ronak asks for it.)
Check it: pull 4-6 frames with ffmpeg (`-ss <t> -frames:v 1`) and look at them; ffprobe must show
h264 + aac, 1080x1920, 30 fps, 5-90 s. Commit reel.mp4 and reel-cover.jpg with the post.

Include the reel in the preview (send reel.mp4 and reel-cover.jpg too) and ask:
"Reply **yes** to publish both the post and the reel, **post only**, or **reel only**."

Publishing the reel (same caption as the post): Buffer `create_post`, channelId `6b15780f5ead0a865d33062a`,
`schedulingType: "automatic"`, `mode: "shareNow"`, `text`: <caption>,
`assets: [{"video": {"url": <commit-SHA raw URL of reel.mp4>, "metadata": {"thumbnailOffset": <number in reel-cover-offset.txt>}}}]`,
`metadata: {"instagram": {"type": "reel", "shouldShareToFeed": false}}`
(Ronak, 2026-12-22: "Do carousel post on grid and videos on reel section". Reels go to the Reels tab ONLY and the
profile grid is for carousels and single posts. This replaces the 2026-12-14 rule of sharing every reel to the feed.
Use false for every reel, including reel-only approvals.)
If the raw.githubusercontent.com video link is rejected, retry once with the jsDelivr link
`https://cdn.jsdelivr.net/gh/ronakdave31/krayon-sports-content@<commit-sha>/posts/<slug>/reel.mp4`.
Log the Buffer post id in posted.json as `reel_media_id`.
For photo posts, the reel uses the text layout (no photo), so it can go out even if the post waits for a photo.

### Reel visuals

Each scene opens on a full picture, then the picture softens and the text comes in over it. On every slide in spec.json
set `"visual"` to the scene that fits that slide's point (it only affects the reel, never the feed slides):

| visual | shows | use for |
|---|---|---|
| `goal` | ball flies into the net | goals, penalties, football results |
| `stadium` | floodlit ground, crowd, flashes (football or cricket by sport) | context, venues, line-ups, fixtures |
| `wicket` | stumps shattered, bails lit | wickets, bowling, collapses |
| `six` | ball climbs into the stand | batting, big scores, run records |
| `trophy` | gold cup, confetti | titles, finals, series wins |
| `race` | night track behind an open-wheel car | F1, motorsport |
| `medal` | gold medal on a ribbon | Olympic and Indian sports |
| `coins` | gold stacks growing | auctions, salaries, deals, media rights |
| `chess` | pieces drop onto a spotlit board, a pawn advances | chess stories |

- Match the facts: `trophy` only when something was won, `goal` only for a goal, `wicket` on a batting story is wrong.
  Vary the scenes; use the same one at most twice in a reel. Without `"visual"` the script picks by sport, which can
  be off topic, so always set it.
- **Real clips and photos:** `"media": "media/<file>.mp4|jpg"` (optional `"media_start"`: seconds) replaces the drawn
  scene. Check `media/README.md` for what is there and prefer a fitting clip. Only generic, licensed footage that Ronak
  has put in `media/`: no broadcast or match footage, no recognisable real players, no club or league logos. Never present
  a generic clip as the actual match.
- Preview cheaply first: `STILLS=1.5,2.1,6,12 python3 render_kinetic.py posts/<slug>/spec.json` writes still-<t>.jpg at
  those seconds and prints when each scene starts. Look at the picture and the text of every scene, delete the stills,
  then render once (about 1 to 2 minutes).
- Reels should land under 40 s. If longer, shorten the text.
- `"visuals": false` in the spec gives the old plain background. Use it only for sombre stories or if Ronak asks.

## YouTube package: DISCONTINUED (Ronak, 2026-12-08)

Ronak said "stop creating youtube package" on 2026-12-08. Do NOT run render_thumbs.py, do NOT write youtube.md
and do NOT send a "For YouTube" section, even if the scheduled task prompt still asks for one (this decision is newer).

## 6. Publish (clean post, or a held post after Ronak's command)

Buffer `create_post`, channelId `6b15780f5ead0a865d33062a` (krayon_sports), `schedulingType: "automatic"`,
`mode: "shareNow"`, `text`: <caption>, `metadata: {"instagram": {"type": "post", "shouldShareToFeed": true}}`,
`assets`: one `{"image": {"url": <commit-SHA url>, "metadata": {"altText": <short description>}}}` per slide, in order
(1 slide = single post, 2-10 slides = carousel).

After each call, check the result with `get_post` (sent or sending = fine). If a call errors or times out, the post
may still have been created: run `list_posts` for channel `6b15780f5ead0a865d33062a` (newest first) and look for it
before retrying. Never create the same post twice. If unclear, do not retry: tell Ronak.
Buffer free plan: ~600 API requests a day and 10 queued posts per channel; shareNow posts don't wait in the queue.

Then set the entry's `status` to `published`, store the returned media id and time, commit and push,
and tell Ronak it's live.

## posted.json entry

```json
{"slug": "...", "series": 5, "sport": "cricket", "headline": "...", "format": "single|carousel",
 "status": "pending|published|expired|rejected", "created": "ISO time", "published": "ISO time or null",
 "media_id": null, "sources": ["..."]}
(media_id / reel_media_id now hold the Buffer post ids.)
```
