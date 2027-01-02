---
name: daily-carousels
description: Make Ali's daily Instagram / TikTok posts for @build_andlift - five a day, one per slot (free open source tools, one trade with one Google problem, Claude at work or Google news, a carousel where every slide moves, one single picture with the whole pack inside). Find what is going viral today on TikTok and Instagram with Monid, do the steps ourselves in the real tools, and rebuild it as slides that show where to click, what to type and what you see next, checked, with a caption. Use when he says "carousel", "slideshow", "animated carousel", "gif carousel", "single picture post", "cheat sheet", "infographic", "today's carousels", "daily carousels", or pastes a post to recreate as slides. Never made from his own videos.
---

# Daily carousels

Five finished posts a day: slides as JPGs (slot 4: short clips that loop) and a caption, ready to post. Ali posts them. Never publish, schedule or
message from his accounts without a clear yes in chat for that exact post.

## The five slots (Ali, 25 Dec 2026: "i think we dont have this structure"; 2 Jan 2027: "can you add 2 more")

One of each, every day. `daily.py` picks them, and `check` holds each slot to its own rules.

| Slot | Lane | For | Shape | Why |
|---|---|---|---|---|
| 1 | `tools` | tech people, engineers, designers | "6 free apps that do the job of paid ones" | brings views |
| 2 | `trade` | business owners | "If I owned a clothing shop, I'd get found on Google like this." Tomorrow a salon, then a dentist | brings customers |
| 3 | `work` | designers, marketers | "4 jobs a clothing brand can give to Claude today", or "Google just finished an update. Check these 4 things" | brings the people who pay |
| 4 | `motion` | everyone | every slide moves: "Close PowerPoint. 7 Claude prompts make slides that move." | stops the thumb |
| 5 | `single` | everyone | one picture with the whole pack inside: "Google like a detective. 27 things to type." | gets saved and sent |

- **Slot 1.** At least 4 tools, open source only (read the licence on GitHub, write it in `tools`), each one opened and used today. **At least one is
  ours and the last slide is ours**, and we say so ("We made this one"): yummyseo.com, yummyorange.com, velodive.com, github.com/furqan4545. One or two
  slides per tool: name, what it does and which paid plan it stands in for, link, clicks, result. No paid tools, no affiliate links.
- **Slot 2.** `daily.py start` names the trade of the day (11 of them, `kit/businesses.json`). The cover names the trade and never says SEO. Every example,
  word and question comes from that trade: what do its customers ask on the phone?
- **Slot 3.** Claude: `kit/claude.py` runs each prompt for real and photographs the prompt and the answer. Never edit an answer; when Claude added something
  that is not true, say so on the slide, that is the best lesson in it. Google news: only what Google's own page says that morning. News from the last
  7 days goes first (`"first": true` when you add it).

- **Slots 4 and 5** start from a post that went viral, never from a topic out of the air (Ali: "make sure 4th and 5th should also come from viral search ... across Tiktok and IG ... not randomly").
  `daily.py add` refuses a source that the search did not find, or that is too small (50,000 views, or 10 times the followers, or 5 times the likes that account usually gets).
  Google and Mac topics get a small push in the ranking, and slots 4 and 5 stay away from a theme another slot already has that day.

The examples to copy are in `examples/`, one per slot, each with its `capture.py` (the pictures or films), `write.py` (the slides), `caption.txt` and `contact.jpg`: `visual-tools` (slot 1), `trade-page` (2),
`claude-for-a-brand` (3), `slides-that-move` (4), `google-detective` (5). Copy one into `downloads/carousels/<today>/<n>-<name>/` before you run it, it finds the kit from there.

## The look of slots 1 to 3 (approved 25 Dec 2026)

First he said: "you are cropping the tool too much and just so much text, but less visual.. show visully the tool steps instead of writing so much and cropping
picture too much.. the explainer style break donw is perfect but can we make it more visually beauitful". Then, about this look: "omg i love this. awesome, save this".
**Every slideshow uses it. Don't change it without asking him.**

- **One big, whole app window per slide.** Never a strip of a screen: at least 80% of the picture stays. The link is in the window's own address bar.
- **The steps are tags on the screen itself**, on the exact spot: blue = type or paste, red = click, green = you get, black = check this. 2 to 6 words each, at most 4,
  counting 1, 2, 3 from top to bottom. The pointer sits on what you click.
