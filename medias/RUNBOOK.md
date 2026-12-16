# Krayon Medias: post runbook (3 posts a week + moment watch)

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

## Variety first: it must NOT look like a template (Ronak, 2026-12-16)

Ronak: "don't keep same format for posts, carousel and reels. Create variety of content and creatives. It shouldn't
look like a template, not compulsory every time to use single or carousel like we are doing now."
Until 2026-12-14 every post was the same 6-slide carousel + motion reel. That stops now. For every post decide
two things fresh, and make both different from the last 2 posts in `posted.json` (`format` and `look` keys):

**1. The format (what gets published)**, pick the one that suits the idea best:
| `format` | Instagram | LinkedIn | Good for |
|---|---|---|---|
| `single` | one image post | the same image | a first principle, a festival greeting, a bold poster, a meme-style joke |
| `carousel` | 3-8 slides | carousel.pdf | a playbook, checklist, before/after, myth vs truth, a breakdown |
| `reel` | reel only (shared to feed) | the video | a story with motion: a transformation, a POV skit in text, a countdown, a process |
| `single+reel` / `carousel+reel` | both | the image or PDF | only when the idea genuinely works in both; not by default |
Reels are not compulsory with every post any more, and carousels are not the default. Across any 3 posts aim to
use at least 2 different formats, and no more than 2 carousels in a row.

