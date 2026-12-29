---
name: boxx-poster-glow-up
description: Turn any product or character image into a bold editorial poster in 5 repeatable steps (subject bigger, title huge, colours from the subject, subject meets the title, a finishing effect such as halftone, neon glow, a 3D box, the subject showing through the letters, a split half-photo half-halftone page, a motion blur that drips down the page, square glass, two halftone copies in two colours, a radial blur that spins the room around an athlete, or a page torn in half to show the skeleton), plus a set of variations and a grid. Use for a product poster, a "glow-up" reel's step frames, or a matching poster series.
---

# Poster glow-up in 5 steps

One subject, one word, five moves. Every step is one visible change, and the last step is the biggest, so the
frames work as a step-by-step reel as well as a finished poster.

Scripts are in `scripts/` (Python 3 with Pillow, NumPy and OpenCV; `cutout.py` also needs `rembg onnxruntime`).
Fonts are in `fonts/`: Anton for the halftone, neon and rip looks, Alfa Slab One for the box and split looks,
Unbounded Black for the window look, DM Serif Display Italic for the drip look, Playfair Display for the glass look, Archivo for the ghost look, Dela Gothic One (Latin letters only) and Space Mono for the spin look, JetBrains Mono for small text everywhere else (all SIL Open Font License).

## The 5 steps

| Frame | Step | What changes |
|---|---|---|
| 00 | Start | Plain white, small title, small subject. The "AI default" |
| 01 | Make the subject way bigger | Subject fills the lower half and runs off the bottom. It never moves again |
| 02 | Make the title huge, in a tall heavy font | Anton, edge to edge (about 95% of the width), packed tight |
| 03 | Take your colours from the subject | Background and title change, both picked from the subject |
| 04 | Make the subject interact with the title | `--interact front` (subject in front, hard offset shadows), `through` or `behind`; or `--stroke` (letters in front, outline only). Small header text on top |
| 05 | Add a finishing effect | `--finish halftone` (dots grow down the page, off-register edge, grain), `grain` (film grain, vignette) or `neon` (glowing outline, glow behind the subject) |

Ten looks are shown in `examples/`: **halftone** (the candy set, `examples/*.jpg`), **neon** (the ROAR set,
`examples/neon/`), **box** (the ONI set, `examples/box/`), **window** (the GLOW set, `examples/window/`), **split** (the
HEAT set, `examples/split/`), **drip** (the HUSH set, `examples/drip/`), **glass** (the VEIL set, `examples/glass/`), **ghost** (the CLASH set, `examples/ghost/`), **spin** (the SPIN set, `examples/spin/`) and **rip** (the BITE set, `examples/rip/`). The table above is the halftone and neon version. The box, window, split, drip, glass, ghost, spin and rip looks have their own
scripts and their own version of the steps, each in its own section below.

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

## The window look

<img src="examples/window/steps.jpg" width="70%">

The letters are windows: the subject shows inside them, then again underneath, all printed in halftone dots.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | It fills the width of the page, seen from above |
| 02 | Make the title huge, in a fat, rounded font | Unbounded Black, fattened and rounded, two letters per row, filling the width |
| 03 | Take your colours from the subject | Background = its darkest shade, almost black. Title = a bright shade of the same colour |
| 04 | Put the subject inside the letters, and add it again underneath | The letters become a clipping mask; a small whole copy goes below, with small text on top |
| 05 | Halftone that fades away from the subject, shadow behind the letters | Four flat colours only: background, dots, title, near-white |

```bash
python3 scripts/window_poster.py examples/window/scarab-cut.png --word GLOW --title 7BF5AE --bg 00140A --dots 0E8A50 \
  --width 1066 --top 92 --dx 5 --number "NO. 10" --series "OBJECT SERIES  /  STAINED GLASS" --out out/glow
```

That command runs as it is: `scarab-cut.png` is included. It writes `frame_00.png` to `frame_05.png`, `steps.png` and
`poster.png` (2160x2880).

