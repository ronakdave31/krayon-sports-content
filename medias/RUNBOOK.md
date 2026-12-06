# Krayon Medias: daily post runbook

Instructions for each scheduled run. Every run is a fresh session: read this file fully first.
This kit lives in the `medias/` folder of the repo `ronakdave31/krayon-sports-content`
(the Krayon Sports kit is in the repo root; do not touch it).

Brand: **Krayon Medias**, a creative and digital marketing agency in India (founder Ronak Dave).
Tagline: "Colouring ideas into reality." Website krayonmedias.com · hello@krayonmedias.com · +91 83693 10255.
Channels: Instagram **@krayon_medias**, LinkedIn company page **linkedin.com/company/krayonmedias**,
YouTube **@KrayonMedias** (Ronak uploads YouTube himself).

Image host: this repo. Public URL of a file:
`https://raw.githubusercontent.com/ronakdave31/krayon-sports-content/<commit-sha>/medias/posts/<slug>/<file>`
(always the commit SHA from `git rev-parse HEAD` after pushing, never `main`).

## Look: the @krayon_medias house style (never the Krayon Sports theme)

Match the live grid at instagram.com/krayon_medias. Use ONLY `render_agency.py` (posts + thumbnail) and
`render_agency_reel.py` (reel). Never use the Krayon Sports renderers, news ticker, progress bar or music.

- Background near-black `#0E0E0E` or paper `#F2F0EA`. Alternate dark and light between posts so the grid
  reads as a pattern; inside a carousel, mixing both is fine.
- Tiny DM Mono eyebrow top-left (e.g. FIRST PRINCIPLE, THE DIFFERENCE, CLIENT SAYS, TRANSLATED, FREE TOOL),
  thin concentric arcs in the top-right corner.
- Big two-colour headline: `line1` in ink/paper, `line2` in coral, blue or violet. Short and punchy, like
  "Nobody reads. / Everybody looks." or "Your logo is not your / brand."
