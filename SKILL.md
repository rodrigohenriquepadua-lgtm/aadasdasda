---
name: blender-car
description: Make a detailed 3D car in Blender by script, finished from every side - front, flanks, roof, back, wheels, underside - and built to exact measures. Starts from a finished car that is reshaped, or from an empty page with two independent designers. Use when someone wants a 3D car, a concept car, a vehicle for a game, a render, a print or a film, shows car pictures and says "make a car like this", or wants a car of a certain length, width and wheelbase.
---

# A car, from every side, to the millimetre

A car is a Python script (`car.py`) that Blender runs. No downloaded models, no textures: every line is geometry. The person you work for judges with their eyes and may never have seen Blender: use plain words, show pictures early, never ask them for coordinates.

**Files beside this one**
- `starters/`: finished cars to begin with, pictures in `images/starters.jpg`. `dusk`: the wedge in one deep colour over black, open back with machinery, glowing wheels; the look people like best. `wedge`: low supercar, fins and wing. `tourer`: long bonnet, fastback, calm. `rally`: small, upright, boxy, extra lamps
- `scripts/new.sh cars/mine [starter]`: copies a starter into a new car
- `scripts/measure.py cars/mine`: the tape measure, seconds, no Blender. Also measures a finished `.glb` and reads measures off a side photo
- `scripts/studio.sh cars/mine all`: pictures from all sides, blueprint, photo overlay, export. Settings at the top of `scripts/studio.py`
- `scripts/parts.py`: the parts shelf (lamps, intakes, splitter, vents, doors, mirrors, wing, lights, exhausts, diffuser, wheels, underbody). `grep -A1 '^def' scripts/parts.py` lists them all with one line each. `scripts/body.py`: the body from a table of lines. `scripts/kit.py`: the tools under both
- `CRAFT.md`: how to get good surfaces and what goes wrong. **Read it before you change the lines of a body**
- `brief.md`: only for the long way

Work in the owner's project, one folder per car (`cars/mine/car.py`), photos in `cars/refs/`, outside git. Never write into this skill's folder.

## Which way?
- **The quick way** (default): reshape a starter. For almost every wish. New colours and a new size take minutes. A figure of its own took two fresh agents about 25 minutes and 280,000 tokens each, ten to twelve rounds of pictures. Tell the owner that before you begin.
- **The long way**: two designers from an empty page. Only when the owner wants a body no starter can become, or asks for the best that is possible. Say what it costs first: hours and several hundred thousand tokens.

# The quick way

**1. Understand the wish.** Photos and one sentence are enough. Missing something that matters? Ask one question, not five; otherwise choose and say what you chose. Look at every photo at full size and write down in six lines what makes it: the one gesture, the proportions, where the light sits, what front and back look like. Learn from photos, never copy a real car: no brands, no logos, no badge shapes.

**2. Copy and set the numbers.** `scripts/new.sh cars/mine tourer`, the starter whose *proportions* are nearest (mid engine and low: dusk or wedge; bonnet in front, two or four doors: tourer; upright, hatch, off-roader, van: rally). Then the top of `car.py`:
- `SIZE`: length, width, height, wheelbase, clearance, wheel, in metres. The car is built to these numbers exactly. The stretch goes into doors, cabin and overhangs, never into wheels and arches. Real cars to compare: city car 3.6 / 1.65 / 1.50 / 2.40, hot hatch 4.25 / 1.80 / 1.44 / 2.60, sports car 4.5 / 1.90 / 1.25 / 2.55, supercar 4.6 / 2.00 / 1.12 / 2.68, saloon 4.9 / 1.88 / 1.44 / 2.95, grand tourer 4.75 / 1.95 / 1.30 / 2.90, off-roader 4.6 / 1.95 / 1.85 / 2.75 (length / width / height / wheelbase).
- **No colours or mood given? Use the dusk recipe** (`CRAFT.md`, "The dusk recipe"): one deep metallic colour over black, one warm accent on thin edges only.
- `PAINT`, `PAINT_TWO`, `SECOND`, `GLOW`, `FINISH`: names from `COLOURS` in `parts.py` or linear RGB. `PAINTS=graphite/copper/lime/mint scripts/studio.sh cars/mine front` tries colours without changing the file.
- A side photo to match? `python3 scripts/measure.py photo ...` turns its pixels into metres.

