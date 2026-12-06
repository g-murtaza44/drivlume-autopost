# Drivlume content runbook (for scheduled Claude sessions)

FIRST read builder/LESSONS.md and obey the NO POLITICS rule below. After your run, add any new mistake or insight to it (one line, dated).

Owner: GM. Instagram @drivlume, cars only. Engine posts 5 reels/day from `posts/` (09:17, 12:17, 15:17, 18:17, 21:17 PKT) via `.github/workflows/loop.yml`. posted.log lists what is already posted.

## When to build
Count unposted folders = folders in posts/ not listed in posted.log. 5 are used per day.
- If unposted >= 25: do nothing, finish.
- Else build enough to reach ~35 unposted (usually 15-30 reels), in batches of ~10.

## Content rules (locked by GM)
- Cars only. GM rule (24 Nov): 4 out of every 5 reels = RECENT NEWS (last 2-4 weeks first, newest first; older 2025-2026 only if fresh news runs short). 1 in 5 = classic/legend. Spread them: never two classics in a row.
- Prefer FRESH car news from the last 2-4 weeks: records, launches, reveals, production ends, sales results, milestones.
- Facts: verify every number/date with WebSearch (official brand newsroom or 2 reputable outlets). Write dated facts ("In Nov 2026 ..."), never "still/current/fastest ever". Claims a company makes itself: say "X says".
- Never repeat a story in builder/used.txt. Same car is fine with a new story and a new photo.
- Photos: REAL photos only, never AI. Unsplash MCP search_photos (orientation=portrait, plus=none). Full-res portrait, car clearly visible, nice light. If the exact model has no photo, use a closely related car and say so in "Pictured:" (e.g. "Ferrari 812 Competizione (the car it replaced)"). Don't reuse a photo already in used.txt.
- Number plates: if a readable plate is visible, replace it with the DRIVLUME plate (`plates` field with the 4 corners at w=2160 scale; check a zoomed crop with a grid to get coordinates). Never blur.
- Style (locked): full-bleed photo, no blur, big lime Anton number behind the car (or `"front":true` when the car fills the frame / number gets hidden). Text 1 sentence, 12-20 words, 2-3 **highlights**.
- Caption: short hook line + emoji, 1-2 short fact paragraphs, a fun question; build.py appends Pictured/Source/Photo credit/hashtags. Tags sets: sup, jdm, it, de, lux, us, ev, hyp, cn. Mood = music search word (phonk, synthwave, epic, cinematic, chill).
- Write in English for the audience. No em dashes.
- "tag" APPROVED by GM (24 Nov): put a red pill tag on every recent-news reel, e.g. "JUST IN • NOV 2026" (news under ~2 weeks old), "BREAKING", "END OF AN ERA" (production ends), "NEW RECORD", "REVEALED". No tag on classics.

## How to build
1. `bash builder/setup.sh` (fresh session).
2. Write batch.json (see top of builder/build.py for the format).
3. `python3 builder/build.py batch.json --preview` then LOOK at builder/out/grid.jpg: number readable and not clipped, car cut clean, no plate visible, text fits. Fix (front/dim/overlap/other photo) and rebuild.
4. `python3 builder/build.py batch.json` -> creates posts/NNN_key and appends used.txt.
5. `git pull --rebase`, commit (posts + builder/used.txt), push to main.
6. Report to GM in Roman Urdu, short: how many added, queue lasts until which date (PKT), and send grid.jpg.

## Hashtags (GM rule, 3 Dec 2026)
- Instagram allows only 5 hashtags per post (since Dec 2025). build.py makes 5 with tags.py: brand, model (or rival), niche, #carsofinstagram, #drivlume. Put the brand, model and key fact as plain words in the caption first line too (Instagram search reads captions).
- scripts/post.py swaps #carsofinstagram for #newyearYYYY between 24 Dec and 7 Jan, and cuts any caption to 5 hashtags.
- Every Monday a GitHub job writes builder/stats.csv and builder/tag_rank.csv (tags ranked by views/engagement vs page average). On each run, read tag_rank.csv: drop tags with vs_page_avg < 0.7 from BROAD/TOPIC in tags.py, and give tags > 1.3 priority. Also search for currently trending car hashtags (Instagram creators / Meta for Creators posts) and add up to 2 relevant ones. Commit tags.py changes.

## PHOTO QUALITY GATE (GM, 5 Dec 2026, after two bad reels: Polestar 2 and 917 had a big foreground pillar, 917 story showed a 963)
Before building, open EVERY candidate photo (Read the image) and reject it if ANY is true:
- Something blocks the view: pillar, wall, door frame, people, fence, foreground object, heavy shadow band, split/double-exposure look.
- The car is not fully visible (cut by the frame), or it is a close-up of a badge, grille, light or wheel.
- The photo is dark, blurry, low-contrast, or the car is small in the frame.
- It is the wrong car for the story. For history/classic stories (e.g. "Porsche 917 won Le Mans") the EXACT model is required; if no good photo exists, pick another story. For news, a close relative is allowed only if "Pictured:" says so clearly.
Prefer: whole car, 3/4 front angle, clean background, good light, car filling 50-80% of the width.
After preview, look at builder/out/grid.jpg and rebuild anything that fails the same checks. Never ship a reel you would not show GM.

## THREADS TEXT (required for every post)
Threads is text-first, so every batch item MUST have two extra fields (build.py writes threads.txt and threads_reply.txt):
- "threads": max 480 chars. Talk like a car-buddy, not a news anchor. Line 1 = punchy hook or hot take (no "Pictured/Source/Photo"). Then the key fact with the big number, one short opinion line, and end with a direct question people want to argue about. Exactly ONE hashtag at the very end (brand or niche, never #drivlume/#carsofinstagram).
- "threads_reply": max 300 chars. Posted as a reply under the main thread: one extra fact not in the main post + the source + a second, different question.
Facts must match the caption exactly. No em dashes.

## NO POLITICS (GM's hard rule, zero exceptions)
Never write about governors, states, governments, ministers, presidents, politicians, laws, bans, taxes, tax credits, tariffs, subsidies, elections, regulators, sanctions, wars or any country's politics, not even as background or a "fine print" line. Not in the caption, image text, threads.txt or threads_reply.txt. If a car story needs any of that to make sense, skip the story. Sales numbers, records, launches, auctions, races and history only.
scripts/safe.py hard-blocks these words at posting time (the reel is skipped), so a political reel is a wasted slot: check before building.