- **A magnifier for the one small thing that matters** ("Status: 200", "94 cm"). Only whole words inside it.
- **At most 32 words on a slide** (names, tags and lines together, not the prompt). What does not fit goes into the caption.
- Head: the real icon if there is one, a red badge, the name big, one short line. A tool that replaces a paid one: its price crossed out, then **Free** on yellow.
- Paper on top, one soft colour per slide at the bottom, red cover title with one yellow line, real windows under it.

| Shape | When | Big window | Photograph it at |
|---|---|---|---|
| One window | all steps fit on one screen | `y` 318 to 385 | 800x740 (WordPress), 720x620 (web), 640x592 for big words |
| Two windows | a "before" and an "after" | small one top right, big one `y` 498 to 560 | small 620x500 or 800x650, big 960x690, 800x580 or 760x506 |
| Before and after | an app or page that got better | two windows side by side at the same moment, `pair(...)` with `side=True`, a prompt card above, `y` 470 to 516 | 360x584 at 4x |
| Prompt | Claude | the prompt on a card, the answer in a window under it, `y` 496 to 520 | 720x490 |

An answer in words is shown where it is used, on the made-up shop's own page (`3-claude-for-a-brand/capture.py`), word for word. We don't draw a fake Claude window.
Text that the viewer must read is at least 34 px on the slide; the app's own small text is fine when a tag or a magnifier says it.

## Slot 4: every slide moves (approved 2 Jan 2027: "Yes I love them")

**Every moving carousel uses this look. Don't change it without asking him.**

