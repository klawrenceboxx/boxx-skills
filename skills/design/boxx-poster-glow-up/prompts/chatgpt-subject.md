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

## Window set: glass bugs (what worked)

Attach `../examples/window/scarab-cut.png` (or your own first subject) and make one bug per message. Name the exact colour
range and ask for thick shapes, because thin legs and wings get lost inside the letters.

```
Using the attached scarab as the exact style reference, make a [BUG] in the same faceted stained glass with dark metal leading. All the glass is shades of [COLOUR], from very dark to very bright. [BODY DETAILS]. Seen from directly above, perfectly symmetrical, whole body in frame, filling the frame. Transparent background, no text, no shadow. Portrait 3:4, highest resolution.
```

| Word | Bug | Colour | Body details | Title | Background | Dots |
|---|---|---|---|---|---|---|
| GLOW | Scarab | Green | The reference itself | `7BF5AE` | `00140A` | `0E8A50` |
| SOAR | Butterfly | Blue | Wings fully open, large glass panes, legs hidden | `6FB4FF` | `000B24` | `1450C8` |
| COIL | Centipede | Orange | Thick body curled into a wide S that fills the frame, one large pane per segment, chunky legs (leave out "perfectly symmetrical") | `FF9A3D` | `1C0A00` | `C24A00` |
| BUZZ | Bee | Yellow | Big round body with bold light and dark stripes, wings spread wide, six legs | `FFD93B` | `171000` | `B88600` |
| BARB | Scorpion | Red | Wide body, two big open claws at the top, eight legs, tail curling to one side (leave out "perfectly symmetrical") | `FF5A62` | `1C0205` | `B3122A` |
| LURK | Spider | Purple | Large round body with big panes, eight thick legs spread wide | `B98BFF` | `10041F` | `6A2BC2` |
| DART | Dragonfly | Pink | Thick body, big eyes, four wide wings fully open | `FF7AC8` | `1D0216` | `B8167F` |

If one comes out too thin, reply: "Make the body thicker and the glass panes bigger."

To describe the finish to an image model instead of using the script:

```
Halftone fade around the subject: round dots, largest right against its edges and shrinking to nothing as they move away. Inside the letters, dots darker than the letter colour, like a soft shadow. Behind the small subject at the bottom, dots brighter than the background, like a round spotlight. Shade the subject itself with dots too. Flat colours only, no gradients.
```

## Split set: foods

Attach `../examples/split/habanero-cut.png` and make one food per message. The tilt matters: it has to follow the diagonal, from the
top right down to the bottom left.

```
Use the attached habanero as the style reference: same glossy, super-detailed food photography, same light from the top left, same angle. Make a [FOOD]. It leans from the top right down to the bottom left and almost fills the frame. [DETAILS]. Whole subject visible, nothing cropped. Plain white background, no shadow, no text. Portrait 3:4.
```

| Word | Food | Details |
|---|---|---|
| HEAT | Habanero | The reference itself |
| SWEET | Strawberry | Pointed end at the bottom left, green leaves at the top right |
| ZEST | Lemon | Stem and two green leaves at the top right |
| FLAKE | Croissant | Shiny golden layers, one end pointing at the bottom left |
| RIPE | Avocado half | Cut side facing the camera, the pit still in |
| JUICE | Bunch of grapes | Purple, water drops, a short green stem at the top right |
| MELT | Chocolate and nut ice cream bar | One bite at the top right, wooden stick at the bottom left |

Pick foods with at least two clear colours (a lemon and its leaf, an avocado and its pit). The page needs both.

## Drip set: things that hang

Attach `../examples/drip/wisteria-cut.png` and make one subject per message.

```
Use the attached image as the style reference: same level of detail, same light, same layout, same transparent background. Make a [SUBJECT]. The heavy part fills the top half, almost edge to edge. From it, 5 to 8 long, thin [STRANDS] hang down at different lengths, with clear empty gaps between them. The longest ones nearly reach the bottom of the image. Every strand is attached at the top, no floating pieces. Everything in sharp focus from top to bottom: no motion blur, no haze, no glow. Transparent background with clean edges, no shadow, no text. Portrait 3:4.
```

