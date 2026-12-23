# Making subjects with ChatGPT

The poster needs one image: a hero character in the centre, a sidekick in front at the lower left, and a few
small pieces on the ground at the lower right overlapping the hero a little, on plain white with soft ground
shadows. Attach `../examples/style-reference.png` (or your own first subject) to every prompt so the set
matches. One prompt per message, one image back.

## Template

```
Use the attached image as the style reference: the same claymation look, textures, lighting, camera angle, soft ground shadows and layout. Make a new trio in the same arrangement. Hero, centre: <a [colour] [pack/product] character, what spills out of its top, the brand name "[NAME]" on a [shape] label, its face and expression, arm pose>. Sidekick, in front of its lower-left corner: <a [small snack] character and its expression>. Bits, on the ground in front of its lower-right corner and overlapping it a little: <two or three small pieces and crumbs>. The [pack]'s [colour] is the dominant colour. Leave space above the subject. Plain white background, soft ground shadows only, no floor line, no props or text other than the brand name on the pack. Landscape 4:3.
```

## The set used in the examples

| Word | Hero | Sidekick | Bits |
|---|---|---|---|
| SOUR | Red bag "SOUR LOSERS", eyes squeezed shut, puckered lips | Fuzzy green sour gummy, screaming | Sugared ring and cube |
| SWEET | Pink cotton candy bag "SUGAR CRUSH", heart eyes | Melting swirl lollipop | Heart gummies, sprinkles |
| SPICY | Hot chip bag "HOT MESS", sweating, steam from its sides | Crying red chili | Red-dusted chips |
| FIZZY | Lime soda can "BURP!", cheeks puffed | Hiccupping cola-bottle gummy | Cola gummies, bubbles |
| SALTY | Teal pretzel bag "STILL MAD", arms crossed | Side-eyeing pretzel knot | Pretzel sticks, salt |
| FROZEN | Cyan freezer-pop bag "BRAIN FREEZE", frosty brows | Shivering ice cube | Ice shards, melt puddle |
| CRUNCH | Yellow cereal box "LOUD MOUTH", mid-chomp | Startled frosted cereal loop | Cereal loops, crumbs |

## Before you use an image

- Same look and light as the reference.
- The hero is centred and the biggest, with its face in the upper half.
- One colour dominates the hero. The background will come from a different colour, so make sure the
  sidekick or label has one.
- Nothing touches the edges of the image.

## Neon set: creatures (what worked)

Long prompts with a product in each hand came back messy. What worked: attach a bare version of the first subject
(no props, `../examples/neon/style-reference.jpg`) and keep the prompt short. Products aren't needed for the
smaller posters in a grid.

```
Use the attached image as the style reference: same hand-inked screenprint style, thick black lines, flat colour, grainy texture, same pose (chest up, roaring, paws up, body running off the bottom). Make a new creature: a [ANIMAL]. Main colour [COLOUR], with [NEON COLOUR] eyes as the only accent. Plain white background, nothing touching the top or sides, no text. Landscape 4:3.
```

| Word | Creature | Main colour | Eyes (the neon) |
|---|---|---|---|
| HOWL | Wolf | Steel blue | Neon yellow |
| BUZZ | Bee | Honey yellow | Electric blue |
| CROAK | Toad | Swamp green | Hot orange |
| BITE | Shark | Teal | Hot pink |
| HISS | Cobra | Purple | Acid yellow |
| SNAP | Crocodile | Chili red | Lime green |

In the poster the eye colour becomes the glowing title and the main colour becomes the glow behind the creature.

## Box set: masks (what worked)

Asking for "a tiger mask" gave ordinary animal heads. What worked: give the set names, say they belong to one collection,
and let ChatGPT choose the colours. Attach `../examples/box/style-reference.jpg` (or your own first mask), then type
"next" for each one.

```
The attached mask is called ONI. Make 6 more masks from the same collection, as 6 separate images, one mask per image. Don't combine them.

Their names are TORA, RYU, TAKO, SARU, KUMA and NEKO.

Each one is a Japanese demon mask inspired by its name, not a realistic animal head. Same artist, same glossy cracked-glaze porcelain, same carved swirls, same fierce expression, same angle facing left. You choose the colours, but every mask must be a different colour and none of them red.

Whole mask visible with empty space on all sides, nothing cropped. Plain white background, no text, no shadow, no outline.

Make TORA now. When I say "next", make the next one.
```

| Word | Title | Background | Edge |
|---|---|---|---|
| ONI | `FF1503` | `230204` | `35E6EC` |
| TORA | `FF5A00` | `1E0A02` | `35E6EC` |
| RYU | `12C96F` | `02150C` | `F2B632` |
| TAKO | `2437FF` | `03052A` | `FF7A6B` |
| SARU | `D3189B` | `1D0218` | `F3BE6A` |
| KUMA | `FFB400` | `1D1002` | `35E6EC` |
| NEKO | `FF1C66` | `25030F` | `35E6EC` |