Ali: "one with gif format, like the animated pictures on every slide with white tech background white or half white texture brand". His examples:
[55 things to install](https://www.instagram.com/p/DhoWYS6ADrL/), [Claude Brand Videos](https://www.instagram.com/p/Dg3bPITgAS6/), [18 prompts for Nano Banana](https://www.instagram.com/p/DguXdVaCEie/).
Example to copy: `examples/slides-that-move/` (`prompts.json`, `answers/`, `capture.py`, `write.py`, `contact.jpg`, and `motion.jpg` with six moments of every slide).

- Instagram takes no GIF files. Every slide is a silent clip of 6 to 11 seconds that loops: 01.mp4, 02.mp4 ... TikTok slideshows take pictures only, so slot 4 is for Instagram.
- **The look:** white tech paper (`assets/grid.jpg`, his own paper bleached, with a fine grid), black title with the key words in red, the words to paste on a white card, one big
  window that moves, the topic's icon pale in the corner. The little barbell at the bottom gets one more plate on every slide: build and lift. Don't restyle it.
- **The cover** (`wall`) plays all the films at once in a grid. 5 to 12 slides in all, the last one ends with the follow line.
- **Only one thing moves:** the window. Title and card stand still. The words to paste are typed in one quick burst, then the pointer sends them, then the real result plays.
  Something new at least every 2 seconds, and the first picture is the finished slide, so the post looks complete in the profile grid. `motion.py` does and checks all this.
- **The film is real.** `kit/record.py` films a real page with its clock stopped, one picture after the other: `Film.page` for a page that moves by itself (an answer from Claude),
  `Film.clip` for a page you use (it types, clicks, scrolls and marks a spot). Never draw a fake screen. Google's results page shows a robot check to scripts: never film it, never click the check.
- **Good prompts** (learned on the first one): one slide per prompt, at most 55 words, [square brackets] round the words people change. Say "very big text", name the background colour,
  say "in two seconds", add "nothing overlaps". Run two wordings at once with `Claude.ask_all`, film both, keep the better one. Change the prompt, never the answer.
- `write.py` with `wall` and `loop` (`kit/slides.py`). `motion.py FOLDER --look` shows the layout in 2 seconds, `motion.py FOLDER` renders everything in about 20.
  Then look at `motion.jpg` (six moments of every slide) and at `contact.jpg`: is every word readable on a phone, is nothing covered, does every slide really move?

## Slot 5: one picture, the whole pack inside (approved 2 Jan 2027: "Yes I love them")

**Every single picture uses this look. Don't change it without asking him.**

Ali: "5th carousel should be single picture with detail pack inside it". His examples: [the 30 fastest-growing skills](https://www.instagram.com/p/Dhpun8avXmH/) (a ranking),
[the Claude Skills Book](https://www.instagram.com/p/Dhjf1nFiBLs/) (a list in a frame people know), [Simple GEO hack](https://www.instagram.com/p/DhVRUZAmqRD/) (do this, get that).
Example to copy: `examples/google-detective/` (`write.py`, `contact.jpg`).

- Three shapes in `pack.py`: `pack` (20 to 36 short lines in two columns), `rank` (10 to 30 rows with bars and icons), `screens` (two real screens under each other, about 1280x520 each).
  Not the same shape two days in a row when the topic allows it.
- **One big real object that says the title**, cut out, coming in from a corner: the brass magnifier for a search topic (`hero="magnifier"`, with a `box`, it really enlarges the words under it).
  For anything else render a free 3D model in 10 seconds with `kit/object.py` (about 220 models in `~/Movies/film3d-assets/glb`, more with film3d's `assets.py find`). Never a stranger's face.
- Title: 2 short lines, a line he would say out loud, readable in the 130 px picture on `contact.jpg`. The number in the title is the number of lines, the script counts.
- Every line is checked that day on the maker's own page and noted in `facts`. At most six simple words say what it does. Words people change are blue, in [square brackets].
- The black bar names the source and the date, and says "Follow @build_andlift". The caption ends with the follow line.

## Rule number one: guide the eyes (25 Dec 2026)

"What is this slide? Is it a tool or what? Where to type? Where is the link? What I need to input, what's the output... we need to
guide the eyes, so that they don't get lost, highlight what is important, where to click, what is step 1, what is step 2."

Every slide after the cover answers, from top to bottom, with nothing to work out:

1. **What is this?** A red badge (`Tool 4 of 6`, `Step 3`), the tool's real name as the title, one line on what it does.
2. **Where is it?** The link in the window's address bar, or on a chip beside the badge.
3. **What do I do, in what order?** Numbered tags: **blue = you type or paste, red = you click, green = you get**, black = check it.
4. **Where exactly?** The tag sits on the exact spot, with a box round it in the same colour.

At most 4 tags and 2 windows on a slide; more means a second slide with the same badge.
A tag never covers a word that matters: put it in the empty end of the field or beside the line (`at`). If the tool gives them something (code, a file), the next slide shows where to put it.

## His rules (24 Dec 2026, after he rejected the first three)

"You didn't teach anything. You didn't tell how. If we are making slideshow, we need to teach how: click here, do this, do that."

1. **Every slide after the cover is a step.** It says where to go, what to click and what to type, and the picture shows that
   exact screen with a pointer or a ring on the spot. A beginner can finish the job with only the slides. A screenshot
   with a sentence under it is not a step.
2. **Never use his own videos, reels, slideshows or their screenshots.** The source is always someone else's viral post.
   **Never promote other people's tools** (25 Dec 2026: "we dont promote other people shit or if we do, we need to be very smart"). Slots 2 and 3: no tool lists,
   no carousel built round someone's product. Slot 1 is the one place for other people's tools, and only free open source ones, with ours in the list and ours last. Steps use what the viewer already has: Google, the browser, their own site. If a tool really must be shown, the last
   slide turns it round: "Don't want to use all these tools? Use yummyseo.com." Check what YummySEO does on the live site first,
   and only claim that.
3. **Search with Monid** (he calls it "Monet API"), every day, one search per slot.
4. **Do the steps yourself first**, start to finish, on one small neutral example (a dog grooming shop), and photograph each click.
   If a step can't be done by a beginner, it can't be on a slide. Tools with no login come first.
5. **Be fast.** Send the first finished carousel, then make the next one.

Rebuild it, never repost it: keep the topic, the promise and the step order. New words, new screens, new example. Instagram stops
recommending accounts that mostly post other people's carousels, and credit does not fix it
([rule, 30 Apr 2026](https://creators.instagram.com/blog/rewarding-original-creators-on-instagram)). Leave out any trick that
breaks Google's rules (hidden text). Credit the person in the caption.

## The daily run (every morning, nobody at the keyboard)

Ali, 24 Dec 2026: "Use monit to do the research we need to do research every single day what's going viral." 25 Dec 2026: "convert this into an autonomous system so we can generate 3 carousels on different topics every day". Five since 2 Jan 2027. A scheduled task
starts it. It makes, checks and sends. **It never posts**, never asks a question, never signs in, never tops up, never commits.

`PY=~/.local/share/onetake/.venv/bin/python; D=.agents/skills/daily-carousels/scripts/daily.py`

1. **Research, every day, on TikTok and Instagram.** `$PY $D look` prints today's searches (other words each day) and the news. Start them all at once with `wait: 0`:
   five TikTok slideshow searches, one per slot, one Instagram hashtag, and four Instagram accounts that post viral pictures and carousels (free). About $0.02 a day together, never above $0.05.
   Read each one with `monid_get_run {runId, wait: 45, outputDelivery: "link"}`, never the full output in the chat, then `viral.py pull` and `viral.py ideas 15 LANE` for tools, trade, work,
   motion and single. `heat` is how viral a post was: views, views against the account's followers, or on Instagram its likes against what that account usually gets ("36x its usual"), saves, how new.
   `viral.py sheet ID` shows its slides (for an Instagram account only the first one; the others: litescrape `/instagram/post`, $0.00015). Anything over about 7 that we can really do goes into the queue with
   `daily.py add`: the hottest topic of each lane is made first. Reels are never an idea. Wallet empty? Don't top up, use the saved posts and tell Ali.
2. `$PY $D start` prints today's five, one per slot, their folders, the source post, the steps and the cover lines already used.
   Run it again after a stop: it carries on with the same five. A link in `downloads/carousels/inbox.txt` goes first: add it with
   `daily.py add`, then take the link out of the inbox.
3. For each topic, one after the other, start to finish:
   - **Know it first.** Read the source caption (`viral.py ideas`, or its link). Check every claim about Google in Google's own
     documentation. A step that is out of date or that you could not do yourself is cut.
   - **Do it and photograph it.** Write a short `capture.py` in the topic's folder with `kit/shots.py` (its first lines show how):
     a made-up business site, a throwaway WordPress, or any public page (`Shots(folder)` with a full address). `day_business(DATE)` is the trade of the day.
     For Claude use `kit/claude.py`. No answer from a tool with no sign-in? Take another tool.
     Photograph the whole window at the sizes in "The look". Start with one shot of every screen you need and look at them.
   - **Write** `write.py` with `kit/slides.py` (copy the one of the same slot from `examples/`; it makes `carousel.json`) and `caption.txt`. `proof` says how each step was
     really done. The last slide ends with the line that `start` prints for its slot.
   - A topic that can't be done today (a sign-in, a human check, a dead page, nothing real to show): `daily.py skip ID "why"`, take the next one.
     Never fake a screen.
4. `$PY $D check` until all five say PASS. It draws every post and also blocks the wrong look, a source that was not viral, a topic we did before, copied caption lines, a missing
   credit, a wrong last line, a fact not looked up today, and links that don't belong in that slot.
5. **Look** at each `contact.jpg`, at `motion.jpg` of slot 4 and at every slide with a screenshot at full size. Ask for each slide: can a beginner see what to
   type, what to click and what they get, without thinking? A tag on a word, a cut word inside a magnifier, a tiny or empty window = fix it.
6. `$PY $D deliver` copies them to `~/Downloads/carousels_<date>/`, marks the topics done and writes `downloads/carousels/log.md`.
7. Send with SendUserFile (status `proactive`), one call per carousel: the slides in order and `caption.txt`. Then `open -R` the folder.
   Close with a few lines: the five covers, what was skipped and why, and how many topics are left.

Four good ones are better than five with a weak one: deliver what passed and say what is missing and why. Work alone, no subagents
(his credits). Stop after about two hours of work and send what is done.

### Refill the queue

When `start` says REFILL and names a lane (fewer than 4 topics left in it), add at least 6 to that lane:
1. One more search for that lane with other words (all searches of the day together stay under $0.05), then `viral.py ideas 30 LANE`.
2. Take posts a beginner can do with free things. Not: "comment X and I'll send it", prompts to buy, Search Console (needs a sign-in, and Ali made
   those reels already), get-rich lists.
3. Write them to a JSON file and `daily.py add FILE.json`: `{id, lane, title, kind, kit, source: {id, by, url, views, followers, saves, date}, steps: [4 short lines],
   note, first}`. Only the source's `id` is needed, the numbers come from the saved search. `kind` is one word (fix, write, local, replace, design, claude, news...); `kit` is `site`, `wordpress`,
   `google-home`, `google-results`, `web`, `claude` or `picture` (slot 5). Slot 4: something that moves and needs no sign-in. Slot 5: 20 or more short lines we can check in one morning. It refuses repeats, and tools outside the `tools` lane.

## When he asks for one by name, any day

"Make an animated carousel about ..." (also: moving carousel, gif carousel) is slot 4's look. "Make a single picture about ..." (also: cheat sheet, infographic) is slot 5's look. "Make a carousel about ..." is the look of slots 1 to 3.
Make one post, not five: the next free number of the day as its folder, the same rules, the example of that slot, then `motion.py`, `pack.py` or `screens.py` on the folder. He chose the topic, so it needs no viral source;
if an idea came from someone, credit them. It is not one of the five daily slots. Send it with its caption.

## When he pastes a link ("convert this into a carousel")

Make one slideshow, not three. `uvx yt-dlp --write-info-json -o reel.%(ext)s LINK`, one frame a second on a sheet, and the words with `whisper-cli`. List the tricks, check every claim on the
maker's own page (a wrong one is corrected, not repeated), then do each trick for real with a new example and new pictures. For an app or website trick: build the slow version, give the exact
prompt from the slide to Claude Code in a copy of it, and photograph before and after at the same moment. Example: `2026-12-25/4-app-feels-instant/` (its `app/fix.py` and `app/shoot.py`).
Folder: the next free number of the day. It is not one of the five daily slots. Credit the person in the caption.

## Making one by hand, step by step

1. **Search** with `monid_run`, provider `anyapi` (cents per day, never top up). `max_cost_usd` must be in the body or it fails:
   - `/tiktok.search_photos` `{"query": "seo tips website", "pages": 4, "max_cost_usd": 0.008}`
   - `/instagram.hashtag_top_posts` `{"hashtag": "seotips", "pages": 4, "route": "lynx", "max_cost_usd": 0.008}`
   Use whole phrases: "seo" alone returns K-pop. Read each run with `monid_get_run {runId, outputDelivery: "link"}`, then
   `viral.py pull TRANSCRIPT.jsonl`, `viral.py rank`. A link in `downloads/carousels/inbox.txt` comes before any search. `find.py` lists hot videos
   and repos if a topic other than SEO is needed.
2. **Pick** by saves and shares per view, a small account with big views, and slides that already show clicks.
   `viral.py sheet ID ...` and read every slide.
3. **Do the steps and capture.** Google pages: Claude in Chrome, a background tab, page zoom 1.5, `zoom` tiles about 450 px wide,
   joined. WordPress: `npx @wp-playground/cli@latest server --port=9400 --login --blueprint=wordpress/bp.json`, then the two
   scripts in `wordpress/` (4x shots plus the box of each button for the pointer). Stop the server after. Other public tools: Playwright
   at 4x with a window only 620 px wide, so the words are big enough for a phone; hide cookie bars, never accept them. Practice sites that
   are fine to test: `books.toscrape.com`, `quotes.toscrape.com`. Works with no login: PageSpeed Insights, Mangools SERP simulator,
   httpstatus.io, technicalseo.com schema generator, validator.schema.org, xml-sitemaps.com. Asks for a login or a human check: Ahrefs,
   Similarweb, Rich Results Test. Crop out his photo and email, and his city.
4. **Write** `downloads/carousels/<today>/<n>-<name>/carousel.json` and `caption.txt`, with pictures in `img/`.
5. **Render and check**, all three at once, about 8 s:
   `~/.local/share/onetake/.venv/bin/python .agents/skills/daily-carousels/scripts/screens.py FOLDER FOLDER FOLDER`
   Fix every FAIL. Read each WARN and fix it or know why it stays.
6. **Look** at every `contact.jpg`, then the cover and any slide with a screenshot at full size. The checker can't see a dull or
   confusing slide.
7. **Check every number** in slides and caption against its source. If a claim has no source, cut it.
8. **Hand over:** copy to `~/Downloads/carousels_<today>/`, send with SendUserFile, `open -R`, then
   `uv run --script find.py --use ID ID ID` so the ideas don't come back (`daily.py deliver` does this for the daily run).
9. **After 7 days**, add each post's numbers to `downloads/carousels/results.csv` (read them in Insights, never change
   anything there). Judge by follows and saves, not views. Make more of the topics that win, and drop the ones that don't.

## Writing the slides

- Cover, then as many slides as the clicks need (Instagram takes 20). The last step also carries the follow line.
- The picture does the teaching. A sentence that only repeats the picture is cut.
- Cover: 3 short lines he could say out loud, a new line every time. Never "unfair". Real windows under it. Say what kind of thing it is: "4 UI & UX tricks", never "4 tricks" (Ali, 25 Dec 2026: "4 what tricks").
  Read the first line alone: a stranger must know the topic from it.
- 5th-grade words, active voice, full short sentences. Explain a technical word the first time ("A title is the blue line
  people click on Google").
- Last slide: `Comment "WORD"` only when we really have something to send. Otherwise "Follow for more SEO tips like this."
  Nothing after it, and never "Save this".
- Say what did not work yet. "Claude hasn't named us yet" is better than a claim we can't show.

## Writing the caption

About 1,700 to 2,000 characters (Instagram stops at 2,200): one hook line, the link, "What the slides skipped:" with 10 to 13
new tips (one emoji and one line each, real numbers, never a retelling), one line asking them to send it to a friend, the same ask as the
last slide, the credit if there is one, 7 hashtags.

## carousel.json

`{"title", "idea", "proof", "slides": [...]}`. Slot 1 also needs `tools`: `[{"name", "link", "license", "ours": true}]`. Slots 1 and 3 need `facts`:
`[{"says", "url", "checked": "today's date"}]`, one for every price, number and news line. Write it with `kit/slides.py`; the fields of
`cover` and `screen` slides are in the first lines of `scripts/screens.py`. Places on the slide (`at`, `x`, `y`) are slide pixels, places in a picture (`box`, `from`, `crop`)
are picture pixels, straight from `img/boxes.json`. (`flow`, `pics`, `marks` belong to the old look, `carousel.py`. Don't use them for new slides.)

Slides are 1080x1350 drawn at 2x (2160x2700 JPG), on `assets/paper.jpg`, in Apple's own font, everything inside x 100 to 980.

## Files

- `automation/`: the daily run. `daily-task.md` is what the scheduled task follows every morning, `README.md` says how to set it up again on another Mac.
- `scripts/daily.py`: the queue, the gate and the delivery. State in `downloads/carousels/`: `topics.json`, `used.json`, `log.md`.
- `scripts/motion.py`: slot 4, renders and checks the clips. `scripts/pack.py`: slot 5, draws and checks the picture.
- `kit/record.py`: films a real page frame by frame for slot 4. `kit/pack.py`: short words for slot 5. `kit/object.py`: a cut-out 3D object (Blender).
- `scripts/viral.py`: the saved posts of TikTok and Instagram, ranked. Reads accounts from `watchlist.json` (`instagram_accounts`, `instagram_tags`).
- `scripts/screens.py`: draws and checks the look of slots 1 to 3. `scripts/carousel.py`: the old look, still needed (its paper, fonts and caption check are used).
- `kit/slides.py`: short words for writing slides.
- `kit/claude.py`: a prompt run through Claude for real, the prompt and the answer as pictures.
- `kit/shots.py`, `kit/businesses.json`: eleven made-up businesses, a site or a WordPress for each, shots at 4x with every button's box.
- `watchlist.json`: `daily_searches` (7 per slot, one a day), the Instagram accounts and hashtags (add an account whose pictures often beat its own usual likes), the 24 creators, searches, topic weights and skip words. Add creators whose posts beat their own normal often.
- `downloads/carousels/2026-12-24-seo/3-wordpress-box/` (seven WordPress fixes, from @katesmoothy, approved 25 Dec 2026) and
  `.../2-read-your-competitor/` (seven steps in a browser, from @unwork9's reel, last step = yummyseo.com, approved 25 Dec 2026): good steps to learn from, in the old look.
- `downloads/carousels/not-used/2026-12-24-free-seo-tools/`: rejected on 25 Dec 2026, it promoted six tools that are not ours.
- `.../1-seo-nine-clicks/`: approved by Ali on 24 Dec 2026, from @evryfnds' "How I do my SEO" (181,200 views). It has the older layout
  (`text` + `pics`), so today's `carousel.py` fails it. Don't re-render it without moving it to `flow`.

If more than half of `find.py`'s sources fail, it says so and stops.