| Word | Subject | Strands |
|---|---|---|
| HUSH | Wisteria branch | Flower strands. The reference itself |
| WILD | Fern | Vines with small round leaves |
| FLOW | Blue betta fish, seen from the side | Long fins, plus two thin trailing ones |
| DRIFT | Teal jellyfish | Ruffled arms and thin tentacles |
| FALL | Red parachute, seen from below | Cords, plus two loose ribbons |
| RAIN | Storm cloud | Lines of raindrops (these can float) |
| LIFT | Orange silk kite | Ribbons |

This is a tidied-up template, not the word-for-word prompts behind the examples. If ChatGPT adds the blur anyway, ask for the same
image again with "remove all the motion blur, everything in sharp focus".

## Glass set: one colour, one bright accent

Attach `../examples/glass/lily-cut.png`. This prompt made all six subjects in one go. Swap the list for your own.

```
Use the attached flower as the style reference: same realistic detail, dramatic lighting, rich colour and level of polish.

Generate 6 separate images, vertical 3:4, one subject each. Never combine them.

1. FLARE: a glossy red anthurium flower with a bright yellow spike
2. VENOM: a coiled emerald green viper, head raised, with bright gold eyes
3. POSE: a coral pink flamingo, head and long curved neck only, with a black-tipped beak
4. PEARL: an open deep blue oyster shell with one glowing white pearl inside
5. CREST: a white cockatoo, head and shoulders, with a bright yellow crest fanned open
6. TIDE: a teal nautilus shell with a bright orange opening

Rules for all 6:
- One main colour plus one small, bright accent colour, as described.
- One big, simple shape that is easy to recognise at phone size.
- The whole subject is visible, with space around every edge.
- Clean, sharp edges.
- Transparent background, PNG. No black or white background.
- No text, shadow, glow, blur, glass or poster design.
```

If one comes back on black: "Same image, transparent background, change nothing else."

## Ghost set: dark subject, two bright accents

Attach `../examples/ghost/glove-cut.png`. This prompt made all six subjects in one go. Swap the list for your own: one dark main colour,
one warm accent and one cool accent each, because the two accents become the two halftone copies.

```
Use the attached boxing glove as the style reference: same realistic detail, studio lighting, rich colour and level of polish.

Generate 6 separate images, vertical 3:4, one subject each. Never combine them.

1. DUNK: a black basketball with one bright orange panel and one purple panel
2. LOUD: a black electric guitar body and neck, tilted, with a red pickguard and turquoise details
3. RACE: a dark green motorcycle helmet, three-quarter view, with hot pink and lime stripes and a solid dark visor
4. FLASH: a black vintage camera, front view, with a yellow stripe and a blue lens reflection
5. ROLL: a dark purple roller skate, side view, with pink wheels and yellow laces
6. CLAW: a dark navy lobster claw, upright, with bright orange tips and teal markings

Rules for all 6:
- One dark main colour plus the two bright accent colours described, and small cream details like the glove has.
- One big, solid shape that is easy to recognise at phone size.
- The whole subject is visible, with space around every edge.
- Clean, sharp edges.
- Transparent background, PNG. No black or white background.
- No logos, brand names, team marks, numbers or text.
- No shadow, glow, blur, dots or poster design.
```

If one comes back on black: "Same image, transparent background, change nothing else."

## Spin set: athletes in unusual places

Three prompts, in one chat. Each poster needs two images: the scene, and the same room without the athlete.

**1. The first scene** (this one made the cyclist, `../examples/spin/cyclist.jpg`):

```
Photorealistic sports photo, vertical 3:4. A road cyclist leans hard around a tight corner inside a narrow retro laundromat, between rows of round-door washing machines. Very low wide-angle camera close to the floor, front wheel near the lens, tilted horizon. Direct flash, film grain, wet tiled floor with reflections. A laundry basket partly blocks one bottom corner. Plain jersey, no logos. Whole rider and bike visible, with clear space above for a title. Everything sharp, no motion blur. No text.
```

