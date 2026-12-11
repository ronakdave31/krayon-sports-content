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

Match the live grid at instagram.com/krayon_medias. Use ONLY `render_agency.py` (posts) and
`render_agency_motion.py` (reel, the motion-graphics format). Never use the old text-animation
`render_agency_reel.py`, and never the Krayon Sports renderers, news ticker, progress bar or music.

- Background near-black `#0E0E0E` or paper `#F2F0EA`. Alternate dark and light between posts so the grid
  reads as a pattern; inside a carousel, mixing both is fine.
- Tiny DM Mono eyebrow top-left (e.g. FIRST PRINCIPLE, THE DIFFERENCE, CLIENT SAYS, TRANSLATED, FREE TOOL),
  thin concentric arcs in the top-right corner.
- Big two-colour headline: `line1` in ink/paper, `line2` in coral, blue or violet. Short and punchy, like
  "Nobody reads. / Everybody looks." or "Your logo is not your / brand."
- One short body line, then ONE visual idea: bullets, steps, chat (client POV), compare, stat, swatches, receipt.
- `krayon.` logo bottom-left, krayonmedias.com bottom-right. No emoji inside slides (the fonts can't draw them);
  emoji are fine in captions.
- Reels: **motion graphics, not just text animation** (Ronak, 2026-12-11: "keep this format for all schedules").
  `render_agency_motion.py` turns each slide into a visual scene drawn in code: chat -> a phone with typing dots
  and messages popping in; compare -> two cards sliding in (before/myth pairs get crossed out and ticked);
  bullets -> checklist cards that tick; steps -> a timeline; stat -> a count-up; the last slide (no visual) ->
  a cursor tapping a krayonmedias.com button. A crayon-stroke wipe joins scenes and it ends on an animated
  krayon end card. Give **every slide an `"art"` sticker** that fits the post: plate, phone, camera, chart,
  bulb, megaphone, house, cart, laptop or box (e.g. plate for restaurants, house for real estate, chart for
  performance marketing, box for FMCG packaging, laptop for websites/SaaS, megaphone for social/influencer).
  Music: the **original music bed** composed in code by `agency_music.py` (Ronak, 2026-12-07). Never licensed or
  trending tracks: they get muted or flagged when uploaded through the API.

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

- **Reels use the motion-graphics format** (Ronak, 2026-12-11): always `render_agency_motion.py`, never the old
  `render_agency_reel.py`, even if an older scheduled task prompt names it: this decision is newer.
- **Reels HAVE music** (Ronak, 2026-12-08: "also add music sound in reels"). Always render the reel WITH the original
  `agency_music.py` bed (`render_agency_motion.py` without `--silent`), even if the scheduled task prompt says reels are
  silent or "never add music": this decision is newer. Still never licensed or trending tracks.
- **No YouTube package** (Ronak, 2026-12-08): no yt-thumbnail.jpg, no youtube.md, no "For YouTube" section, even if
  the scheduled task prompt asks for one.
- **Preview first, always** (Ronak, 2026-12-06). Never publish anything until Ronak replies in this run.
  He can reply **yes** (publish everything), **instagram only**, **linkedin only**, **post only**, **reel only**,
  or ask for changes. No reply = nothing is published; the post stays `pending`.
- Writing rules: never a comma before "and", never long dashes (use a normal hyphen or rewrite).
  British spelling (colour, organise). Plain, confident, friendly; no hype words like "game-changer".
- Every post needs a **concept**: one short paragraph on the creative idea behind the design.
- Facts, figures and trend claims only from pages you actually opened, at least 2 independent sources for any
  number you print. Label estimates as "est." and name the source in the caption.
- No other brands' logos, no screenshots of other people's work, no photos of real people, no licensed or trending
  music (only the original `agency_music.py` bed). Brand names may appear as plain text when they are the news.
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
Read `posted.json`: the last pillars, services, sectors, topics and themes, and any `pending` entries.
A `pending` entry from an earlier day is stale: set it to `expired`, never publish it.

## 2. Pick the pillar and the topic: focus on OUR SERVICES and the SECTORS we serve

Ronak (2026-12-06): every Krayon Medias post should sell what Krayon does, through ideas. Each post is about
one of our services, one of our sectors, or a service applied to a sector. Clients should finish the post
thinking "this agency gets my business".

**Services** (rotate; link the page in the caption):
branding (krayonmedias.com/branding) · graphic design (/graphic-design) · website design and development
(/website-design) · photography, handled end to end, not an in-house studio (/photography) · content creation
(/content-creation) · social media marketing (/social-media) · influencer marketing (/influencer-marketing) ·
performance marketing (/performance-marketing) · digital strategy consulting (/digital-strategy)

**Sectors** (rotate; link the sector page):
banking & finance (/branding-for-banking-finance) · FMCG (/packaging-design-fmcg) · real estate & property
(/branding-for-real-estate) · hospitality (/branding-for-hospitality) · food & restaurants (/branding-for-restaurants) ·
beauty & personal care (/branding-for-beauty-personal-care) · healthcare (/branding-for-healthcare) · education & edtech
(/branding-for-education) · technology & SaaS (/branding-for-technology-saas) · legal & professional services
(/branding-for-legal-professional) · customer services (/branding-for-customer-services) · telecom & media
(/branding-for-telecom-media) · manufacturing (/branding-for-manufacturing) · automotive & mobility (/branding-for-automotive) ·
architecture & interiors (/branding-for-architecture-interiors) · home & living (/branding-for-home-living) ·
fashion & jewellery (/branding-for-jewellery) · lifestyle & retail (/branding-for-lifestyle-retail) · travel & tourism
(/branding-for-travel-tourism) · fitness & sports (/branding-for-fitness-sports) · D2C & e-commerce
(/branding-for-d2c-ecommerce) · renewable energy & clean tech (/branding-for-renewable-energy)

Pillar by weekday (IST), unless the festival override applies:

| Day | Pillar (`pillar` key) | What it is |
|---|---|---|
| Mon | `service` | Service spotlight: one service, the problem it solves, what good looks like |
| Tue | `sector` | Sector playbook: what one sector gets wrong or right in branding/marketing, and the fix |
| Wed | `combo` | Service x sector: e.g. packaging for FMCG, reels for restaurants, websites for real estate |
| Thu | `service` | A different service: client POV, myth vs truth or before/after thinking |
| Fri | `sector` | A different sector playbook |
| Sat | `festival` if one is within 3 days, else `combo` | Festival idea tied to a sector or service |
| Sun | `service` | First principle about one service ("Your logo is not your brand.") |

Rotation: read `posted.json` and pick the service and the sector used least recently (store `service` and
`sector` on every entry). Never repeat the same service two posts in a row or a sector within 2 weeks.

**Festival override (any day):** if a major Indian festival or big marketing day is today or tomorrow, make a
`festival` post, and tie it to a sector or service (e.g. Diwali packaging for FMCG, Christmas menus for restaurants).
Check the date on 2 sources (e.g. https://krayonmedias.com/indian-festival-calendar-2027 plus a calendar site).

Topic rules:
- Speak to founders and marketing heads in that sector, in their language, about their real problems.
- Show expertise through an idea (first principle, client translated, before/after, checklist, myth vs truth),
  never a plain list of what we offer. Selling is one line at the end: what Krayon does for that need.
- Facts or numbers about a sector only from 2 pages you opened; otherwise make it a principle, not a statistic.
- Never invent client results, client names or case studies. Real client work only if Ronak has listed it.
- Caption ends with a soft CTA: the relevant page (Instagram: "link in bio", LinkedIn: the full URL) and
  "DM us" / hello@krayonmedias.com.
- Krayon Lab tools and trends can appear only inside a service or sector post (e.g. a trend lesson for retail brands).

## 3. Shape the post

- 3-6 slides is the default (cover, 1-4 idea slides, last slide asks a question or gives the takeaway).
  A single slide is fine for a first-principle post or a festival greeting.
- Spec format is documented at the top of `render_agency.py`. Set `"pillar"` (service|sector|combo|festival) plus `"service"` and `"sector"` keys and
  `"theme"` (dark|light, opposite of the last post in posted.json). Add an `"art"` key to every slide for the reel
  (see the look section; the slides ignore it).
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

## 4. Reel and LinkedIn PDF (YouTube package DISCONTINUED)

```bash
python3 render_agency_motion.py posts/<slug>/spec.json --frames 3,9,15     # quick stills: reel-frame-<t>.jpg (delete after checking)
python3 render_agency_motion.py posts/<slug>/spec.json    # reel.mp4 + reel-cover.jpg (1080x1920, motion graphics, original music, ~1 min)
python3 -c "from PIL import Image;import glob,sys;d=sys.argv[1];f=sorted(glob.glob(d+'/slide-*.jpg'));ims=[Image.open(x).convert('RGB') for x in f];ims[0].save(d+'/carousel.pdf',save_all=True,append_images=ims[1:],resolution=150)" posts/<slug>
```
Check the reel: pull 6-8 frames with ffmpeg (`-ss <t> -frames:v 1`), including one at the end of each scene, and look
at them: nothing overlapping, text readable, compare cards crossed out only when the first label is Before/Myth;
ffprobe must show h264 + aac (the music bed, mean volume around -20 dB), 1080x1920, 30 fps, 5-90 s.
Delete any reel-frame-*.jpg stills before committing.
**YouTube package: DISCONTINUED (Ronak, 2026-12-08: "stop sharing youtube package").** Do NOT render yt-thumbnail.jpg,
do NOT write youtube.md and do NOT send a "For YouTube" section, even if the scheduled task prompt asks for one.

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
{"slug": "...", "pillar": "service|sector|combo|festival", "service": "...", "sector": "...", "theme": "dark|light", "headline": "...", "format": "single|carousel",
 "status": "pending|published|expired|rejected", "created": "ISO time", "published": "ISO time or null",
 "buffer_post_id": null, "buffer_reel_id": null, "buffer_linkedin_id": null, "sources": ["..."]}
```