- **The dot rule:** biggest right next to the subject, shrinking as they move away. Inside the letters the dots are darker
  than the title, so they read as a soft shadow. Behind the small subject they are brighter than the background, so they
  read as a glow. The far ends of the letters stay plain, which keeps the word readable.
- **Word:** four letters, two per row. Wide, solid letters show the most (O, S, B, U, Z). Avoid a gap in the middle of the
  top row (F, L, T) if the subject's face sits there.
- **Subject:** seen from above, symmetrical, thick shapes. Thin legs get lost inside the letters.
- **One colour per poster.** The subject, the title and the background are all shades of it.
- **Move the subject** with `--top` and `--dx`, size it with `--width`. A negative `--top` pushes it off the page: that is
  how SOAR has one butterfly eye in the S and one in the O.
- **Dark subject:** `--brighten 1.45` stops it from eating the edges of the letters. `--eye X,Y,R` (pixels in your image)
  lifts one eye out of the dark; repeat it for each eye.
- `--dots` and `--light` are worked out from `--title` if you leave them out.

SOAR used: `--word SOAR --title 6FB4FF --bg 000B24 --dots 1450C8 --width 1330 --top -354 --dx -32 --brighten 1.45
--eye 512,561,16 --eye 574,561,16`.

**Same look in Figma or Photoshop:** step 4 = put the subject above the title and make a clipping mask (Figma: Use as
mask), then a small copy underneath. Step 5 = turn the subject to one colour, then Photoshop's Color Halftone; for the fade,
blur a dark copy of the subject behind it and halftone that too; for the shadow, copy the title behind itself, 16 px right
and 20 px down, in the dot colour.

## The split look

<img src="examples/split/steps.jpg" width="70%">

The page is split into two colours on a diagonal. Above the line the subject is a photo, below it is halftone, and the
title looks cut out of the page.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | It fills the page, tilted, running from the top right to the bottom left |
| 02 | Make the title huge, in a thick, blocky font, and slant it | Alfa Slab One, edge to edge, taller on the right than the left |
| 03 | Split the background into two colours from the subject | Top = a strong colour. Bottom = a lighter one. Title = the darkest |
| 04 | Duplicate the title, make it brighter, and slide it behind | The copy sits behind the title and the subject, 13 px right and 27 px down, with a thin pale edge, so the word looks cut out of the page |
| 05 | Halftone below the line, and a glow behind it | The dots turn half the subject into print. The light comes from the top left and the corners go dark |

```bash
python3 scripts/split_poster.py examples/split/habanero-cut.png --word HEAT --title 8E1000 --top EE3C00 --bottom FFC000 \
  --cutout FF5A10 --dots C42200 --invert --number "NO. 17" --out out/heat
```

That command runs as it is: `habanero-cut.png` is included. It writes `frame_00.png` to `frame_05.png`, `steps.png` and
`poster.png` (2160x2880).

- **Subject:** one simple object on a transparent or plain white background, leaning from the top right to the bottom left. White is
  removed for you, so you can skip `cutout.py`.
- **Five colours, all from the subject:** `--title` (almost black), `--top` (strong), `--bottom` (light), `--cutout`
  (the brightest) and `--dots` (between the title and the top; worked out for you if you leave it out).
- **Top and subject must differ.** A yellow lemon on a yellow page disappears, so ZEST takes its green from the leaf.
- **Letter spacing:** pairs like A and T look further apart than they are. The script matches the gaps between the letters'
  feet. By hand, that is kerning: click between the two letters and press Alt (Option on a Mac) and the left arrow.
- **Word:** 4 or 5 letters. Five-letter words get slightly shorter letters so they are not squashed.
- **`--invert`** puts the big dots on the light areas instead of the dark ones. HEAT uses it; the other six do not.
- **Move the subject** with `--dx` and `--dy`, and size it with `--size`.
- **One light.** The glow, the bright edge on the subject and the cutout all follow the same light at the top left. If you add
  shadows by hand, make them fall down and to the right.

