# <Name of the project>: a new car

<What the car is for: a game, a render, a print. From where it is seen, and from how far away.> You design it and model it with a Python script for Blender.

## What the owner wants
<Their words, quoted. The feeling in one sentence.>
Not wanted: flat sheets folded once or twice, soft bubbly shapes, ordinary stock cars, a front or back that looks like a face, brand names, logos, words, anything goofy. <Add theirs.>
It must be told apart at a glance from: <cars that already exist, or delete this line>.
Size: <length / width / height / wheelbase in metres>.

## The references: look at all of them before you do anything
<cars/refs/..., the owner's own first. For front, side and back each.> For looking only: learn from them, copy none.
What yours must have:
1. **A believable car.** Real proportions, a cabin somebody could sit in, wheels at the corners filling real arches, haunches, thickness everywhere. Surfaces with tension, crisp lines where they meet.
2. **A front, a back and flanks of the same richness.** Put the pictures of front and back next to each other: neither may be the poorer one.
3. **One idea that comes back everywhere:** in the lamps, the intakes, the wheels, the light at the back.
4. **Openings with depth** that show something inside. **Shut lines** parallel to the shapes around them.
5. **Small parts with a job:** bolts, hinges, hooks, caps. Many, small, orderly.

## The checklist for the details
<One line for every detail in the close-ups.> Mechanical parts connect: every pipe starts and ends somewhere, everything hangs on a bracket.

## Colour
<Paint, second colour, one accent.> Red only for the rear light.

## The file: `<your folder>/car.py`
Look at `starters/wedge/car.py` for the form, not for the shape: yours comes from the references. It has
- `from parts import *`, then `PAINT, PAINT_TWO, SECOND, GLOW, FINISH, SIZE, WHEELS, LIMITS`
- `B = Body(...)`: the table of lines
- `body()`: everything but the wheels, `wheel()`: one wheel. Both start with `begin()` and end with `flush()`
- `VIEWS = {'name': ((camera x, y, z), (looks at x, y, z), lens in mm)}` if you need more cameras
Parts the shelf does not have: write them in your own file, as functions that take the `Shell`.

## How to work
Read `CRAFT.md` first. Write your idea in at most six lines at the top of `car.py`: the one gesture, the proportions, what front and back look like.
`python3 scripts/measure.py <your folder>` after every change, it must say ALL GOOD. `scripts/studio.sh <your folder> all` takes pictures and makes `pics/sheet.jpg`. Never start Blender another way: several at once can crash the graphics card.

## Stages, with a stop after each
**1, the bare body.** Lines, glass, arches, plain wheels, no details, `STYLE=clay`. At least six rounds, each next to the photographs. **Stop and report.**
**2, front and back**, both in the same stage, biggest things first. **Stop and report.**
**3, the rest:** flank, vents, doors, mirrors, wheels, roof, underside. **Stop and report.**
Report in at most 80 words: what you built, what the tape measure says, what you are honestly not happy with, and fresh pictures. Work only in your own folder. No git, do not open other cars.
