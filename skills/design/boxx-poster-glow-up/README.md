# boxx-poster-glow-up

<p align="center">
<img src="examples/steps.jpg" width="80%" alt="Six frames of the Sour Losers poster: white start, subject bigger, huge black title, blue background with off-white title, bag in front of the letters with shadows and a header, and the halftone finish">
</p>

Any product or character image becomes a bold editorial poster in 5 steps:

1. Make the subject way bigger
2. Make the title huge, in a tall heavy font
3. Take your colours from the subject
4. Make the subject interact with the title, and add small text on top
5. Add a finishing effect: halftone, grain, neon glow, a 3D box, a half-photo, half-halftone page, a blur that drips down the page, square glass, two halftone copies in two colours, a radial blur or a torn page

Ten looks, all built on the same 5 steps: [halftone](#run-it-yourself), [neon](#neon-version), [3D box](#3d-box-version),
[window](#window-version) (the subject inside the letters), [split](#split-version) (half photo, half halftone),
[drip](#drip-version) (blurred straight down the page), [glass](#glass-version) (broken into tiny mirrors),
[ghost](#ghost-version) (two halftone copies behind the subject), [spin](#spin-version) (one colour, and a room that spins)
and [rip](#rip-version) (torn in half, with the skeleton underneath).

```bash
npx skills add klawrenceboxx/boxx-skills --skill boxx-poster-glow-up
```

Or copy this folder into `~/.claude/skills/` (Claude Code) or `~/.agents/skills/` (Codex).

## Run it yourself

```bash
pip install pillow numpy opencv-python rembg onnxruntime
python3 scripts/cutout.py my-subject.png --out cut.png          # skip if already transparent
python3 scripts/colours.py cut.png                               # pick a background from a second colour
python3 scripts/poster.py cut.png --word SOUR --bg 3A64D6 --accent E8432B \
  --header "RIDICULOUSLY SOUR CANDY" --number "NO. 01" --out out/sour
```

`out/sour/frame_05.png` is the poster; `frame_00` to `frame_04` are the steps before it.

## Neon version

<p align="center">
<img src="examples/neon/steps.jpg" width="80%" alt="Six frames of the ROAR poster: white start, leopard bigger, huge black title, near-black background with a green title, the title in front as an outline, and the neon glow finish">
</p>

Dark background from the subject's darkest colour, title from its brightest accent, letters in front as an outline
only, then glow:

```bash
python3 scripts/poster.py roar_cut.png --word ROAR --bg 0B0809 --title 02FB8C --stroke --finish neon \
  --glow 02FB8C --halo F52A7B --lit none --dark 1A1014 \
  --header "COLD-PRESSED GINGER" --number "NO. 02" --max-w 1400 --max-h 1040 --bottom-pad 140 --out out/roar
```

<p align="center">
<img src="examples/neon/howl.jpg" width="13%"> <img src="examples/neon/buzz.jpg" width="13%"> <img src="examples/neon/croak.jpg" width="13%"> <img src="examples/neon/roar.jpg" width="13%"> <img src="examples/neon/bite.jpg" width="13%"> <img src="examples/neon/hiss.jpg" width="13%"> <img src="examples/neon/snap.jpg" width="13%">
</p>

In Figma: take the fill off the text and give it a stroke, then stack two or three 0-offset drop shadows in the same
colour (blur about 10, 25, 50), plus one big drop shadow in another colour on the subject image.

## 3D box version

<p align="center">
<img src="examples/box/steps.jpg" width="80%" alt="Six frames of the ONI poster: white start, red demon mask bigger, title stacked down the side, dark red background with a red title, mask in front of the letters with a thin box behind it, and the finish with a white outline, a deep box and halftone letters">
</p>

1. Make the subject way bigger
2. Stack the title down the side in a thick, heavy font
3. Take your colours from the subject: background from its shadows, title from its main colour
4. Put the subject in front of the title, with a thin box in the back and small text on top
5. Add a white outline, depth to the box, and a halftone on the letters

Try it now, the cut-out is included:

```bash
python3 scripts/box_poster.py examples/box/tora-cut.png --word TORA --title FF5A00 --bg 1E0A02 --edge 35E6EC \
  --number "NO. 04" --series "OBJECT SERIES" --out out/tora
```

`out/tora/poster.png` is the poster. Move the subject with `--dx`, size it with `--height`, and turn the box with
`--lean`. The rest is in [SKILL.md](SKILL.md#the-box-look).

<p align="center">
<img src="examples/box/tora.jpg" width="13%"> <img src="examples/box/ryu.jpg" width="13%"> <img src="examples/box/tako.jpg" width="13%"> <img src="examples/box/oni.jpg" width="13%"> <img src="examples/box/saru.jpg" width="13%"> <img src="examples/box/kuma.jpg" width="13%"> <img src="examples/box/neko.jpg" width="13%">
</p>

The names are Japanese: oni (demon), tora (tiger), ryu (dragon), tako (octopus), saru (monkey), kuma (bear), neko (cat).

## Window version

<p align="center">
<img src="examples/window/steps.jpg" width="80%" alt="Six frames of the GLOW poster: white start, green glass scarab bigger, huge rounded black title, dark green background with a mint title, scarab inside the letters and again underneath, and the halftone finish with a shadow behind the letters">
</p>

1. Make the subject way bigger
2. Make the title huge, in a fat, rounded font
3. Take your colours from the subject: background from its darkest shade, title from a bright one
4. Put the subject inside the letters, and add it again underneath, with small text on top
5. Add a halftone that fades away from the subject, with a shadow behind the letters

Try it now, the cut-out is included:

```bash
python3 scripts/window_poster.py examples/window/scarab-cut.png --word GLOW --title 7BF5AE --bg 00140A --dots 0E8A50 \
  --width 1066 --top 92 --dx 5 --number "NO. 10" --series "OBJECT SERIES  /  STAINED GLASS" --out out/glow
```

`out/glow/poster.png` is the poster. Move the subject with `--top` and `--dx`, and size it with `--width`. The rest is in
[SKILL.md](SKILL.md#the-window-look). The prompts for all six bugs are in
[prompts/chatgpt-subject.md](prompts/chatgpt-subject.md#window-set-glass-bugs-what-worked).

<p align="center">
<img src="examples/window/soar.jpg" width="13%"> <img src="examples/window/lurk.jpg" width="13%"> <img src="examples/window/dart.jpg" width="13%"> <img src="examples/window/glow.jpg" width="13%"> <img src="examples/window/coil.jpg" width="13%"> <img src="examples/window/buzz.jpg" width="13%"> <img src="examples/window/barb.jpg" width="13%">
</p>

## Split version

<p align="center">
<img src="examples/split/steps.jpg" width="80%" alt="Six frames of the HEAT poster: white start, orange habanero bigger, huge slanted black title, background split into red and yellow, a brighter copy of the title behind it, and the finish with halftone below the line and a glow">
</p>

1. Make the subject way bigger
2. Make the title huge, in a thick, blocky font, and slant it
3. Split the background into two colours from the subject
4. Duplicate the title, make it brighter, and slide it behind, so it looks cut out of the page
5. Turn the bottom half of the subject into halftone, and add a glow behind it

Try it now, the cut-out is included:

```bash
python3 scripts/split_poster.py examples/split/habanero-cut.png --word HEAT --title 8E1000 --top EE3C00 --bottom FFC000 \
  --cutout FF5A10 --dots C42200 --invert --number "NO. 17" --out out/heat
```

`out/heat/poster.png` is the poster. Your own subject can be on a plain white background: the script removes it. The colours
for all seven posters are in [SKILL.md](SKILL.md#the-split-look), and the prompt for the foods is in
[prompts/chatgpt-subject.md](prompts/chatgpt-subject.md#split-set-foods).

<p align="center">
<img src="examples/split/sweet.jpg" width="13%"> <img src="examples/split/zest.jpg" width="13%"> <img src="examples/split/flake.jpg" width="13%"> <img src="examples/split/heat.jpg" width="13%"> <img src="examples/split/ripe.jpg" width="13%"> <img src="examples/split/juice.jpg" width="13%"> <img src="examples/split/melt.jpg" width="13%">
</p>

## Drip version

<p align="center">
<img src="examples/drip/steps.jpg" width="80%" alt="Six frames of the HUSH poster: white start, purple wisteria bigger, huge black slanted serif title, near-black purple background with a pale title, flowers in front of the letters with a shadow, and the finish with the flowers blurred straight down the page behind everything">
</p>

1. Make the subject way bigger
2. Make the title huge, in a bold, slanted serif
3. Take your colours from the subject, and darken the background
4. Bring the subject in front of the title, and add a shadow so it lifts off the page
5. Duplicate the subject, blur it straight down, and slide that behind everything

Try it now, the cut-out is included:

```bash
python3 scripts/drip_poster.py examples/drip/wisteria-cut.png --word HUSH --bg 1A0222 --title F8DBFF \
  --blur 782FA8 AE58DC D994EE --number "NO. 24" --out out/hush
```

`out/hush/poster.png` is the poster. The colours for all seven posters are in [SKILL.md](SKILL.md#the-drip-look), and the prompt
for the subjects is in [prompts/chatgpt-subject.md](prompts/chatgpt-subject.md#drip-set-things-that-hang).

<p align="center">
<img src="examples/drip/wild.jpg" width="13%"> <img src="examples/drip/drift.jpg" width="13%"> <img src="examples/drip/fall.jpg" width="13%"> <img src="examples/drip/hush.jpg" width="13%"> <img src="examples/drip/flow.jpg" width="13%"> <img src="examples/drip/rain.jpg" width="13%"> <img src="examples/drip/lift.jpg" width="13%">
</p>

By hand (Photoshop, or Photopea, which is free in the browser): duplicate the subject, use Motion Blur at 90 degrees on the
copy, stretch it down to the bottom of the page, and drag that layer under the title.

## Glass version

<p align="center">
<img src="examples/glass/steps.jpg" width="80%" alt="Six frames of the VEIL poster: white start, purple calla lily bigger, huge black serif title behind it, near-black purple background with a pale title, title in front with a soft shadow, and the finish with square glass over everything behind the title">
</p>

1. Make the subject way bigger
2. Make the title huge, in a bold serif
3. Take your colours from the subject, and darken the background
4. Bring the title in front, and add a soft shadow so it lifts off the page
5. Add square glass over everything behind the title, so the subject breaks into tiny mirrors

Try it now, the cut-out is included:

```bash
python3 scripts/glass_poster.py examples/glass/lily-cut.png --word VEIL --bg 230020 --title EFDFFC \
  --size 1.243 --dx -36 --dy 55 --turn 1.9 --track 26 --no-patch --number "NO. 31" --out out/veil
```

`out/veil/poster.png` is the poster. The settings for all seven posters are in [SKILL.md](SKILL.md#the-glass-look), and the prompt
for the subjects is in [prompts/chatgpt-subject.md](prompts/chatgpt-subject.md#glass-set-one-colour-one-bright-accent).

<p align="center">
<img src="examples/glass/pearl.jpg" width="13%"> <img src="examples/glass/flare.jpg" width="13%"> <img src="examples/glass/tide.jpg" width="13%"> <img src="examples/glass/veil.jpg" width="13%"> <img src="examples/glass/pose.jpg" width="13%"> <img src="examples/glass/venom.jpg" width="13%"> <img src="examples/glass/crest.jpg" width="13%">
</p>

**Same look by hand in Photoshop** (2160x2880 page). Unzip [glass/square-glass-photoshop.zip](glass/square-glass-photoshop.zip) first; it holds
the glass as two files.

1. Keep the title on its own layer at the top. Merge the subject and the background into one layer under it.
2. With that merged layer selected: Filter > Distort > Displace. Horizontal 40, vertical 40, Stretch To Fit, Repeat Edge Pixels. Pick
   `square-glass-map.psd`. The picture breaks into squares.
3. Put `square-glass-shine.png` right above that layer, fill the page with it, and set its blend mode to Overlay. Now each square catches
   the light.
4. Title shadow: a drop shadow that falls up and to the right (angle about -135), soft, in black.

## Ghost version

<p align="center">
<img src="examples/ghost/steps.jpg" width="80%" alt="Six frames of the CLASH poster: white start, navy boxing glove bigger, huge black title, cream page with a cream title, letters turned navy where they leave the glove, and the finish with a red and a blue halftone copy of the glove behind it">
</p>

1. Make the subject way bigger
2. Make the title huge, in a fat, heavy font
3. Take your colours from the subject
4. Turn the letters dark wherever they leave the subject, so you can read the whole word
5. Put a big copy on each side, one warm and one cool, and turn both into halftone dots

Try it now, the cut-out is included:

```bash
python3 scripts/ghost_poster.py examples/ghost/glove-cut.png --word CLASH --left F0262B --right 1C57D6 --ink 04103F \
  --width 795 --y 845 --word-y 770 --word-height 258 --lift 1.15 --number "NO. 38" --out out/clash
```

`out/clash/poster.png` is the poster. The settings for all seven posters are in [SKILL.md](SKILL.md#the-ghost-look), and the prompt
for the subjects is in [prompts/chatgpt-subject.md](prompts/chatgpt-subject.md#ghost-set-dark-subject-two-bright-accents).

<p align="center">
<img src="examples/ghost/claw.jpg" width="13%"> <img src="examples/ghost/loud.jpg" width="13%"> <img src="examples/ghost/race.jpg" width="13%"> <img src="examples/ghost/clash.jpg" width="13%"> <img src="examples/ghost/flash.jpg" width="13%"> <img src="examples/ghost/roll.jpg" width="13%"> <img src="examples/ghost/dunk.jpg" width="13%">
</p>

**Same look by hand** (Photoshop, or Photopea, which is free in the browser):

1. Letters: make the title cream. Duplicate it, make the copy dark, and put it *behind* the subject. The cream one stays in front, with a
   clipping mask to the subject, so it only shows on it.
2. Copies: duplicate the subject twice, about a third bigger, and slide one left and one right, behind everything except the page.
3. Dots: make each copy black and white, then Filter > Pixelate > Color Halftone (radius about 24 on a 2160 px wide page, all four angles
   the same). Colour one warm and one cool with a Gradient Map from your colour to white, and set both layers to Multiply.

## Spin version

<p align="center">
<img src="examples/spin/steps.jpg" width="80%" alt="Six frames of the SPIN poster: white start with a small photo, a cyclist in a laundromat filling the page, huge black title, everything in one green with a cream title, the cyclist in front of the letters with a shadow and small text, and the finish with the room spun into motion blur">
</p>

1. Make the subject way bigger
2. Make the title huge, in a fat, heavy font (this one is Dela Gothic One)
3. Put one colour over the whole photo, and keep the subject a little lighter
4. Bring them in front of the title, and add small text that matches the scene
5. Add a radial blur, and set it to spin. Keep the face sharp

Try it now, the pictures are included:

```bash
python3 scripts/spin_poster.py examples/spin/cyclist.jpg examples/spin/laundromat.jpg --cut examples/spin/cyclist-cut.png \
  --word SPIN --colour 2E7D5F --middle 565,770 --turn 760,700 --number "NO. 45" --top "WASH CYCLE" --top-right "1200 RPM" \
  --note "COLD WASH|HEAVY LEAN|DO NOT TUMBLE" --foot "LEAN 38 DEG|TYRES WET|NO BRAKES" --out out/spin
```

`out/spin/poster.png` is the poster. For your own, you need the scene and the same room without the athlete: both prompts are in
[prompts/chatgpt-subject.md](prompts/chatgpt-subject.md#spin-set-athletes-in-unusual-places). The settings for all seven posters are in
[SKILL.md](SKILL.md#the-spin-look).

<p align="center">
<img src="examples/spin/save.jpg" width="13%"> <img src="examples/spin/late.jpg" width="13%"> <img src="examples/spin/rush.jpg" width="13%"> <img src="examples/spin/spin.jpg" width="13%"> <img src="examples/spin/leap.jpg" width="13%"> <img src="examples/spin/cook.jpg" width="13%"> <img src="examples/spin/swish.jpg" width="13%">
</p>

**Same look by hand** (Photoshop, or Photopea, which is free in the browser):

1. Stack three layers: the empty room, the title, and the athlete cut out on top.
2. Colour: put a Gradient Map on the room, from almost black, through your colour, to almost white. Give the athlete the same one with
   each colour a little lighter.
3. Shadow: duplicate the athlete, fill the copy with a very dark shade of your colour, blur it (Gaussian Blur, about 40 px on a 2160 px
   wide page), nudge it up and to the left, and clip it to the title.
4. Spin: on the room layer, Filter > Blur > Radial Blur, method Spin, amount about 5, with the centre on the athlete's chest. Do not
   blur the athlete's layer, so the face stays sharp.

## Rip version

<p align="center">
<img src="examples/rip/steps.jpg" width="80%" alt="Six frames of the BITE poster: white start with a small photo, a T-rex filling the page, huge black title, dark green background with a lime title, the head in front of the letters with small text, and the finish with the page torn in half to show the skeleton">
</p>

1. Make the subject way bigger
2. Make the title huge, in a tall, heavy font like Anton
3. Take your colours from the subject: dark for the background, bright for the title
4. Bring the subject in front of the title, and add small text
5. Ask AI to turn it into a skeleton in the exact same position, put that underneath, erase half of the top one, and cover the line with a torn paper edge

**Just want the torn paper?** Three transparent PNGs, shadow included: [torn-paper/](torn-paper/).

Try it now, the pictures are included:

```bash
python3 scripts/rip_poster.py examples/rip/t-rex.jpg examples/rip/skeleton.jpg --mask examples/rip/t-rex-mask.png \
  --mask2 examples/rip/skeleton-mask.png --word BITE --page 1C5A34 --title C8FF00 --under B98A56 --ink 2B170A \
  --number "NO. 59" --label2 "66 MILLION YEARS LATER" --label2-at 1040,985 --out out/bite
```

`out/bite/poster.png` is the poster. The prompts for all seven creatures and their skeletons are in
[prompts/chatgpt-subject.md](prompts/chatgpt-subject.md#rip-set-creatures-and-their-skeletons). The settings for all seven posters are in
[SKILL.md](SKILL.md#the-rip-look).

<p align="center">
<img src="examples/rip/burn.jpg" width="13%"> <img src="examples/rip/hiss.jpg" width="13%"> <img src="examples/rip/tusk.jpg" width="13%"> <img src="examples/rip/bite.jpg" width="13%"> <img src="examples/rip/sink.jpg" width="13%"> <img src="examples/rip/fang.jpg" width="13%"> <img src="examples/rip/horn.jpg" width="13%">
</p>

**Same look by hand** (Photoshop, or Photopea, which is free in the browser):

1. Make two pages of the same size. Page A: dark background, bright title, living subject in front. Page B: pale background, dark title,
   skeleton in front. Subject and skeleton sit in exactly the same spot, and so do the two titles.
2. Put page B underneath page A.
3. Add a mask to page A and paint half of it away with black, along a rough diagonal line. It can be messy.
4. Put a torn edge from [torn-paper/](torn-paper/) on top, so it covers the line. Each one is a transparent PNG with its shadow already
   in it. Turn it, flip it or stretch it until it fits.

## Repeat the steps

<p align="center">
<img src="examples/sweet.jpg" width="15%"> <img src="examples/spicy.jpg" width="15%"> <img src="examples/fizzy.jpg" width="15%"> <img src="examples/salty.jpg" width="15%"> <img src="examples/frozen.jpg" width="15%"> <img src="examples/crunch.jpg" width="15%">
</p>

Subjects were made in ChatGPT with `prompts/chatgpt-subject.md`. The brands are made up.