| Word | Subject | `--title` | `--top` | `--bottom` | `--cutout` | `--dots` |
|---|---|---|---|---|---|---|
| HEAT | Habanero | `8E1000` | `EE3C00` | `FFC000` | `FF5A10` | `C42200` |
| SWEET | Strawberry | `8E0026` | `F9457F` | `FFC2D2` | `FF3D5E` | `D4122E` |
| ZEST | Lemon | `0C501A` | `4A9E1C` | `FFE01C` | `58BE2A` | `3C8A14` |
| FLAKE | Croissant | `6A2006` | `A8400E` | `FFCB5C` | `F47A1E` | `A84408` |
| RIPE | Avocado | `7A2C0A` | `62A81C` | `E2E45E` | `E8782A` | `4C7A12` |
| JUICE | Grapes | `4A0C70` | `7E40CC` | `D4B0FA` | `F0429E` | `6E2098` |
| MELT | Ice cream bar | `5E2210` | `F06A4C` | `FCE0B2` | `FF7A54` | `7A3416` |

**Same look by hand:** step 2 = type the word, then slant it (Photoshop: Edit > Transform > Distort; in Figma or Canva, a
plain rotation gets close). Step 4 = duplicate the title, change its colour, move it behind the subject, and nudge it down
and right. Step 5 = duplicate the subject, use Photoshop's Color Halftone on the copy, and mask it so it only shows below the
line; then put a big soft circle of light behind the subject and darken the corners.

## The drip look

<img src="examples/drip/steps.jpg" width="70%">

Something that hangs, in front of a slanted serif title, with a copy of it blurred straight down the page behind everything.
No halftone.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | It fills the top half, and its thin parts hang almost to the bottom |
| 02 | Make the title huge, in a bold, slanted serif | DM Serif Display Italic, edge to edge, just below the middle |
| 03 | Take your colours from the subject, and darken the background | Title = its lightest colour. Background = a dark colour from it, darkened until it is almost black |
| 04 | Bring the subject in front of the title, and add a shadow | Every strand crosses the letters. The shadow falls down and to the right |
| 05 | Duplicate the subject, blur it straight down, slide it behind everything | The blur starts where the subject hangs and runs to the bottom of the page |

```bash
python3 scripts/drip_poster.py examples/drip/wisteria-cut.png --word HUSH --bg 1A0222 --title F8DBFF \
  --blur 782FA8 AE58DC D994EE --number "NO. 24" --out out/hush
```

That command runs as it is: `wisteria-cut.png` is included. It writes `frame_00.png` to `frame_05.png`, `steps.png` and
`poster.png` (2160x2880).

- **Layer order, from the back:** background, blur, title, subject. If the blur is above the title, the word disappears.
- **Subject:** heavy at the top, thin at the bottom, with clear gaps between the strands. Ask for a transparent
  background: plain white works too, but can leave pale specks between fine leaves. No blur of its own. If the blur is already in the image, step 5 has nothing to add.
- **The background is not in the picture.** The darkest petal is about `521051`, which is still too bright. Pick it, then drag it
  down until it is almost black.
- **`--blur`** takes three shades of the subject: dark, middle, light.
- **Keep the sides dark.** They frame the poster. A blur from edge to edge starts to look like a curtain.
- **Word:** 4 or 5 letters with thick strokes. Thin letters get lost behind the strands.
- **Thick subjects hide the word.** Name those letters in `--behind` and they come to the front. Then use `--strand` to bring one or
  two thin parts back over them, so it still looks woven: a list of points along the strand, in pixels of your image.
- **Letter spacing:** `--gaps=-22` pulls the second letter closer to the first (F and A look too far apart without it).

