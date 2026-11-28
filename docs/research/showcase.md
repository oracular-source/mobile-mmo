# Showcase research: what makes a good showcase page and a good short video (Nov 28)

Owner asked (Nov 28): research what makes a good showcase, both as a video and as a page like the public showcase artifact, then re-film the clips with no enemy names. Keep the video short; the first cut is for feedback.

## The page (GIF loops)
- **One idea per clip, 2–4 s, about 3 s is the sweet spot.** Trim to the shortest take that still shows the idea; short clips also load faster.
- **Loop cleanly.** Pick moments that come back to where they started (idle, an attack and recovery, a death that ends empty), or cut so the last frame flows into the first.
- **Frame tight and centred on the action** so the eye knows where to look. No empty walking, no menus, no busy scenes without a focus.
- **What to show:** a satisfying core action, something surprising, visual flair (spells, lighting), before/after moments (the stairs rising).
- **Clean colour:** no banding or dithering (we keep 255 colours, one palette per clip, no dithering, whole-number zoom).
- **At least 4 clips,** grouped so a visitor gets the whole game in one scroll; real gameplay over UI.

## The video
- **Open on action.** Viewers decide in the first couple of seconds; no slow fade, no logo first. Gameplay from the first frame.
- **Show what the game is like.** Real gameplay, not a random montage and not a feature list: each shot should say one thing.
- **Length:** 30 s works if the story fits; 60 s is common for indies; past 90 s most people leave before the end card. A short cut under 30 s is worth having for social posts.
- **Rising intensity:** calm start or a cold-open hook, then build (heroes → monsters → bosses), payoff near the end, title on the end card.
- **Text:** short lines, five or six words at most, styled to match the game.
- **Music drives the pacing;** cuts land on the beat.
- **Capture good takes:** film the same moment until it looks right; anything stuck or robotic gets re-shot or cut.

## How we apply it (v0.187 re-film)
- Every public clip is re-filmed with `tools/showcase/film.py <scene> clean` (`?film` hides enemy names; `clean` also hides floating numbers) and cut by `tools/showcase/reel.py gifs` (crop, whole-number zoom, 2–4 s, one palette, no dithering).
- **Video draft 1** (`tools/showcase/reel.py video`): 31 s, vertical 720 × 1280 for phones, real game scenes only (no fake players, so nobody walks oddly). Cold open on the Bellringer's shockwave → title over Town 1 → "Fourteen classes" (Ranger, Bard) → "Every monster fights its own way" (wolf, skeleton, cultist) → "Bosses you learn to read" (Greyfang, the Skeleton King, Old Gnawbone) → Dungeon 1's stairs rising → end card. Close shots at 3x, wide shots at 2x; music from `tools/teaser/music.py` with drum hits on the cuts.
- Next once the owner has notes: tighter cuts on the beat, maybe a 15 s version, and fake players only after their movement is fixed (teaser card on the board).

## Sources
- Keywords Studios, "5 top indie trailer tips" (first seconds, 30–60 s, show what the game is like)
- Game Developer, "Worst trailer mistakes" and "Salvage your game trailer" (no logos first, hook fast, don't cram)
- Game Maker's Toolkit, "How to make an indie game trailer" (not a random montage; Derek Lieu's rising-intensity curve, cold open)
- Unity, "Release killer game trailers" (a version under 30 s; hook within five seconds)
- GameAnalytics, "Do's and don'ts of game trailers" (text of 5–6 words, styled like the game)
- presskit.gg, "GIFs for game marketing" (2–4 s, one thing per GIF, loops, tight framing, what to show and avoid)
- itch.io, "Make your game pages beautiful" (at least 4 screenshots or GIFs)
