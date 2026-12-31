# How to model a car by script

Numbers, order and traps, written down while the cars were made. Read "The table of lines" and "Looking for mistakes" in any case, the rest when you get there.

## The table of lines
The body is a `Body(stations, lines, nose, tail)` (`scripts/body.py`). Axes: **x right, y forward, z up, metres**, z = 0 is the ground, y = 0 halfway between the wheels. Right half only.

A **line** runs from nose to tail. The usual eight, from the middle of the roof outwards and down:

| line | what it is | what it does |
|---|---|---|
| `middle` | centre of bonnet, windscreen, roof, tail | the side view |
| `rail` | edge of the bonnet, then the windscreen pillar, then the edge of the roof | how wide the cabin is on top |
| `belt` | foot of the side window; in front the inner edge of the wing | how much the windows lean in |
| `shoulder` | the upper edge of the flank | the wing over the front wheel, the haunch over the rear one |
| `crease` | the widest line | light above it, shadow below it |
| `sill` | where the flank turns under; often the border of the second colour | how light the car stands |
| `skirt` | lower edge | |
| `floor` | middle of the underside | |

Each has 5 to 10 points `(y, x, z)`. **Names instead of y** (`'nose'`, `'cowl'`, `'header'`, `'roofend'`, `'tail'`) are the stations; `'cowl!'` with an exclamation mark makes a hard edge across the car there. `r` is the radius along the line (.007 crisp, .03 soft, .08 round), `crown` how far the panel to the next line swells. Extra lines are allowed, `parts.py` only asks for the names it uses (`rail`, `belt`, `shoulder`, `skirt`).

`nose` and `tail` are faces: `plan` is their outline from above `(x, dy)`, `lean` from the side `(z, dy)`, a third number is the radius of a real edge there, `until` the y where their shape has faded out.

**Rules that saved the most time**
- Few points. If a surface wobbles take points away, never add. The curves are smooth by themselves, but they swing beyond their points where the spacing jumps from narrow to wide.
- Lines that lie side by side must swing alike. A dent in a flank is nearly always one point of one line. Print the line: `B.at('shoulder', y)`.
- The skin over a wheel lies at least 5 cm above the tyre, or the arch cuts through the top. So with a .70 m wheel the shoulder is at .75 or higher there.
- **Give the lines shared stations of your own** near the ends and over the wheels (`'wing': 1.86, 'axle': 1.50, 'haunch': -2.05`) and use them in every line. They then swing alike, and no point slides into the nose where the plan bends back. (The body refuses two points on the same place and says which.)
- `lean` and `plan` made of hard points give taut panels; without radii they are splines and look like soap.
- The floor and the skirt need points between the wheels (`.45`, `-.45`), or they sag by centimetres there.
- Bodies of another kind: look at `starters/tourer` (long bonnet, fastback) and `starters/rally` (upright, steep tail). Hatch: bonnet .82 to .94, cowl at y .74, header at y .31, belt at .90, roof long, then the stations `'roofend!'` and `'deck!'` close together for the steep glass (`rear_window`). Off-roader: everything between belt and sill nearly upright, `r` small, crown small. Round and soft: `r` .04 to .09 on shoulder and crease, `lean` without hard points.
- Fixed positions of parts belong to a figure. After moving lines go through `body()` once: lamps, door line, windows, vents, second colour.

## Exact size
`flush(size=SIZE, axles=(FRONT, REAR))` brings the finished car to `SIZE`. Mirrors, wing, aerials and hooks do not count (`with aside():` for your own). `clearance` is the lowest point of all, so something that hangs too low lifts the car off its wheels, and an underside higher than `clearance` lowers it onto them. Look at "air above" and at "what reaches furthest" in the report, it names the part. The simplest cure is to set `clearance` to what the drawing has. More than about 6 % away from the drawing: change the lines as well, or the doors look stretched.

## Good numbers
- Sports car: wheel / height .63 to .70, width / height 1.8 to 2, wheelbase 3.8 to 4 wheels, glass the top 30 % of the height.
- Air above the tyre 15 to 25 mm on a low car, 60 to 90 on an off-roader. The tyre's face lies 10 to 30 mm inside the wing.
- Shut lines 4 to 5 mm wide. They run parallel to what lies beside them and end on another line or in an opening, never in a surface.
- Light lines 7 to 9 mm high; the dark gap must be wider than the line or two melt into one bar.
- A light bar deeper than 1 cm fills its whole box with white. 4 mm on a dark shelf looks like a lamp.
- Slats 3 to 10 cm apart, the front edge lighter than the hole. Black on black is nothing.

## Front and back are worth the same
What makes a front rich without making it loud, from the bottom up: a splitter with bolts and upright ends; a wide intake with depth, blades and one towing ring (two look like nostrils); small ducts outside it on their own facet; a thin body-coloured edge; a dark slot with a line of light; the lip of the bonnet; the lamps as deep boxes with something inside; a shut line with fasteners; vents where the air leaves.
The back in the same way: underbody fins, diffuser with a coloured insert and mesh, real exhausts, a panel line, the light, the deck with something glowing below, a blade.
One idea should come back everywhere. In the wedge it is the blade: lamps, intakes, deck, wheels, tail light.
Keep the big panels empty. Detail sits in openings, black parts and along edges.