| Word | Subject | `--bg` | `--title` | `--blur` | Extra |
|---|---|---|---|---|---|
| HUSH | Wisteria | `1A0222` | `F8DBFF` | `782FA8 AE58DC D994EE` | |
| WILD | Fern | `03160C` | `E2FFC9` | `1C6B16 5DBB1E B8F25A` | |
| FLOW | Betta fish | `05042A` | `DCEBFF` | `1B2FB8 4A6CF5 B9B4FF` | `--behind FLOW`, two `--strand` |
| DRIFT | Jellyfish | `021A1C` | `D3FFF0` | `0B6B66 25B49C A6F2CF` | `--size .95 --dy 46 --behind RIF`, two `--strand` |
| FALL | Parachute | `22030A` | `FFD9D2` | `8E0A1C E0202F FF7566` | `--gaps=-22` |
| RAIN | Storm cloud | `101216` | `F2F4F8` | `4A4F59 8E95A3 E4E8F0` | |
| LIFT | Kite | `230A02` | `FFF0C4` | `9A3206 F07A18 FFCB55` | `--gaps=0,0,-14 --behind IF` |

**Same look by hand** (Photoshop, or Photopea, which is free in the browser): step 4 = drag the title under the subject, and give
the subject a drop shadow. Step 5 = duplicate the subject, Filter > Blur > Motion Blur, angle 90, as long as it goes, then stretch
the copy down to the bottom of the page and drag it under the title. Too faint? Duplicate the blurred layer.

## The glass look

<img src="examples/glass/steps.jpg" width="70%">

A flat serif title in front, and square glass over everything behind it, so the subject breaks into tiny mirrors. No halftone.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | It fills the page and runs off the edges |
| 02 | Make the title huge, in a bold serif | Playfair Display, edge to edge, just below the middle. Behind the subject for now |
| 03 | Take your colours from the subject, and darken the background | Background = its main colour, darkened until it is almost black. Title = a very light tint of it, or its small bright colour |
| 04 | Bring the title in front, and add a soft shadow | The shadow falls up and to the right, so the word lifts off the page |
| 05 | Add square glass over everything behind the title | Each square is a tiny pyramid: it moves the picture and catches the light. The title stays flat and sharp |

```bash
python3 scripts/glass_poster.py examples/glass/lily-cut.png --word VEIL --bg 230020 --title EFDFFC \
  --size 1.243 --dx -36 --dy 55 --turn 1.9 --track 26 --no-patch --number "NO. 31" --out out/veil
```

That command runs as it is: `lily-cut.png` is included. It writes `frame_00.png` to `frame_05.png`, `steps.png` and
`poster.png` (2160x2880).

- **Layer order, from the back:** background, subject, glass, shadow, title. Glass on top of the title makes the word hard to read.
- **Cover the whole page with the glass,** not only the subject. The plain background needs the squares too, just softer.
- **Subject:** one big, simple shape, one main colour and one small bright colour (a purple flower with a gold centre). Transparent
  background; if yours has none, run `cutout.py` first.
- **`--glass`** is the size of the squares. `0.65` is the one used here. Bigger looks blocky, smaller looks like fabric.
- **`--calm X,Y,R,K`** makes the glass gentler on one spot, in page pixels. Use it on an eye, or it turns into noise.
- **Dark subject:** `--gamma` below 1 lifts the shadows, `--gain` above 1 brightens it.
- **Word:** 4 or 5 letters.
- **`--glass-files`** also writes the two Photoshop files at the size you chose.

| Word | Subject | `--bg` | `--title` | Extra |
|---|---|---|---|---|
| VEIL | Calla lily | `230020` | `EFDFFC` | `--size 1.243 --dx -36 --dy 55 --turn 1.9 --track 26 --no-patch` |
| FLARE | Anthurium | `260004` | `FFEDB8` | `--size 1.176 --dx -44 --dy 14 --gamma 0.92 --gain 1.18` |
| VENOM | Viper | `03190A` | `EAF7C4` | `--size 1.207 --dx -9 --dy 114 --gamma 0.86 --gain 1.25 --calm 700,265,85,0.75` |
| POSE | Flamingo | `470C16` | `FFE6DE` | `--size 1.176 --dx -12 --dy 202 --gamma 0.98 --gain 1.1 --calm 425,385,80,0.8 --track 30 --no-patch` |
| PEARL | Oyster shell | `030830` | `EDF0FF` | `--size 1.076 --dx 4 --dy 30 --gamma 0.86 --gain 1.25 --calm 535,1158,125,0.7` |
| CREST | Cockatoo | `261A00` | `FFDD2E` | `--size 1.106 --dx -1 --dy -29 --gamma 1.08 --gain 1.02 --calm 690,610,85,0.75` |
| TIDE | Nautilus | `001D20` | `FFE3C9` | `--size 1.257 --dx 51 --dy -260 --gamma 0.9 --gain 1.18 --calm 385,430,190,0.6 --track 30` |

