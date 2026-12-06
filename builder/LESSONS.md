# Drivlume lessons (read FIRST on every run, add to it when you learn something)

## Mistakes never to repeat
- 2026-12-04: Polestar 2 and Porsche 917 reels used photos with a big foreground pillar (looked like a split image) and the 917 story showed a Porsche 963. GM was furious. Rule: follow the PHOTO QUALITY GATE in RUNBOOK.md; history stories need the exact model.
- 2026-12-05 audit held 5 weak reels: car cut off (Mustang), only a tail light (BYD Han), too dark (959), only a logo (Elgrand), only a grille (Alpina). Never use close-ups or dark photos.
- 2026-12-05: captions had 9-15 hashtags, but Instagram caps posts at 5 hashtags since Dec 2025. Now max 5 (tags.py + cap5 in post.py).
- Nov 2026: week-1 reels used low-res, blurred fills. Never blur; full-res portrait only.
- 21-23 Nov 2026: queue ran empty for 2 days. Keep at least 25 unposted reels.

- 2026-12-07: Unsplash has few/no real photos of Chinese EVs (BYD, Leapmotor, XPeng, Geely, Haval, NIO Firefly), new concepts or Gordon Murray cars. Pick news stories about widely photographed models first, then research; check candidate photos on a contact sheet before writing text. tags.py auto-picks wrong model tags (e.g. 'evo' -> #lancerevolution, Rivian -> #tesla): review every caption's hashtag line after building.

## What we know about reach (update weekly from builder/tag_rank.csv and stats.csv)
- Reach per reel is ~100-200 views (Dec 2026). Goal: break 1,000.
- Instagram ranks Reels mostly on watch time, replays, shares, saves and comments; hashtags help only a little. So: the hook (number + first line) must stop the scroll, the caption must end with a question people want to answer, and topics should be ones people share (records, prices, rivalries, "end of an era", Pakistan-relevant cars).
- Keywords in the caption's first line matter for Instagram search (brand + model + what happened).
- Instagram library music trending audio helps; mood words: phonk, synthwave, epic, cinematic, chill.

## Experiments log (one line each: date, change, result after 7 days)

## 5 Dec 2026: views data now available
- IG token now has instagram_manage_insights, stored encrypted in ig_token.enc (never expires). builder/stats.csv now has views, reach, shares, saves.
- From now on rank topics and tags by VIEWS (not likes). Check stats.csv before each build: build more of what got the most views, less of what got the least.
- First read (5 Dec): views per reel are low (7 to 47) with the old long hashtag lists. Track whether 5-tag captions and Threads buddy text lift this.

## 7 Dec 2026: POLITICS MISTAKE (GM furious)
- Reel 134_nysubs talked about New York Governor Hochul and a state law. It went to IG, Story and Threads. GM had said never politics/governors/states.
- 140_usev10 also mentioned the federal tax credit; removed before posting.
- Fix: NO POLITICS rule in RUNBOOK, scripts/safe.py blocks political words at posting time, audit task rejects any political reel. Before picking a news story ask: is this about cars, or about a government? If government, skip.