The tourer's idea is a fine copper line, the rally's a square frame of light in a square box.

## The dusk recipe
The owner of this skill looked at all its cars and pointed at one: a petrol one in a dark room. What made the difference, in the order of its effect (see `starters/dusk/car.py`):
1. **The room.** `LOOK=night`: nearly black for the camera, a cold light from one side and a warm one from the other. The same car in flat grey light loses most of its charm.
2. **One deep metallic colour over black.** No second body colour. Below the sill and round the open back everything is black, so the coloured part looks thin and light. Deep means linear RGB of .004 to .15; bright paints look like plastic at night.
3. **Fuller surfaces.** `r` .016 to .026 and `crown` .006 to .020 on rail, belt and shoulder, so that one long highlight rolls over the haunch. Nose and tail keep their hard edges.
4. **Machinery you can look into.** Bent pipes that start and end somewhere, blued tips, brackets, ribbed blocks under the engine cover (`machinery` and `block` in that file).
5. **Few lights, thin ones.** A ring in the wheels (`RING`), a cold line on the lip, red lines that step down at the corners (`ribbon`), lamps with depth.
6. **One warm accent, only as an edge** of 2 to 5 mm: splitter, sill, fins, wing, the nut of the wheel.

## Openings
Always the same order, and `Shell.cutout` does it: piece out, painted edge 3 mm, hairline gap, black frame 9 mm, wall, floor, and something to see inside. Outlines are convex, drawn in the view where they are seen best. A point with x = 0 means the opening runs through to the other half.
Order in `body()`: arches, glass, openings, shut lines, things laid on top, `car.done(two=[...])`, `flush`.
Corners of shut lines are rounded by 3 cm; a third number in a point changes that, `(y, z, .10)`.
The second colour: `two=[[f, g], [h]]`, a list of areas, each a list of limits that all hold: `car.over('belt')`, `slant(a, b, SEEN['side'])` (left of the line from a to b), or your own `lambda V, A: V[:, 2] - .285`. Let its border run along a shut line, a crease or an opening.

## Looking for mistakes
Ask of every picture:
1. What looks like a **face**? Two glowing round things and something wide below. From straight ahead and from straight behind.
2. What **floats**, what looks like a **sticker**, what comes from nowhere? Every pipe starts and ends somewhere.
3. Splinters of the wrong colour at borders, black slits at corners, something poking up in a vent?
4. Is a surface **doughy**? Then the radii are too big, or a line swings.
5. Does anything look burnt out? Lights and white paint in the studio, thin bright edges in a game.
6. Shrink the picture to 200 pixels: is the figure still its own?
To look at one place from close by, add a camera to your `car.py`: `VIEWS = {'zoom': ((camera x, y, z), (looks at x, y, z), 95)}` and ask the studio for `zoom`.
Day light finds dents (`LOOK=day STYLE=clay`), stripes find kinks (`STYLE=zebra`), night finds holes, `belly` and `low` find what nobody looked at.

## The tools under the parts
Your own part is a function that takes the `Shell`: find the skin with `car.side(y, z)`, `car.top(x, y)`, `car.front(x, z)`, `car.back(x, z)` (points and normals), cut with `car.cutout`, hand in with `add(material, ...)`, on the middle line with `solo`. The work horses: `sweep` (an outline along a line), `loftm` (a body through sections), `plate` (a flat part with broken edges), `turned` (a lathe), `slat`, `bolt`, `tube`, `gauze`.
Materials: `PAINTED PAINT2 GLASS DARK METAL FAN` (gunmetal) `ACCENT TAIL HEAD AMBER NEON JET RING BLUED INK`.

- A colour that should be real metal (copper, gold): use it as `SECOND` and give `FINISH` a third word, `'chrome'` or `'metallic'`.
- Exact normals come from the formula, not from the polygons. Never use subdivision, bevel or boolean on the big surfaces.
- **Thin things vanish when cut.** `cut` looks only at the points of the net; `take` and `opening` cut side by side and do not miss.
- **A hollow outline** silently becomes a triangle; `sides_of` refuses it. Use two openings.
- **Parts on the middle line** handed in with `add` get a seam: use `solo`.
- The left wheel is the right one, turned: whatever hangs on it must be symmetric.
- A wheel is drawn lying flat at the origin, outer face up. A fourth number in `WHEELS` makes it wider.

## Triangles
The wedge has 116,000 in the body and 7,000 a wheel. About 45 % is painted skin with its edges, 25 % black parts, 15 % glass. A shut line costs about 1,000 a metre with its mirror image. For a phone or a crowd of cars leave out `underbody`, `engine_deck` and `studs`, and make the net wider: `Shell(B, step=.09)`.

## In a game
Its light is harder than the studio's: bright trims at least 4 mm wide, or they flicker. Two cars must differ in figure, not only in colour: shrink both to 200 pixels from behind. Glow colours turn paler than in the studio.