The last six are listed for their settings; make your own subjects with the prompt in `prompts/chatgpt-subject.md`, and nudge `--dx`
and `--dy` to fit.

**Same look by hand in Photoshop** (2160x2880 page). Unzip [glass/square-glass-photoshop.zip](glass/square-glass-photoshop.zip) first; it holds
the glass as two files.

1. Keep the title on its own layer at the top. Merge the subject and the background into one layer under it.
2. With that merged layer selected: Filter > Distort > Displace. Horizontal 40, vertical 40, Stretch To Fit, Repeat Edge Pixels. Pick
   `square-glass-map.psd`. The picture breaks into squares.
3. Put `square-glass-shine.png` right above that layer, fill the page with it, and set its blend mode to Overlay. Now each square catches
   the light.
4. Title shadow: a drop shadow that falls up and to the right (angle about -135), soft, in black.

## The ghost look

<img src="examples/ghost/steps.jpg" width="70%">

Two big copies of the subject stand behind it, one warm and one cool, both printed as halftone dots. The title runs across the
subject and changes colour where it leaves it.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | It fills most of the page, with room on both sides for the copies |
| 02 | Make the title huge, in a fat, heavy font | Archivo at its heaviest, edge to edge, across the subject. Plain black for now |
| 03 | Take your colours from the subject | Page and title = the cream of its trim. The ends of the word disappear into the page, and step 4 fixes that |
| 04 | Turn the letters dark wherever they leave the subject | Dark = the subject's main colour, almost black. Now the whole word reads. Small text on top |
| 05 | Put a big copy on each side, one per colour, and turn both into halftone dots | The two colours are the bright accents on the subject |

```bash
python3 scripts/ghost_poster.py examples/ghost/glove-cut.png --word CLASH --left F0262B --right 1C57D6 --ink 04103F \
  --width 795 --y 845 --word-y 770 --word-height 258 --lift 1.15 --number "NO. 38" --out out/clash
```

That command runs as it is: `glove-cut.png` is included. It writes `frame_00.png` to `frame_05.png`, `steps.png` and
`poster.png` (2160x2880).

- **Layer order, from the back:** page, left copy, right copy, subject, title. The copies are on Multiply, so they go dark where they cross.
- **Do not make the subject too big.** If it fills the page it hides the copies, and the last step looks small. `--width` is about 800 to 880.
- **Subject:** one dark, solid shape with two bright accents, one warm and one cool (a navy glove with red; a green helmet with pink and
  lime). Transparent background; if yours has none, run `cutout.py` first.
- **`--spread`** slides the copies further out, **`--copies`** makes them bigger, and **`--cell`** makes the dots bigger.
- **Word:** 4 or 5 letters. `--word-height 258` for five, 300 for four. Move it with `--word-y`, away from the part people need to see.
- **Black subject, black letters:** the ends of the word can blend into it. Make the subject narrower, so more of each end sits on the colour.

| Word | Subject | `--left` | `--right` | `--ink` | Extra |
|---|---|---|---|---|---|
| CLASH | Boxing glove | `F0262B` | `1C57D6` | `04103F` | `--width 795 --y 845 --word-y 770 --word-height 258 --lift 1.15` |
| CLAW | Lobster claw | `FF5A1F` | `12A596` | `06122F` | `--width 800 --word-y 860` |
| LOUD | Electric guitar | `E0161E` | `12B4C0` | `0E0E12` | `--width 930 --y 760 --word-y 930 --spread 230` |
| RACE | Motorcycle helmet | `FF1470` | `A3D010` | `05281A` | `--width 880 --y 770 --word-y 850` |
| FLASH | Vintage camera | `FFC20F` | `1470EE` | `0E0E12` | `--width 850 --y 770 --word-y 985 --word-height 258 --spread 350` |
| ROLL | Roller skate | `FF2486` | `FFD30A` | `2A0B47` | `--y 790 --word-y 770` |
| DUNK | Basketball | `FF6A0A` | `7E22B8` | `0E0E12` | `--y 790 --word-y 790` |

