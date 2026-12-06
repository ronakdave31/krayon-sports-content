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

## Look (Krayon Medias brand guide, not the Krayon Sports theme)

The renderers in this folder use the Krayon Medias brand: off-white paper background `#F2F0EA`, near-black ink
`#0E0E0E` text, coral `#FF5436` kickers, soft blue and coral glows, grey `#6E6E68` meta text, the gradient dot
(blue centre, coral, violet edge) after headlines, Bricolage Grotesque for type, DM Mono for small labels,
and the black "krayon MEDIAS" logo on the last slide and end card. Never switch to the dark Krayon Sports look.
Pillar colour chips: tips blue `#2E5BFF`, trend coral `#FF5436`, lab violet `#7C3AED`, festival gold `#F5B301`.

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
  music (the reel's own synthesised beat only). Brand names may appear as plain text when they are the news.
- Never claim results, clients or numbers for Krayon Medias that Ronak has not given. No fake testimonials.
- Don't repeat a topic already in `posted.json` within 60 days.
- Stay politically and religiously neutral; festival posts are warm greetings plus a useful marketing angle.

## 1. Set up

```bash
cd medias
pip install --break-system-packages fonttools pillow >/dev/null
which rsvg-convert || (apt-get install -y librsvg2-bin >/dev/null)
```
Read `posted.json`: the last `series` number, the last 5 pillars and topics, and any `pending` entries.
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

- Carousel of 3-6 slides is the default: `hero` first, then `stat` / `bars` / `text`, last slide ends with a question.
  A single `hero` slide is fine for festival greetings.
- Spec format is documented at the top of `render.py`. Use `"sport"` for the pillar key above,
  `"tag"` = DESIGN TIP | MARKETING TIP | TREND BREAKDOWN | KRAYON LAB | FESTIVE BRIEF,
  `"series"` = `NN / THE TIP` | `NN / THE BREAKDOWN` | `NN / FREE TOOL` | `NN / FESTIVE` (NN = last + 1).
- Slug: `YYYY-MM-DD-short-topic`. Folder: `posts/<slug>/`.
- **Instagram caption**: hook (first 5 words matter) · 2-4 short lines · one question · 4-6 hashtags, always
  `#KrayonMedias`. Under 2,000 characters.
- **LinkedIn text**: rewrite for LinkedIn (not a copy): a strong first line, 3-6 short lines with the takeaway,
  a question, 3 hashtags incl. `#KrayonMedias`. Under 1,300 characters. Save as `posts/<slug>/linkedin.md`.

```bash
python3 render.py posts/<slug>/spec.json
```
Open `preview.jpg` and every slide with the Read tool. Fix any WARNING, or anything cramped, overlapping, cut off
or too empty, by editing text and re-rendering.

## 4. Reel, LinkedIn PDF and YouTube package

```bash
python3 render_kinetic.py posts/<slug>/spec.json   # reel.mp4 + reel-cover.jpg (1080x1920, original beat)
python3 render_thumbs.py posts/<slug>/spec.json    # yt-thumbnail.jpg (1280x720)
python3 -c "from PIL import Image;import glob,sys;d=sys.argv[1];f=sorted(glob.glob(d+'/slide-*.jpg'));f=[x for x in f if 'overlay' not in x];ims=[Image.open(x).convert('RGB') for x in f];ims[0].save(d+'/carousel.pdf',save_all=True,append_images=ims[1:],resolution=150)" posts/<slug>
```
Check the reel: pull 4-6 frames with ffmpeg (`-ss <t> -frames:v 1`) and look at them; ffprobe must show
h264 + aac, 1080x1920, 30 fps, 5-90 s.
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

## 6. Publish (only after Ronak's reply, at today's peak time)

Find the accounts with Windsor.ai `get_connectors`: connector `instagram`, the account named `krayon_medias`
(NOT `krayon_sports`, id 17841463737212811); connector `linkedin_organic`, the Krayon Medias company page.
If an account is missing, do not publish there: send Ronak the files and text to post by hand and say which
connection is missing.

Instagram (`execute_action`, connector `instagram`, the krayon_medias account id):
- 1 slide: `create_image_post` `{"image_url", "caption"}`; 2-10 slides: `create_carousel_post` `{"image_urls", "caption"}`
- Reel: `create_video_post` `{"video_url", "cover_url", "caption", "share_to_feed": false}`
  (if the raw.githubusercontent.com video link is rejected, retry once with
  `https://cdn.jsdelivr.net/gh/ronakdave31/krayon-sports-content@<sha>/medias/posts/<slug>/reel.mp4`)
- "Application request limit reached": the post may have gone through. List media for `last_1dT` with `get_data`
  and look for a new post after your first attempt before retrying. If unclear, do not retry; tell Ronak.

LinkedIn (`execute_action`, connector `linkedin_organic`):
- Carousel: `create_document_post` `{"document_url": <sha URL of carousel.pdf>, "title": <short title>, "commentary": <linkedin.md text>}`
  (if it says still processing, call again later with the returned `document_urn`)
- Single slide: `create_image_post` `{"image_url", "commentary"}`

Then set `status` to `published`, store media ids and times, commit and push, and tell Ronak what is live.

## posted.json entry

```json
{"slug": "...", "series": 1, "pillar": "tips|trend|lab|festival", "headline": "...", "format": "single|carousel",
 "status": "pending|published|expired|rejected", "created": "ISO time", "published": "ISO time or null",
 "instagram_media_id": null, "reel_media_id": null, "linkedin_urn": null, "sources": ["..."]}
```
