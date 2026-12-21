# boxx-poster-glow-up

<p align="center">
<img src="examples/steps.jpg" width="80%" alt="Six frames of the Sour Losers poster: white start, subject bigger, huge black title, blue background with off-white title, bag in front of the letters with shadows and a header, and the halftone finish">
</p>

Any product or character image becomes a bold editorial poster in 5 steps:

1. Make the subject way bigger
2. Make the title huge, in a tall heavy font
3. Take your colours from the subject
4. Make the subject interact with the title, and add small text on top
5. Add a finishing effect: halftone, grain or neon glow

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

## Repeat the steps

<p align="center">
<img src="examples/sweet.jpg" width="15%"> <img src="examples/spicy.jpg" width="15%"> <img src="examples/fizzy.jpg" width="15%"> <img src="examples/salty.jpg" width="15%"> <img src="examples/frozen.jpg" width="15%"> <img src="examples/crunch.jpg" width="15%">
</p>

Subjects were made in ChatGPT with `prompts/chatgpt-subject.md`. The brands are made up.