- One short body line, then ONE visual idea: bullets, steps, chat (client POV), compare, stat, swatches, receipt.
- `krayon.` logo bottom-left, krayonmedias.com bottom-right. No emoji inside slides (the fonts can't draw them);
  emoji are fine in captions.
- Reels: calm editorial motion (panels wipe up, lines rise in, arcs drift), **silent: no music of any kind**.
  Ronak can add audio in the Instagram app himself if he wants.

## Think like an agency (the creative angle)

Every post must have an idea, not just information. Ronak wants the concept with every post. Good angles:
- **First principles**: a sharp truth about brands ("Your logo is not your brand.", "Nobody reads. Everybody looks.")
- **Client translated / POV**: the funny gap between what clients say and what they mean ("Make it pop."),
  light Hinglish is welcome, never mocking a real client
- **Before / after thinking**: show the fix, not just the rule
- **Trend breakdowns** from the agency's view: what a launch or campaign teaches a brand
- **Krayon Lab**: one free tool, the problem it solves, 3 steps
- **Festivals**: a warm greeting with a clever design idea (like "Our kind of rangoli." or "The flute is hollow.")
Write the post as Krayon talking to founders and marketing heads: confident, warm, a little witty.

## Peak posting time (changes every day)

Each weekday has its own scheduled run, about 75 minutes before that day's peak time, so Ronak can approve before it.
Publish at the peak time below (IST), not when the run starts:

| Day | Peak time (IST) | Why |
|---|---|---|
| Mon | 7:00 pm | Indian audiences peak in the evening; Monday's strongest hour is around 7 pm |
| Tue | 12:30 pm | Midweek lunch scroll, also a good LinkedIn slot |
| Wed | 6:00 pm | Wednesday is the strongest day; 6 pm is one of its top slots |
| Thu | 9:00 am | Thursday morning is a top Instagram slot and LinkedIn's work-morning peak |
| Fri | 11:00 am | Friday afternoons drop off, so go late morning |
| Sat | 7:30 pm | Weekend audiences scroll in the evening |
| Sun | 8:30 pm | Sunday 8-10 pm catches people preparing for the week |

If Ronak approves before the peak time, wait (sleep in short steps) and publish at the peak time.
If he approves after it, publish right away. If Instagram Insights later show a better time for @krayon_medias,
Ronak can change this table and the run times.

## Hard rules

- **Preview first, always** (Ronak, 2026-12-06). Never publish anything until Ronak replies in this run.
  He can reply **yes** (publish everything), **instagram only**, **linkedin only**, **post only**, **reel only**,
  or ask for changes. No reply = nothing is published; the post stays `pending`.
- Writing rules: never a comma before "and", never long dashes (use a normal hyphen or rewrite).
  British spelling (colour, organise). Plain, confident, friendly; no hype words like "game-changer".
- Every post needs a **concept**: one short paragraph on the creative idea behind the design.
- Facts, figures and trend claims only from pages you actually opened, at least 2 independent sources for any
  number you print. Label estimates as "est." and name the source in the caption.
- No other brands' logos, no screenshots of other people's work, no photos of real people, no licensed or trending
  music (no music in reels at all). Brand names may appear as plain text when they are the news.
- Never claim results, clients or numbers for Krayon Medias that Ronak has not given. No fake testimonials.
- Don't repeat a topic already in `posted.json` within 60 days.
- Stay politically and religiously neutral; festival posts are warm greetings plus a useful marketing angle.

## 1. Set up

```bash
cd medias
pip install --break-system-packages fonttools pillow >/dev/null
which ffmpeg >/dev/null || (apt-get install -y ffmpeg >/dev/null)
which rsvg-convert || (apt-get install -y librsvg2-bin >/dev/null)
```
Read `posted.json`: the last 5 pillars, topics and themes, and any `pending` entries.
A `pending` entry from an earlier day is stale: set it to `expired`, never publish it.

## 2. Pick the pillar and the topic

Pillar by weekday (IST), unless a festival or marketing day override applies:

| Day | Pillar (`sport` key) | What it is |
|---|---|---|
| Mon | `tips` | Design tip: type, colour, layout, logos, social creatives |
| Tue | `trend` | Trend breakdown: what a launch, campaign or viral moment teaches brands |
| Wed | `lab` | Krayon Lab tool: one free tool, what it solves, how to use it in 3 steps |
| Thu | `tips` | Marketing tip: hooks, captions, reels, ads, SEO, LinkedIn |
| Fri | `trend` | Trend breakdown (different industry from Tuesday) |
| Sat | `festival` if one is within 3 days, else `tips` | Festival or marketing day: greeting plus a brand angle |
| Sun | `tips` | Quick myth vs fact or a before/after principle |

**Festival override (any day):** if a major Indian festival or a big marketing day (Diwali, Holi, Navratri,
Eid, Christmas, New Year, Republic Day, Independence Day, Women's Day, Valentine's Day, Black Friday...) is
today or tomorrow, make a `festival` post instead. Check the date on 2 sources (e.g. the Krayon Lab
festival calendar page https://krayonmedias.com/indian-festival-calendar-2027 plus a calendar site).

Topic guidance:
- `tips`: one idea per post, useful in under a minute, practical for small businesses and startups.
- `trend`: search news from the last 7 days (launches, ads, viral campaigns, platform changes like Instagram or
  LinkedIn features). Angle: "what brands can learn". Verify facts on 2 pages.
- `lab`: rotate through the tools listed on https://krayonmedias.com/tools (open it to get names and URLs).
  Put the tool URL in the caption as plain text ("link in bio" on Instagram).
- `festival`: a warm greeting plus one smart marketing idea for the day. Never stereotypes.

## 3. Shape the post

- 3-6 slides is the default (cover, 1-4 idea slides, last slide asks a question or gives the takeaway).
  A single slide is fine for a first-principle post or a festival greeting.
- Spec format is documented at the top of `render_agency.py`. Set `"pillar"` (tips|trend|lab|festival) and
  `"theme"` (dark|light, opposite of the last post in posted.json).
- Slug: `YYYY-MM-DD-short-topic`. Folder: `posts/<slug>/`. Put `concept`, `caption`, `linkedin` and `sources` in the spec.
- **Instagram caption**: hook (first 5 words matter) · 2-4 short lines · one question · 4-6 hashtags, always
  `#KrayonMedias`. Under 2,000 characters.
- **LinkedIn text**: rewritten for LinkedIn (not a copy): a strong first line, 3-6 short lines with the takeaway,
  a question, 3 hashtags incl. `#KrayonMedias`. Under 1,300 characters. Also save it as `posts/<slug>/linkedin.md`.

```bash
python3 render_agency.py posts/<slug>/spec.json
```
Open `preview.jpg` and every slide with the Read tool. Fix any WARNING, or anything cramped, overlapping, cut off
or too empty, by editing text and re-rendering.

## 4. Reel, LinkedIn PDF and YouTube package

```bash
python3 render_agency_reel.py posts/<slug>/spec.json      # reel.mp4 + reel-cover.jpg (1080x1920, silent)
python3 render_agency.py posts/<slug>/spec.json --thumb   # yt-thumbnail.jpg (1280x720)
python3 -c "from PIL import Image;import glob,sys;d=sys.argv[1];f=sorted(glob.glob(d+'/slide-*.jpg'));ims=[Image.open(x).convert('RGB') for x in f];ims[0].save(d+'/carousel.pdf',save_all=True,append_images=ims[1:],resolution=150)" posts/<slug>
```
Check the reel: pull 4-6 frames with ffmpeg (`-ss <t> -frames:v 1`) and look at them; ffprobe must show
h264 (+ a silent aac track), 1080x1920, 30 fps, 5-90 s.
Write `posts/<slug>/youtube.md`: **Title** under 100 characters ending in `#Shorts`; **Description** 2-3 short
paragraphs, then "Krayon Medias: colouring ideas into reality." and "Instagram: @krayon_medias", 3-5 hashtags
incl. #Shorts; **Tags** 6-10 search phrases. Same writing rules.

## 5. Host, then preview to Ronak

```bash
cd .. && git add medias/posts/<slug> && git commit -m "Krayon Medias post: <slug>" && git push origin main
SHA=$(git rev-parse HEAD)
curl -sI https://raw.githubusercontent.com/ronakdave31/krayon-sports-content/$SHA/medias/posts/<slug>/slide-1.jpg | head -1   # expect 200
```
Add the entry to `medias/posted.json` with `"status": "pending"`, commit and push.

Send Ronak (SendUserMessage + SendUserFile, then a short push notification):
- the slides, reel.mp4, reel-cover.jpg
- the concept
- the Instagram caption and the LinkedIn text, exactly as they will be posted
- the sources (if any)
- "For YouTube": youtube.md text and yt-thumbnail.jpg
- "Reply **yes** to publish to Instagram and LinkedIn, or **instagram only**, **linkedin only**, **post only**,
  **reel only**, or tell me what to change."
Say in the message what time it will go live (today's peak time). Then wait for his reply in this run. If he asks for changes: edit, re-render, re-push, show again.

## 6. Publish (only after Ronak's reply, at today's peak time) with the Buffer connector

Publishing now goes through **Buffer** (free plan), not Windsor.ai. Organization "My organization"
`6b1576981720192ab24515d4`. Channels (check with `list_channels` if anything fails):
- Instagram **krayon_medias**: `6b1577a25ead0a865d33030c`
- LinkedIn Krayon Medias page: look it up with `list_channels` (service `linkedin`). If it is not there, LinkedIn
  isn't connected yet: send Ronak the LinkedIn text and carousel.pdf to post by hand.
- NEVER post Krayon Medias content to `krayon_sports` (`6b15780f5ead0a865d33062a`).

All calls use `create_post` with `schedulingType: "automatic"` and `mode: "shareNow"` (publish immediately at the
peak time). Asset URLs must be the commit-SHA raw.githubusercontent.com links (public, permanent).
- Instagram carousel: `assets` = one `{"image": {"url": ..., "metadata": {"altText": ...}}}` per slide in order,
  `metadata.instagram = {"type": "post", "shouldShareToFeed": true}`, `text` = Instagram caption.
- Instagram single slide: the same with one image.
- Instagram reel: `assets` = `[{"video": {"url": <reel.mp4>, "metadata": {"thumbnailOffset": 1500}}}]`,
  `metadata.instagram = {"type": "reel", "shouldShareToFeed": false}`, same caption.
- LinkedIn carousel: `assets` = `[{"document": {"url": <carousel.pdf>, "title": <short title>, "thumbnailUrl": <slide-1.jpg>}}]`,
  `text` = LinkedIn text. Single slide: one image asset instead.
After each call, check the returned post status with `get_post` (sent or sending is fine; error = tell Ronak the
exact message and do not retry blindly). Never call create_post twice for the same item: if unsure, `list_posts`
for that channel first.
Buffer free plan limits: 10 scheduled posts per channel at a time and ~600 API requests a day; shareNow posts
don't sit in the queue, so this is fine.

Then set `status` to `published`, store the Buffer post ids and times, commit and push, and tell Ronak what is live.

## posted.json entry

```json
{"slug": "...", "pillar": "tips|trend|lab|festival", "theme": "dark|light", "headline": "...", "format": "single|carousel",
 "status": "pending|published|expired|rejected", "created": "ISO time", "published": "ISO time or null",
 "buffer_post_id": null, "buffer_reel_id": null, "buffer_linkedin_id": null, "sources": ["..."]}
```