The last six are listed for their settings; make your own subjects with the prompt in `prompts/chatgpt-subject.md`.

**Same look by hand** (Photoshop, or Photopea, which is free in the browser):

1. Letters: make the title cream. Duplicate it, make the copy dark, and put it *behind* the subject. The cream one stays in front, with a
   clipping mask to the subject, so it only shows on it.
2. Copies: duplicate the subject twice, about a third bigger, and slide one left and one right, behind everything except the page.
3. Dots: make each copy black and white, then Filter > Pixelate > Color Halftone (radius about 24 on a 2160 px wide page, all four angles
   the same). Colour one warm and one cool with a Gradient Map from your colour to white, and set both layers to Multiply.

## The spin look

<img src="examples/spin/steps.jpg" width="70%">

An athlete in a place they don't belong: a cyclist in a laundromat, a goalkeeper in a china shop. One colour covers the whole photo, the
athlete stays a little lighter and stands in front of the title, and the room spins into motion blur around them.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | The photo fills the page and the athlete fills most of the lower part |
| 02 | Make the title huge, in a fat, heavy font | Dela Gothic One, edge to edge, over the empty ceiling and the top of the head. Plain black for now |
| 03 | Put one colour over the whole photo | Dark parts go to its darkest shade, light parts to its lightest. The athlete gets the same colour, a little lighter. Title = cream |
| 04 | Bring them in front of the title, and add small text that matches the scene | The head covers part of a letter and leaves a strong shadow on it |
| 05 | Add a radial blur, and set it to spin | The room blurs around the athlete's chest. The face stays sharp |

```bash
python3 scripts/spin_poster.py examples/spin/cyclist.jpg examples/spin/laundromat.jpg --cut examples/spin/cyclist-cut.png \
  --word SPIN --colour 2E7D5F --middle 565,770 --turn 760,700 --number "NO. 45" --top "WASH CYCLE" --top-right "1200 RPM" \
  --note "COLD WASH|HEAVY LEAN|DO NOT TUMBLE" --foot "LEAN 38 DEG|TYRES WET|NO BRAKES" --out out/spin
```

That command runs as it is: all three pictures are included. It writes `frame_00.png` to `frame_05.png`, `steps.png` and
`poster.png` (2160x2880).

- **You need two photos:** the scene, and the same room with the athlete removed. Ask ChatGPT to edit the first one, so the camera and
  the light stay identical (prompts in `prompts/chatgpt-subject.md`). Without the empty room, the blur smears the athlete into the wall.
- **`--cut` is optional.** Leave it out and `rembg` cuts the athlete out for you. Look closely at fingers, shoelaces and anything between
  the legs; fix those by hand if they matter.
- **`--colour`** is the middle shade, strong and not too light. Everything else is worked out from it.
- **Place it:** `--zoom` is how close you are, `--middle` is the photo pixel that lands in the middle of the page, and `--turn` is the
  photo pixel on their chest (found for you if you leave it out).
- **`--title-bottom`** should sit just below the top of the hair, so the head overlaps a letter without hiding it.
- **`--spin`** is 2.6 by default. Much more and nobody can tell where the athlete is, which is the whole joke.
- **Pale clothes look too bright?** Lower `--lighter` to 0.5.

