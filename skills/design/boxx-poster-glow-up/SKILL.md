---
name: boxx-poster-glow-up
description: Turn any product or character image into a bold editorial poster in 5 repeatable steps (subject bigger, title huge, colours from the subject, subject meets the title, a finishing effect such as halftone, neon glow or a 3D box), plus a set of variations and a grid. Use for a product poster, a "glow-up" reel's step frames, or a matching poster series.
---

# Poster glow-up in 5 steps

One subject, one word, five moves. Every step is one visible change, and the last step is the biggest, so the
frames work as a step-by-step reel as well as a finished poster.

Scripts are in `scripts/` (Python 3 with Pillow, NumPy and OpenCV; `cutout.py` also needs `rembg onnxruntime`).
Fonts are in `fonts/`: Anton for the halftone and neon looks, Alfa Slab One and JetBrains Mono for the box look (all SIL
Open Font License).

## The 5 steps

| Frame | Step | What changes |
|---|---|---|
| 00 | Start | Plain white, small title, small subject. The "AI default" |
| 01 | Make the subject way bigger | Subject fills the lower half and runs off the bottom. It never moves again |
| 02 | Make the title huge, in a tall heavy font | Anton, edge to edge (about 95% of the width), packed tight |
| 03 | Take your colours from the subject | Background and title change, both picked from the subject |
| 04 | Make the subject interact with the title | `--interact front` (subject in front, hard offset shadows), `through` or `behind`; or `--stroke` (letters in front, outline only). Small header text on top |
| 05 | Add a finishing effect | `--finish halftone` (dots grow down the page, off-register edge, grain), `grain` (film grain, vignette) or `neon` (glowing outline, glow behind the subject) |

Three looks are shown in `examples/`: **halftone** (the candy set, `examples/*.jpg`), **neon** (the ROAR set,
`examples/neon/`) and **box** (the ONI set, `examples/box/`). The table above is the halftone and neon version; the box
look changes steps 2, 4 and 5 and has its own script, see "The box look" below.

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

## The neon look

<img src="examples/neon/steps.jpg" width="70%">

1. Subject bigger. 2. Title huge (Anton). 3. Colours from the subject: the **background is its darkest colour**
(the black spots, `0B0809`) and the **title is its brightest accent** (the green eyes, `02FB8C`).
4. Letters move **in front** of the subject and keep only their outline (`--stroke`).
5. The outline glows, and a soft glow in another subject colour sits behind the subject (`--finish neon`).

```bash
python3 scripts/poster.py roar_cut.png --word ROAR --bg 0B0809 --title 02FB8C --stroke --finish neon \
  --glow 02FB8C --halo F52A7B --lit none --dark 1A1014 \
  --header "COLD-PRESSED GINGER" --number "NO. 02" --max-w 1400 --max-h 1040 --bottom-pad 140 --out out/roar
```

- `--glow` is the outline colour, `--halo` the glow behind the subject (a second subject colour), `--dark` the
  bottom of the wall. `--lit none` keeps the subject itself unlit; leave it out to make the parts of the subject
  that match `--glow` light up too.
- Gaps the subject boxes in (between an arm and the body) keep the plain wall colour, not the halo.
- Push the subject down until its cut-off bottom is off the page (`--bottom-pad`), and raise it (`--max-h`)
  until the head reaches into the letters.

**Same look in Figma:** step 4 = remove the text fill and add a 4-6 px stroke in the title colour. Step 5 = two or
three drop shadows on the text in the same colour, 0 offset, blur about 10, 25 and 50; and one large drop shadow
(blur about 80) in the halo colour on the subject image, which follows its cut-out. Canva's Neon text effect gets
most of the way in one click.

## The box look

<img src="examples/box/steps.jpg" width="70%">

The subject climbs out of a 3D box, over a title stacked down the side.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | It fills the page and runs off the right |
| 02 | Stack the title down the side | A thick, heavy slab font (Alfa Slab One), one letter per row, for now in front of the subject |
| 03 | Take your colours from the subject | Background = its darkest shadow. Title = its main colour, pushed brighter |
| 04 | Subject in front, thin box behind, small text | The subject comes out of the box on the left and tucks behind the box line on the right |
| 05 | White outline, depth to the box, halftone on the letters | The box opens up behind the subject, dots darken the letters where it covers them, and a thin opposite colour edges the letters |

```bash
python3 scripts/box_poster.py examples/box/tora-cut.png --word TORA --title FF5A00 --bg 1E0A02 --edge 35E6EC \
  --number "NO. 04" --series "OBJECT SERIES" --out out/tora
```

That command runs as it is: `tora-cut.png` is included. It writes `frame_00.png` to `frame_05.png`, `steps.png` and
`poster.png` (2160x2880).

- **Word:** 3 or 4 letters. More than that and the rows get too thin.
- **Subject:** facing left, whole head visible, nothing cropped. It walks out of the box in the direction it faces.
- **Both sides matter.** Left: it should cover part of the letters but leave every letter readable. Right: it should be
  cut by the box line, or it looks pasted on top. `--dx` moves it, `--height` sizes it, `--tuck` sets how much goes behind
  the line.
- **Tops:** keep ears and heads inside the box (top edge at 99 px) so the line cuts them cleanly. For horns or antlers that should
  break out of the top, pass `--front` with the height where they end: everything above it goes in front of the line.
  RYU used `--height 1296 --bottom 1342 --tuck 28 --front 365`.
- **Depth:** `--lean` turns the box. Positive goes back to the right, negative to the left, 0 straight back. The only
  part you really see is the corner under the chin, so judge it there.
- **Outline:** thin (`--outline 6`). It separates a red subject from red letters; much thicker looks like a sticker.

**Same look in Figma or Photoshop:** step 4 = duplicate the box line, and mask the subject with a shape that covers
everything left of the right-hand line. Step 5 = a 4-6 px white outside stroke on the subject; four dark-to-bright shapes
drawn from the box corners to a smaller rectangle inside it for the walls; Photoshop's Color Halftone on a soft shadow for
the dots; and a copy of the title behind itself, moved 4 px left, in the edge colour.

## Rules

- Every colour comes from the subject. No outside palette.
- All text is live type. Never use lettering baked into a generated image: it can't be edited or recreated.
- The subject stays in one place from step 01 to 05; only the layers around it change.
- Step 05 must be the biggest change. If step 04 looks finished, push the finish, not the earlier steps.
- Keep the small text to one short line and a number. No slogans, no stickers, no extra strips: each extra
  element is another step to explain.

## For a reel

Order on screen: finished poster and frame 00 side by side over the speaker's real background (the hook: "How to
make this"), then frames 01-05 one per step with an "n/5" counter and a wipe between them, then the grid.
Script that worked:

> How to make this. Make the subject way bigger. Make the title huge, in a tall heavy font. Take your colours from
> the subject. Put the subject in front of the title with shadows in the back, and add small text on top. Add a
> halftone down the page. Repeat the steps and you get posters like these.

Neon version:

> How to make this. Make the subject way bigger. Make the title huge, in a tall heavy font. Take colours from the
> image: dark from the spots, green from the eyes. Put the title in front, keep only the outline, then add small
> text on top. Finally, add a glow to the text and the image. Repeat the steps and you get posters like these.

Box version:

> How to make this. Make the subject way bigger. Stack the title down the side in a thick, heavy font. Take your
> colours from the photo. Put the subject in front of the title with a thin box in the back and small text on top. Add
> a white outline, depth to the box, and a halftone on the letters. Repeat the steps and you get posters like these.
