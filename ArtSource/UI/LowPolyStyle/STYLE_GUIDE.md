# One More Cast low-poly icon / UI style
Approved by Seth 2026-12-31 (icons). Use it for new icons and UI art without asking for the description again.
Still show a mockup and get approval before anything goes into the game.
Generator and exact numbers: `lowpoly_icons.py` (needs Python, numpy, Pillow). Output: `Icons/*.png`.
Reference sheets: `../StyleMockups/mockup_icons_lowpoly_v3.png`, `../StyleMockups/mockup_icons_scales_colors.png`.
Matches the look of the game's low-poly (PolygonPirates) art. Shapes are original; do not trace other packs.

## Look
- Low-poly 3D forms: few, hard flat facets. No outlines, gradients, painted texture, stitching or rivet detail.
- Viewed **straight on** (no tilt or turn). Depth comes from chamfered edges.
- Every solid is an extruded polygon with a chamfered rim; flat faces fan from the centre (slightly raised) so facets catch light.
- Round things are polygons (6-12 sides). Handles and shackles are 6-7 sided tubes.
- One light from the upper left front: top/left bevels bright, bottom/right bevels dark. Faces nearly flat colour.
- Chunky, simple silhouettes. Few parts, one focal detail (buckle, keyhole, latch). No decorative emblems unless asked.
- Parts that belong together sit flush (lid and base share a width, no gaps).
- Transparent background. Must read at 36 px.
- Avoid accidental faces (two dots over a bar).

## Palette (RGB)
- Teal (scales, currency): 46,158,166 / light 92,194,196 / dark 24,100,112
- Gold (lock, buckles): 245,190,50 / light 255,214,80 / dark 214,150,36
- Leather: canvas 176,116,66 / shade 150,96,54 / flap 196,136,80 / strap 108,70,46
- Blue (cooler): 62,156,208 / light 96,184,226
- White 236,238,240. Steel 196,204,214. Dark 66,60,72

## Render
- 1600 px render, downsampled to 512 (Lanczos), orthographic, subject fills about 86%.
- Shading: face colour x (0.56 + 0.56 x max(0, normal . light)), light = (-0.45, 0.65, 0.6).

## Decisions so far
- Currency icon = cluster of overlapping fish scales, all teal. It replaces the gold fish coin.
- Bag: top handle, single centre strap and buckle. No side straps or pockets.
- Cooler: no fish on the front; base flush with lid.
- Not yet decided: whether frames, buttons and panels move to this style (Seth is considering it).

## Game color baseline (Seth, 2026-12-31: use for ALL UI so it matches the level)
Sampled or matched from in-game screenshots of the pier. Prefer these over the earlier wood/cream values above.
- Deck wood 176,123,72 / 184,132,78 / 164,114,70; shaded 128,87,58; dark 80,56,41; near black 52,40,38
- Rope 226,216,198 / 202,190,170
- Parchment / sunlit sand 233,213,176; slot fill 196,162,118
- Ship's-wheel teal 38,128,146; rust red-orange 170,68,40; brass 204,152,58
- Text 60,38,30
- Plain round bolts/studs on frame corners look amateur to Seth; do not use them.

## Frames and panels (Seth, 2026-12-31; supersedes the color baseline and "raised centre" for UI frames)
- Board, card, block and button faces are FLAT, like the pier boards. No raised or faceted centres; depth comes from the chamfered edge only.
- Darker, higher-contrast wood: 134,84,45 / 142,91,49 / 124,77,42; block/slot rim 92,57,34; darkest 52,32,22
- Parchment 224,200,157; slot fill 178,142,100; teal 28,108,124; rust 146,50,30; brass 196,142,46; text 48,28,20
- Frame corners: carved wood block with an inlaid teal diamond (chosen over rope post and iron strap).
- Current inventory mockup: `inventory_mockup.py` -> `../StyleMockups/mockup_inventory_lowpoly_v2.png`

## Frame shape reference (Seth, 2026-12-31)
- Frames are broken boards modelled on `SM_FH_Props_BrokenBoards_Type2_Color1`: slanted / pointed / split ends, bites out of edges, gaps over a dark backing.
- No dark triangle cracks or creases on board faces.
- Divider: one long splintered plank (option A).
- No studs or bolts anywhere, including the title plaque.
- `inventory_mockup.py` draws stylised boards; `inventory_mockup_realboards.py` uses the mesh's own shapes (reads a GLTF export of it). Which one is final: awaiting Seth.

## Chosen look (Seth, 2026-12-31; latest)
- Border: the real board shapes from the GLTF. Divider: the stylised long splintered plank (`divider.json`).
- Title plaque, Scales card, catch bonus card and close button are beaten too: uneven corners and edges with a few V bites, no cracks.
- `inventory_mockup.py` is the current mockup (`gl.py` reads the board GLTF) -> `../StyleMockups/mockup_inventory_beaten.png`.

## How to break wood (Seth, 2026-12-31)
- Lightly. A card or block is ONE piece of wood: straight edges, one snapped corner, one to three wide shallow V chips.
- Break only the wood rim. The inner parchment or raised face stays clean.
- No edge wobble, no narrow deep notches (bevels cross and look like glitching geometry), no separately broken inner and outer layers.
- Corner blocks and the close button block follow the same rule.

## Corrections made and why (2026-12-31) - avoid repeating these
| Tried | Seth's problem with it | Do instead |
|---|---|---|
| Angled, tilted icons | Wanted them straight on | Straight-on view |
| Backpack with two buckles over a bar | Looked like a face; side straps/pockets read as handles | One strap and buckle, top handle only |
| Fish emblem on the currency coin and cooler | Currency should be scales, cooler plain | All-teal overlapping scales; no decoration unless asked |
| Cooler lid wider than base with a gap | Did not sit together | Flush, same width |
| Plain round bolts on frame corners and plaque | Looked like amateur Blender | Carved wood block with teal diamond; no studs |
| Lighter, warm-pale wood | Wanted deeper colour and more contrast | The darker frame palette above |
| Raised, faceted board faces | Pier boards are flat | Flat faces, chamfered edges only |
| Dark triangle cracks on boards | Did not want marks on faces | None |
| Invented broken-board shapes | Wanted an exact match to the pier | Use the real board mesh shapes (GLTF) |
| Heavily chipped cards, wood and parchment chipped separately | Looked like glitching, self-overlapping geometry; breaks did not belong to the object | Light breaks in one piece of wood, clean centre |
| Dark backing strip behind the broken boards | Did not want a frame showing through the breaks | No backing; gaps show what is behind |

## How Seth likes to work on art
- Mockup first, several options when something is a matter of taste, each labelled; recommend one. Change only what was asked.
- Nothing goes into the game until he approves it. Use his own game assets (mesh, fish images, colours) as the reference.
- Show a close-up when the change is small.

## Final inventory look (Seth, 2026-12-31)
- Slots stay CLEAN: worn-edge and scratched versions were tried and turned down.
- Approved reference: `../StyleMockups/mockup_inventory_final.png` (default output of `inventory_mockup.py`). Not yet built in game.

## Built (2026-12-31)
- Title and catch bonus card are tilted 2 degrees (title anticlockwise, bonus clockwise), lettering too. Render: `inventory_mockup.py A clean tilt`; textures: `export_inventory_textures.py`. The inventory in game uses these.

## Slots (Seth, 2026-12-31, overrides the low-poly slot)
- Item and bait slots keep the earlier kit art (`slot_normal`, hover, pressed). He likes it better than the low-poly slot.