| Word | Scene | `--colour` | Extra |
|---|---|---|---|
| SPIN | Cyclist, laundromat | `2E7D5F` | `--middle 565,770 --turn 760,700` |
| SAVE | Goalkeeper, china shop | `D2560F` | `--middle 592,789 --turn 640,820 --title-bottom 1170` |
| LATE | Sprinter, airport | `2A5CCB` | `--middle 600,770 --turn 650,660` |
| RUSH | Rugby player, library | `9A6236` | `--zoom 2.1 --middle 590,762 --turn 670,700` |
| LEAP | Hurdler, 1990s office | `7B44C4` | `--middle 540,765 --turn 620,740 --title-bottom 1040` |
| COOK | Boxer, diner kitchen | `CC2A20` | `--zoom 2.1 --middle 610,762 --turn 500,740` |
| SWISH | Basketball player, supermarket | `D09C06` | `--middle 535,788 --turn 660,760 --title-bottom 1090 --lighter 0.5` |

The last six are listed for their settings; make your own scenes with the prompts in `prompts/chatgpt-subject.md`. The numbers are for
photos of 1086x1448, the size ChatGPT gave us. The example posters also have small icons, which this script does not draw.

**Same look by hand** (Photoshop, or Photopea, which is free in the browser):

1. Stack three layers: the empty room, the title, and the athlete cut out on top.
2. Colour: put a Gradient Map on the room, from almost black, through your colour, to almost white. Give the athlete the same one with
   each colour a little lighter.
3. Shadow: duplicate the athlete, fill the copy with a very dark shade of your colour, blur it (Gaussian Blur, about 40 px on a 2160 px
   wide page), nudge it up and to the left, and clip it to the title.
4. Spin: on the room layer, Filter > Blur > Radial Blur, method Spin, amount about 5, with the centre on the athlete's chest. Do not
   blur the athlete's layer, so the face stays sharp.

## The rip look

<img src="examples/rip/steps.jpg" width="70%">

A living creature on one side of a torn page, its skeleton on the other, in exactly the same position. The rip cuts through the subject,
the title and the background at once.

| Frame | Step | What changes |
|---|---|---|
| 01 | Make the subject way bigger | The photo fills the page |
| 02 | Make the title huge, in a tall, heavy font | Anton, edge to edge, over the top of the head. Black on a light photo, white on a dark one |
| 03 | Take your colours from the subject | A dark one for the background, a bright one for the title |
| 04 | Bring the subject in front of the title, and add small text | The head covers the bottom of the letters. The title gets a worn print texture |
| 05 | Skeleton underneath, erase half of the top one, cover with a torn paper edge | A second page shows through, with its own two colours: pale background, dark title |

```bash
python3 scripts/rip_poster.py examples/rip/t-rex.jpg examples/rip/skeleton.jpg --mask examples/rip/t-rex-mask.png \
  --mask2 examples/rip/skeleton-mask.png --word BITE --page 1C5A34 --title C8FF00 --under B98A56 --ink 2B170A \
  --number "NO. 59" --label2 "66 MILLION YEARS LATER" --label2-at 1040,985 --out out/bite
```

That command runs as it is: the pictures and their cut-outs are included. It writes `frame_00.png` to `frame_05.png`, `steps.png`,
`poster.png` (2160x2880) and `torn-paper.png` (the torn edge on its own, transparent).

- **You need two pictures:** the living subject, and the same picture edited into a skeleton. Edit the first one, never make the
  second from scratch, or they won't line up (prompts in `prompts/chatgpt-subject.md`). They only have to match where the rip crosses them.
- **`--mask` and `--mask2` are optional.** Leave them out and `rembg` cuts both out for you. It handles ribs and teeth well. Eye sockets
  sometimes come out see-through; fill those in by hand.
- **`--side`** is the side that gets torn off: pick the side the nose points to. You keep the living eye, and the teeth turn to bone.
- **`--rip top,bottom`** is where the tear crosses the top and the bottom of the page (0 to 1080). Aim it just in front of the eye. `--seed` gives
  you another tear.
- **`--dy`** moves the subject down until about half of the title shows. `--size` below 1 is for heads that fill the whole photo.
- **The page underneath stays pale,** so the dark title and the small text are easy to read.
- **Small text** tells the story: ALIVE on one side, 66 MILLION YEARS LATER on the other. `--label2 "4,000|YEARS LATER"` makes two lines.

