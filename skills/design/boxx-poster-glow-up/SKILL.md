---
name: boxx-poster-glow-up
description: Turn any product or character image into a bold editorial poster in 5 repeatable steps (subject bigger, title huge, colours from the subject, subject in front with shadows and small text, halftone), plus a set of variations and a grid. Use for a product poster, a "glow-up" reel's step frames, or a matching poster series.
---

# Poster glow-up in 5 steps

One subject, one word, five moves. Every step is one visible change, and the last step is the biggest, so the
frames work as a step-by-step reel as well as a finished poster.

Scripts are in `scripts/` (Python 3 with Pillow, NumPy and OpenCV; `cutout.py` also needs `rembg onnxruntime`).
The font is Anton (SIL Open Font License) in `fonts/`.

## The 5 steps

| Frame | Step | What changes |
|---|---|---|
| 00 | Start | Plain white, small title, small subject. The "AI default" |
| 01 | Make the subject way bigger | Subject fills the lower half and runs off the bottom. It never moves again |
| 02 | Make the title huge, in a tall heavy font | Anton, edge to edge (about 95% of the width), packed tight |
| 03 | Take your colours from the subject | Background and title change, both picked from the subject |
| 04 | Put the subject in front of the letters | Title behind the subject, hard offset shadows on both, small header text on top |
| 05 | Add a halftone down the page | Dark at the top, dots grow and brighten toward the bottom; off-register edge on the title; grain |

## Workflow

1. **Subject.** A single image with the hero and anything around it (sidekick, crumbs) on white or transparent,
   with soft ground shadows. To generate one in a matching style, use `prompts/chatgpt-subject.md`.
2. **Cut it out** (skip if it is already a transparent PNG):
   `python3 scripts/cutout.py subject.png --out subject_cut.png`
   Check the cut on a dark colour. White labels and eyeballs can come out see-through: raise or lower
   `--hole-px` and re-run.
3. **Pick the colours:** `python3 scripts/colours.py subject_cut.png`
   - Background: a second colour of the subject, never its biggest one. A pink bag on a pink background
     disappears; take the mint from the lollipop instead.
   - Title: off-white by default (`FDF3DE`), or another light colour from the subject.
   - Accent (the off-register edge in step 5): a third subject colour that contrasts with the background.
   - Say where each colour came from ("blue from its nose, cream from its fists"). That is the line that
     makes step 3 land in a video.
4. **The word:** one word, 3-6 letters, a mood or a taste (SOUR, SWEET, SPICY, FIZZY, SALTY, CRUNCH). Three
   letters run too tall; pick a longer word.
5. **Build:**
   `python3 scripts/poster.py subject_cut.png --word SOUR --bg 3A64D6 --accent E8432B --header "RIDICULOUSLY SOUR CANDY" --number "NO. 01" --out out/sour`
   It writes `frame_00.png` to `frame_05.png` (1080x1440, 3:4) and `steps.png`.
6. **Check frame 04 at phone size:**
   - The subject's top sits about a third of the way down the letters, covering the middle letters only. The first
     and last letters stay nearly whole. Fix with `--max-h` (bigger or smaller), `--dx` (left or right) and
     `--bottom-pad`.
   - Nothing important on the subject (its label, its face) is hidden by the sidekick.
7. **Variations:** repeat steps 1-6 with a new subject and word. Keep the font, the header style and the halftone;
   change the subject, the word and the colours. Number them NO. 02, NO. 03...
8. **Grid** for the end of a reel ("repeat the steps and you get these"):
   `python3 scripts/grid.py main.png a.png b.png c.png d.png e.png f.png --out grid.png`

## Rules

- Every colour comes from the subject. No outside palette.
- All text is live type (Anton). Never use lettering baked into a generated image: it can't be edited or recreated.
- The subject stays in one place from step 01 to 05; only the layers around it change.
- Step 05 must be the biggest change. If step 04 looks finished, push the halftone, not the earlier steps.
- Keep the small text to one header line and a number. No slogans, no stickers, no extra strips: each extra
  element is another step to explain.

## For a reel

Order on screen: finished poster and frame 00 side by side over the speaker's real background (the hook: "How to
make this"), then frames 01-05 one per step with an "n/5" counter and a wipe between them, then the grid.
Script that worked:

> How to make this. Make the subject way bigger. Make the title huge, in a tall heavy font. Take your colours from
> the subject. Put the subject in front of the title with shadows in the back, and add small text on top. Add a
> halftone down the page. Repeat the steps and you get posters like these.