**3. Change the figure.** Colours alone do not make a new car. In this order, a picture after each:
  a. **the lines** of the body: roof, bonnet, shoulder, waist, tail height (`CRAFT.md`, "The table of lines"). More than 6 % off the starter in `SIZE` means the lines have to change too;
  b. **the front**: outline and kind of the lamps, light line, intake, ducts, splitter;
  c. **the back**: light, deck, diffuser, exhausts, wing or none;
  d. **the flank**: door line, side intake, vents, where the second colour runs;
  e. **the wheels**: `wheel_iris`, `wheel_blades`, `wheel_turbine`, `wheel_pairs` (calm), `wheel_box` (rally), or your own.
  Leave parts out boldly: a calm car needs neither wing nor side intake.

**4. Check, every time.** `python3 scripts/measure.py cars/mine` must say ALL GOOD. Then `scripts/studio.sh cars/mine all` and look at the sheet. Before you show it to anyone as finished, also:
  - `close` and `RES=1500x844`: go through the list "Looking for mistakes" in `CRAFT.md`
  - `STYLE=zebra scripts/studio.sh cars/mine front,rear`: stripes run through without kinks
  - front and back next to each other: is one of them poorer? Then that is where you go on.

**5. Show and listen.** Bright light is for finding mistakes, the dark studio for showing: `LOOK=night RES=1600x900 scripts/studio.sh cars/mine hero,rear`. Add `side`. Say what you chose and what you are not happy with. Short remarks ("the nose is too thick") are the best thing that can happen: turn each into a number and show it again.

**6. Hand over.** `EXPORT=car.glb scripts/studio.sh cars/mine blueprint` (`.glb` for games and the web, `.fbx`, `.obj`, `.stl` for printing, `.blend` to go on by hand). Measure the file itself: `python3 scripts/measure.py cars/mine/car.glb`. In the file every material is one object, and each wheel hangs on its own `wheel_front_left` ... point, ready to roll. Final pictures: `LOOK=night RES=2400x1350 N=96 scripts/studio.sh cars/mine hero,rear`.

# The long way

For a car of its own from the first line.
1. **References.** 3 to 5 photos from the owner, about 20 more in the same spirit if you can search. Front, side and back of each: a car that was only ever seen from one side ends up poor on the others. Write down what they have in common.
2. **Two designers, same brief, different emphasis.** Fill in `brief.md` as `cars/BRIEF.md`. Start two subagents, each with its own folder and **stage 1 only**. No subagents? Make both bodies yourself, without looking back at the first. Fresh designers on purpose: reworking an old model over and over makes it look a little weird.
3. **Bare bodies first: the most important stop.** `STYLE=clay`, next to the photos. Send corrections as a numbered list, one more round, then the owner picks **one**. The shape is cheap to change now and expensive later.
4. **Details, front and back alike**, then flank, wheels, underside. Same designer, a stop after each.
5. Check and hand over as in the quick way.

# What did not work
- **Detailing only the side that is seen most.** The first two cars were a feast from behind and plain from the front.
- **Pushing an existing model further and further.** Start from the lines again instead.
- **"A few big surfaces, remove what you can"** as a brief: one sheet of metal, folded twice.
- **No reference photos**, or judging only finished cars.
- **Trusting pictures alone.** The tape measure found a wheel house inside a tyre that no picture had shown.
- **Several Blenders at once.** They can run the graphics card out of memory; `studio.sh` waits its turn.
- **Losing work to a usage limit.** Everything is on disk: look at the files, then go on.
