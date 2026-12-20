# boxx-poster-glow-up

<p align="center">
<img src="examples/steps.jpg" width="80%" alt="Six frames of the Sour Losers poster: white start, subject bigger, huge black title, blue background with off-white title, bag in front of the letters with shadows and a header, and the halftone finish">
</p>

Any product or character image becomes a bold editorial poster in 5 steps:

1. Make the subject way bigger
2. Make the title huge, in a tall heavy font
3. Take your colours from the subject
4. Put the subject in front of the letters, with shadows and small text on top
5. Add a halftone down the page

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

## Repeat the steps

<p align="center">
<img src="examples/sweet.jpg" width="15%"> <img src="examples/spicy.jpg" width="15%"> <img src="examples/fizzy.jpg" width="15%"> <img src="examples/salty.jpg" width="15%"> <img src="examples/frozen.jpg" width="15%"> <img src="examples/crunch.jpg" width="15%">
</p>

Subjects were made in ChatGPT with `prompts/chatgpt-subject.md`. The brands are made up.