**2. The rest of the set.** Attach the first scene, send this, then send one scene per message:

```
Use the attached photo as the style reference for a series called "athletes in unconventional places". I'll send one scene at a time. Make one image each time. Every image: photorealistic, vertical 3:4, very low wide-angle camera, tilted horizon, direct flash, film grain. One athlete in full action, coming toward the camera, whole body and equipment visible. The top third is plain ceiling or wall, kept clear for a title. One object partly blocks a bottom corner. Plain clothes in one bright colour. Everything sharp, no motion blur. No text, no logos. Use a different adult each time. Reply "ready" and wait.
```

| Word | Scene |
|---|---|
| SAVE | Goalkeeper diving in a narrow china shop |
| LATE | Sprinter in an airport terminal, a suitcase in the corner |
| RUSH | Rugby player charging through an old library, a stack of books in the corner |
| LEAP | Hurdler clearing a desk in a 1990s office, an office chair in the corner |
| COOK | Boxer punching toward the camera in a retro diner kitchen |
| SWISH | Basketball player in a supermarket aisle, a shopping cart in the corner |

**3. The empty room.** Send this right after each scene:

```
Edit that exact image. Remove only the athlete, everything they are holding, wearing or using, and their shadows and reflections. Rebuild the room behind them. Keep the camera, lighting, crop and everything else identical. Same size. No text.
```

Ask for a sharp photo every time: the blur is added later, and a photo that is already blurred can't be cut out cleanly.

## Rip set: creatures and their skeletons

One chat, one prompt. Paste it once, then type `inside` and `next` by turns. Each poster needs two images: the living creature, and that
exact image edited into a skeleton.

```
You're going to make 7 pairs of images with me, one image at a time. Each pair is a living creature, then its skeleton in the exact same position.

HOW WE WORK
- Start with creature 1, alive. Make one image, then stop.
- When I say "inside", edit that exact image into its skeleton.
- When I say "next", make the next creature, alive.

EVERY LIVING IMAGE
- Vertical 3:4, photorealistic, sharp, strong contrast, natural colours, no colour filter.
- The head is huge and fills the lower three quarters. Keep the whole head inside the frame. Leave the top quarter as background only.
- A real-looking place behind it, slightly out of focus.
- No text, no logos, no borders.

EVERY "INSIDE" EDIT
- Same camera angle, position, size, jaw opening and background. Only the creature changes.
- Remove all skin, fur, scales, muscle, tongue and eyes. Show its real skull and neck bones like a museum specimen, with empty eye sockets, natural openings, separate bones and fine cracks. The background shows through the gaps.
- It must not look like the living head recoloured as bone.

CREATURES
1. T-rex. Near side profile facing right, turned very slightly towards us. Head level. Eye-level camera. Jaws wide open. Dusty fossil dig site.
2. Dragon. Near side profile facing right, turned very slightly towards us. Chin slightly up. Eye-level camera. Jaws wide open, horns swept back, one eye visible. Dark red scales, no fire or smoke. Black lava field.
3. Great white shark. Three-quarter view facing left, snout tilted up. Low camera looking up at it. Mouth wide open, both rows of teeth visible. Underwater above a rocky seabed.
4. King cobra. Straight front view, body reared up, hood fully open. Mouth open, fangs visible. Ruined stone temple. For the inside, show the long thin ribs that spread the hood.
5. Sabertooth cat. Three-quarter view facing left. Snarling with the mouth wide open, both long fangs fully visible. Rocky cave.
6. Woolly mammoth. Straight front view, both long curved tusks inside the frame, trunk hanging down. Ice cliffs. For the inside, there is no trunk, because trunks have no bones.
7. Triceratops. Three-quarter view facing left, head lowered. All three horns and the whole frill inside the frame. Forest of giant ferns and redwoods.

Start with creature 1, alive.
```

- If a skeleton moves, or looks like the living head painted as bone: "Redo it from the living image. Keep the position exactly the same."
- Don't change the background in the same edit. One change at a time keeps the two pictures lined up.
- Leave the colours natural. The script adds the colour.
