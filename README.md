# Toonforge 🎬

**Make animated explainer videos free: write scenes, get an MP4. No API key, no credits, no watermark.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

This is the workflow behind those viral animated explainer reels, as code
you can run: your script becomes a list of scenes; each scene becomes an
animated clip (slow zoom, big readable text, gradient or AI image
background); everything is stitched into one MP4 with ffmpeg — vertical
for Reels/Shorts or horizontal for YouTube.

> **New here from a reel?** You don't need to code. Copy-paste the
> commands, edit one text file, and your first video renders in minutes.
> The demo needs **no API key at all**.

---

## What you will get

```bash
$ python make_video.py scenes.example.json
Scene 1/4: You don't need expensive software to make animated
Scene 2/4: Write your script as simple scenes
Scene 3/4: Add one AI image per scene
Scene 4/4: One command. Your video is ready.
Done: output.mp4 (1080x1920, ~12s, 4 scenes)
```

A vertical 1080×1920 MP4: each scene zooms slowly while its line shows
in a clean caption box. Add your own AI images + voiceover and it becomes
a full animated explainer.

---

## How it works

```mermaid
flowchart LR
    A[scenes.json<br/>your script] --> B[make_video.py]
    C[AI images<br/>optional] --> B
    D[voice/music<br/>optional] --> B
    B --> E[Animated clip<br/>per scene]
    E --> F[ffmpeg concat]
    F --> G[output.mp4]
```

---

## Beginner walkthrough

### Step 0 — What you need

- A computer with [Python 3.10+](https://www.python.org/downloads/)
- [ffmpeg](https://ffmpeg.org/download.html) installed — check with
  `ffmpeg -version` in a terminal. (Windows: download from ffmpeg.org and
  add to PATH, or `winget install ffmpeg`. Mac: `brew install ffmpeg`.
  Linux: `sudo apt install ffmpeg`.)

### Step 1 — Download and install

```bash
git clone https://github.com/bruhphen/toonforge
cd toonforge
pip install -r requirements.txt
```

No git? Green **Code** button → **Download ZIP** → unzip → terminal in folder.

### Step 2 — Render the demo

```bash
python make_video.py scenes.example.json
```

Wait about a minute, then play `output.mp4`. That's your first video. 🎉

### Step 3 — Make it yours

Open `scenes.example.json` in any text editor. Each scene is one block:

```json
{"text": "Your line here", "seconds": 3, "colors": ["#0f2027", "#2c5364"]}
```

- `text` — the line viewers read (keep it short: under ~10 words)
- `seconds` — how long the scene stays (3s is a good default)
- `colors` — two hex colors for the gradient. Pick pairs from any
  "gradient palette" site.

Save as `scenes.json`, render again:

```bash
python make_video.py scenes.json --out my-video.mp4
```

### Step 4 — Add AI images (the real explainer look)

1. Generate one image per scene with any AI image tool (free tiers work).
   Ask for **vertical 9:16** images for Reels.
2. Save them in an `images/` folder: `scene1.png`, `scene2.png`, …
3. In your JSON, replace `colors` with `"image": "images/scene1.png"`.
   Template: [`examples/scenes-with-images.json`](examples/scenes-with-images.json).

### Step 5 — Add voice or music

Record your voice (phone recorder is fine) or generate TTS, save as
`voice.mp3`, and add `"audio": "voice.mp3"` at the top of the JSON.
Match each scene's `seconds` to how long you speak that line.

### YouTube (horizontal) version

```bash
python make_video.py examples/scenes-youtube.json
```

1920×1080, ready for YouTube. Or override any file:
`--width 1920 --height 1080 --fps 24` (24 fps renders faster for drafts).

---

## Copy-paste scene ideas

**Facts reel:**
```json
{"text": "Your phone knows when you're asleep", "seconds": 3, "colors": ["#141e30", "#35577d"]}
```

**Story reel:** one event per scene, cliffhanger at the end, "Part 2?"
as the last scene.

**Tutorial reel:** one step per scene, big numbers: "Step 1: …".

**AI image prompt that works well:**
```
vertical 9:16, cute 3D cartoon robot in a small Indian village,
soft morning light, Pixar style, no text
```
("no text" matters — AI text in images looks broken; Toonforge adds clean text.)

## Configuration reference

| Field | Default | Meaning |
|---|---|---|
| `width` / `height` | 1080 / 1920 | Video size (9:16). Use 1920×1080 for YouTube |
| `fps` | 30 | Frames per second (24 = faster draft renders) |
| `audio` | none | Path to mp3/wav, trimmed to video length |
| scene `text` | — | Caption line (auto-wrapped) |
| scene `seconds` | 3 | Scene duration |
| scene `colors` | blue gradient | Two hex colors |
| scene `image` | none | Image path; center-cropped + slow zoom |

---

## Honest limits

- Toonforge is an **assembler**, not an AI video model. Animation = slow
  zoom + text over still images (the classic explainer style), not AI
  motion. For true text-to-video generation see
  [free-ai-video](https://github.com/bruhphen/free-ai-video).
- No built-in image generation or voice — bring files from any tool.
  Free tiers of those tools have their own daily limits.
- Rendering is CPU work: the 12-second demo takes ~1 minute on a modest
  machine. Longer videos take proportionally longer.
- Captions are per-scene, not word-by-word karaoke subtitles.

---

## Common mistakes

| Problem | Fix |
|---|---|
| `ffmpeg not found` | Install ffmpeg (Step 0) and reopen the terminal. |
| `Scene image not found` | Path in JSON is relative to where you run the command. Keep images in `images/` inside the toonforge folder. |
| JSON error / crash on start | A missing comma or quote in scenes.json. Compare with `scenes.example.json`; every scene block ends with `},` except the last. |
| Text too small / huge | Font scales with width automatically. Shorter lines read better — split long lines into two scenes. |
| Video silent | You didn't set `"audio"`. Add voice/music file, or add sound later in the Instagram/YouTube editor. |
| Render very slow | Use `--fps 24` and shorter scenes for drafts; final render at 30. |

## FAQ

**Can I post these commercially / monetize?**
Yes, MIT license. Just make sure your images/music are yours or licensed
for commercial use — that's between you and those tools.

**Hindi text?**
Yes, captions support Unicode. If Hindi glyphs show as boxes, your system
font lacks Devanagari — install a Noto Sans Devanagari font.

**How long can videos be?**
As long as you want; render time scales linearly. A 60-second reel is
~20 scenes.

**Phone only, no computer?**
Toonforge needs a computer for ffmpeg. Free cloud notebooks (Colab) can
run it too — upload the folder and run the same command.

## Roadmap

- [ ] Word-by-word subtitle mode
- [ ] Fade/slide transitions between scenes
- [ ] Auto scene timing from voiceover length

## Tests

```bash
python -m unittest discover tests
```

## License

MIT — do what you want with it.