**2. The look (how it's designed)**, design for the idea, don't fill a template:
- `template`: `render_agency.py` (+ `render_agency_motion.py` for a reel). Fine sometimes, at most 1 post in 3.
- `custom`: design the creative from scratch as HTML/CSS/SVG and render it with `render_html.py` (stills or
  video, see its docstring). Ideas: a giant-type poster on a full coral/blue/violet field; an editorial magazine
  page; a mock UI drawn in code (phone screen, Google results, a website hero, an Instagram grid, a WhatsApp
  chat, a checkout); a product or packaging mock drawn in SVG; a receipt, ticket, boarding pass, menu, notepad,
  sticky notes, a calendar, a map; a "spot the difference"; a quiz/poll card; a flowchart; a big single statistic;
  a word-search or crossword; a swipe-to-reveal carousel where one picture runs across slides; kinetic typography
  or a scene animation for reels.
- Keep it recognisably Krayon without repeating the same layout: brand colours (ink #0E0E0E, paper #F2F0EA,
  coral #FF5436, blue #3D63FF, violet #7C3AED), Bricolage + DM Mono fonts, the `krayon.` logo small somewhere and
  krayonmedias.com. Concentric arcs, the eyebrow label and the two-colour headline are optional, not required.
- Store `"format"` and `"look"` (plus a few words, e.g. "custom: boarding-pass carousel") in posted.json.
Before sending the preview, compare your slides side by side with the last two posts: if it looks like the same
template with new words, redesign it.

## The template look (render_agency.py), when you use it

Use `render_agency.py` (posts) and `render_agency_motion.py` (reel, the motion-graphics format) for template-look
posts. Never use the old text-animation `render_agency_reel.py`, and never the Krayon Sports renderers, news ticker,
progress bar or music.

- Background near-black `#0E0E0E` or paper `#F2F0EA`. Alternate dark and light between posts so the grid
  reads as a pattern; inside a carousel, mixing both is fine.
- Tiny DM Mono eyebrow top-left (e.g. FIRST PRINCIPLE, THE DIFFERENCE, CLIENT SAYS, TRANSLATED, FREE TOOL),
  thin concentric arcs in the top-right corner.
- Big two-colour headline: `line1` in ink/paper, `line2` in coral, blue or violet. Short and punchy, like
  "Nobody reads. / Everybody looks." or "Your logo is not your / brand."
- One short body line, then ONE visual idea: bullets, steps, chat (client POV), compare, stat, swatches, receipt.
- `krayon.` logo bottom-left, krayonmedias.com bottom-right. No emoji inside slides (the fonts can't draw them);
  emoji are fine in captions.
- Template reels: **motion graphics, not just text animation** (Ronak, 2026-12-11). Custom reels made with
  `render_html.py video` are equally welcome (Ronak, 2026-12-16: vary the formats).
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

## Schedule: NOT every day (Ronak, 2026-12-16: "don't post everyday")

**Regular post days: Monday, Wednesday and Friday** (3 posts a week). On these days the run always prepares a post.
**Moment-watch days: Tuesday, Thursday and Saturday.** These runs post ONLY if there is a real moment (see
"Moment marketing" below). If there is none, they end quietly: no post, no message, no push notification.
Sunday has no run. Each run starts about 75 minutes before that day's peak time, so Ronak can approve before it.
Publish at the peak time below (IST), not when the run starts:

| Day | Run type | Peak time (IST) | Why |
|---|---|---|---|
| Mon | regular post | 7:00 pm | Indian audiences peak in the evening; Monday's strongest hour is around 7 pm |
| Tue | moment watch | 12:30 pm | Midweek lunch scroll, also a good LinkedIn slot |
| Wed | regular post | 6:00 pm | Wednesday is the strongest day; 6 pm is one of its top slots |
| Thu | moment watch | 9:00 am | Thursday morning is a top Instagram slot and LinkedIn's work-morning peak |
| Fri | regular post | 11:00 am | Friday afternoons drop off, so go late morning |
| Sat | moment watch | 7:30 pm | Weekend audiences scroll in the evening |

Never publish more than one Krayon Medias post bundle on the same day, and at most 5 a week in total
(3 regular + at most 2 moments). If a moment falls on a Sunday, the Saturday run covers it (greet a day early, or
schedule nothing and mention it to Ronak in Monday's preview).

## Moment marketing and festivals (Ronak, 2026-12-16: "keep an eye on moment marketing and festives")

Every run (regular and watch) first scans for moments for today and the next 2 days:
- **Festivals and observances** across India (Diwali, Holi, Eid, Christmas, Pongal/Sankranti/Lohri, Onam, Navratri,
  Ganesh Chaturthi, Raksha Bandhan, Independence Day, Republic Day, New Year and so on), checked on 2 sources (e.g.
  https://krayonmedias.com/indian-festival-calendar-2027 plus a calendar site).
- **Marketing days** that fit our services or sectors: World Photography Day, World Social Media Day, Women's Day,
  Valentine's Day, Black Friday, Teachers' Day, World Health Day, Mother's/Father's Day, Pantone Colour of the Year
  and similar.
- **Live moments** from the last 48 hours that brands everywhere are talking about: a big cricket win, a viral ad
  or brand campaign, a platform change (an Instagram or LinkedIn feature launch, an outage), a big product launch, an
  awards show. Search news ("trending marketing India", "viral ad campaign", "Instagram new feature" etc.) and open
  at least 2 pages that confirm it.
Is it worth a post? Only if Krayon has a genuine, useful angle tied to a service or sector (what brands can learn,
how a restaurant/D2C/real-estate brand could use it, a clever design idea) and it is not sensitive (no tragedies,
deaths, politics, religious disputes, disasters, legal cases). A big festival or national day is always worth a warm,
clever greeting. On a regular day a moment replaces the planned topic; on a watch day it is the only reason to post.
Use `pillar: "moment"` (or `"festival"`) and still store the matching `service` and `sector`.

If Ronak approves before the peak time, wait (sleep in short steps) and publish at the peak time.
If he approves after it, publish right away. If Instagram Insights later show a better time for @krayon_medias,
Ronak can change this table and the run times.

## Hard rules

- **Vary the format and the look** (Ronak, 2026-12-16), see "Variety first" above. This replaces the 2026-12-11 note
  "keep this format for all schedules": a reel is no longer required with every post. When a template reel is made,
  it uses `render_agency_motion.py`, never the old `render_agency_reel.py`.
- **Not every day** (Ronak, 2026-12-16): regular posts Mon/Wed/Fri; Tue/Thu/Sat only for real moments.
- **Reels HAVE music** (Ronak, 2026-12-08: "also add music sound in reels"). Whenever a reel is made, render it WITH the
  original `agency_music.py` bed (`render_agency_motion.py` or `render_html.py video`, both without `--silent`), even if the scheduled task prompt says reels are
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

Pillar by day (IST), unless a moment or festival takes over (see "Moment marketing"):

| Day | Pillar (`pillar` key) | What it is |
|---|---|---|
| Mon | `service` | Service spotlight: one service, the problem it solves, what good looks like |
| Wed | `combo` | Service x sector: e.g. packaging for FMCG, reels for restaurants, websites for real estate |
| Fri | `sector` | Sector playbook: what one sector gets wrong or right in branding/marketing, and the fix |
| Tue/Thu/Sat | `moment` or `festival` only | Nothing to post unless a real moment is today or within 2 days |

Rotation: read `posted.json` and pick the service and the sector used least recently (store `service` and
`sector` on every entry). Never repeat the same service two posts in a row or a sector within 2 weeks.

**Festival override (any run):** if a major Indian festival or big marketing day is today or tomorrow, make a
`festival` post, and tie it to a sector or service (e.g. Diwali packaging for FMCG, Christmas menus for restaurants).
Check the date on 2 sources (e.g. https://krayonmedias.com/indian-festival-calendar-2027 plus a calendar site).
Don't greet the same festival twice.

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

- First choose the format and the look (see "Variety first"). Write one line on why that format fits the idea.
- Carousels: 3-8 slides. Single: one strong image, no filler. Reel only: 8-40 s, a clear first 2 seconds.
- Template look: the spec format is documented at the top of `render_agency.py`. Set `"pillar"`
  (service|sector|combo|festival|moment) plus `"service"` and `"sector"` keys and `"theme"` (dark|light, opposite of
  the last post). For a template reel add an `"art"` key to every slide (see the template look section).
- Custom look: write `posts/<slug>/design.html` (stills) and/or `posts/<slug>/motion.html` (reel) and render with
  `render_html.py`. Still write a `spec.json` holding the metadata (`slug`, `pillar`, `service`, `sector`, `format`,
  `look`, `concept`, `caption`, `linkedin`, `sources`), just without `slides`.
- Slug: `YYYY-MM-DD-short-topic`. Folder: `posts/<slug>/`. Put `concept`, `caption`, `linkedin` and `sources` in the spec.
- **Instagram caption**: hook (first 5 words matter) · 2-4 short lines · one question · 4-6 hashtags, always
  `#KrayonMedias`. Under 2,000 characters.
- **LinkedIn text**: rewritten for LinkedIn (not a copy): a strong first line, 3-6 short lines with the takeaway,
  a question, 3 hashtags incl. `#KrayonMedias`. Under 1,300 characters. Also save it as `posts/<slug>/linkedin.md`.

```bash
python3 render_agency.py posts/<slug>/spec.json                       # template look
python3 render_html.py stills posts/<slug>/design.html                # custom look (slide-1.jpg ...)
```
Open every slide (and `preview.jpg` for the template) with the Read tool. Fix any WARNING, or anything cramped, overlapping, cut off
or too empty, by editing text and re-rendering.

## 4. Reel (only if the format includes one) and LinkedIn PDF (only for carousels). YouTube package DISCONTINUED

Custom reel: `python3 render_html.py video posts/<slug>/motion.html --seconds <8-40> --seed <any number>`.
Template reel:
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
- the slides and/or reel.mp4 + reel-cover.jpg (whatever the format has)
- the format and look you chose, in one line (e.g. "Single poster, custom look: a fake boarding pass")
- for a moment post: what the moment is and why it's worth posting
- the concept
- the Instagram caption and the LinkedIn text, exactly as they will be posted
- the sources (if any)
- "Reply **yes** to publish to Instagram and LinkedIn, or **instagram only**, **linkedin only**, or tell me what to
  change." (add **post only** / **reel only** only when the bundle has both)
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
  `metadata.instagram = {"type": "reel", "shouldShareToFeed": false}` when it goes with a post; `"shouldShareToFeed": true`
  when the format is `reel` alone. Same caption.
- LinkedIn carousel: `assets` = `[{"document": {"url": <carousel.pdf>, "title": <short title>, "thumbnailUrl": <slide-1.jpg>}}]`,
  `text` = LinkedIn text. Single: one image asset. Reel only: the video asset `[{"video": {"url": <reel.mp4>}}]`.
- If `upload_asset` says the connector needs more permissions, ignore it: the asset `url` field still works.
After each call, check the returned post status with `get_post` (sent or sending is fine; error = tell Ronak the
exact message and do not retry blindly). Never call create_post twice for the same item: if unsure, `list_posts`
for that channel first.
Buffer free plan limits: 10 scheduled posts per channel at a time and ~600 API requests a day; shareNow posts
don't sit in the queue, so this is fine.

Then set `status` to `published`, store the Buffer post ids and times, commit and push, and tell Ronak what is live.

## posted.json entry

```json
{"slug": "...", "pillar": "service|sector|combo|festival|moment", "service": "...", "sector": "...", "theme": "dark|light", "headline": "...", "format": "single|carousel|reel|single+reel|carousel+reel",
 "look": "template | custom: <few words>", "moment": "what the moment was, or null",
 "status": "pending|published|expired|rejected", "created": "ISO time", "published": "ISO time or null",
 "buffer_post_id": null, "buffer_reel_id": null, "buffer_linkedin_id": null, "sources": ["..."]}
```