| Word | Subject | `--page` | `--title` | `--under` | `--ink` | Extra |
|---|---|---|---|---|---|---|
| BITE | T-rex | `1C5A34` | `C8FF00` | `B98A56` | `2B170A` | |
| BURN | Dragon | `7A0D10` | `FF5A1F` | `A79C94` | `3A0806` | `--dy 140 --rip 850,370` |
| SINK | Great white shark | `0B3C8C` | `35A7FF` | `7DB3AE` | `04252C` | `--dy 160 --side left --rip 250,690` |
| HISS | Cobra | `43188A` | `B56BFF` | `BF9C5C` | `1D0A3A` | `--dy 215 --rip 620,470` |
| FANG | Sabertooth | `7A2F04` | `FF8A00` | `AFA297` | `2B1003` | `--dy 140 --side left --rip 230,620` |
| TUSK | Woolly mammoth | `12587A` | `C9F4FF` | `A6DAEA` | `052A3A` | `--size 0.84 --dy 265 --rip 640,450` |
| HORN | Triceratops | `6B5503` | `FFE01A` | `A5AB7C` | `262203` | `--dy 150 --side left --rip 210,640` |

The last six are listed for their settings; make your own pairs with the prompt in `prompts/chatgpt-subject.md`. The numbers are for
photos of 1086x1448, the size ChatGPT gave us.

**Same look by hand** (Photoshop, or Photopea, which is free in the browser):

1. Make two pages of the same size. Page A: dark background, bright title, living subject in front. Page B: pale background, dark title,
   skeleton in front. Subject and skeleton sit in exactly the same spot, and so do the two titles.
2. Put page B underneath page A.
3. Add a mask to page A and paint half of it away with black, along a rough diagonal line. It can be messy.
4. Put a torn edge from [torn-paper/](torn-paper/) on top, so it covers the line. Each one is a transparent PNG with its shadow already
   in it. Turn it, flip it or stretch it until it fits.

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

Window version:

> How to make this. Make the subject way bigger. Make the title huge, in a fat, rounded font. Take your colours from
> the photo. Put the subject inside the letters, and add it again underneath. Then add a halftone effect that fades away
> from the subject, with shadows behind the letters. Repeat the steps and you get posters like these.

Split version:

> How to make this. Make the subject way bigger. Make the title huge, in a thick, blocky font, and slant it. Split the
> background into two colours from the subject. Duplicate the title, make it brighter, and slide it behind, so it looks cut
> out of the page. Then turn the bottom half of the subject into halftone, and add a glow behind it. Repeat the steps and
> you get posters like these.

Drip version:

> How to make this. Make the subject way bigger. Make the title huge, in a bold, slanted serif. Take your colours from the
> flowers, and darken the background. Bring the flowers in front of the title, and add a shadow so they lift off the page.
> Then duplicate the flowers, blur them straight down, and then slide that behind everything else. Repeat the steps and you
> get posters like these.

Glass version:

> How to make this. Make the subject way bigger. Make the title huge, in a bold serif. Take your colours from the flower, and
> darken the background. Bring the title in front of the flower, and add a soft shadow so it lifts off the page. Then add a
> square glass effect to everything behind the title, so the flower breaks into tiny mirrors. Repeat the steps and you get
> posters like these.

Ghost version:

> How to make this. Make the subject way bigger. Make the title huge, in a fat and heavy font. Take your colours from the glove.
> Then turn the letters into navy wherever they leave the glove, so you can read the entire word. Now put a big red copy on one
> side, and a big blue copy on the other, and then turn it into halftone dots. Repeat the steps and you get posters like these.

Spin version:

> How to make this. Make the subject way bigger. Make the title huge, in a fat, heavy font like Dela Gothic One. Put one colour over the
> whole photo, and keep the subject a little lighter. Bring them in front of the title, and add small text that matches the scene. Then
> add a radial blur, and set it to spin. Keep the face sharp. Repeat the steps and you get posters like these.
