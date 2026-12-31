<div align="center">

# 🏎️ blender-car-skill

**Say what car you want. Get a detailed 3D model, finished from every side and built to the millimetre.**

**[Work In Progress]**

> Renderizar no GitHub sem instalar nada: veja [RENDERIZAR.md](RENDERIZAR.md).

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Claude Code skill](https://img.shields.io/badge/Claude%20Code-skill-C4562F.svg)
![Blender](https://img.shields.io/badge/Blender-Python-E87D0D.svg?logo=blender&logoColor=white)
![No textures](https://img.shields.io/badge/textures-none-2ea44f.svg)

</div>

![A deep petrol supercar in a dark room, lamps and wheel rings glowing](images/hero.jpg)

A skill for [Claude Code](https://claude.com/claude-code). You write one sentence, or drop in a few photos. Claude shapes the car, Blender builds it, a tape measure checks it. You never have to open Blender, and you get a clean model for your game, film, render or 3D print.

```
/blender-car  A calm electric grand tourer, long bonnet, dark green with copper details. 4.75 m long.
```

## Good from every side

![The same car from the front, straight ahead, the side, the back, straight behind and above](images/all-sides.jpg)

Front, flanks, roof, engine bay, wheels, even the underside. Every line is real geometry: lamps with something inside, vents with blades, shut lines with depth, bolts with six sides. No textures, no downloaded models.

![Close-ups: lamps, wheel, tail with exhausts, engine bay, nose, flank](images/close-ups.jpg)

## Measured, not guessed

![Blueprint of the wedge: four drawings with all measures](images/blueprint-wedge.jpg)

You name the size, the car is built to it. The stretch goes into doors and overhangs, never into wheels and arches. Then the finished file is measured again:

```
$ python3 scripts/measure.py starters/wedge/car.glb
                  wanted     built    off by   mm
length              4600    4600.0      -0.0
width               2060    2060.0      -0.0
height              1090    1090.0      +0.0
clearance             90      90.0      +0.0
wheelbase           2720    2720.0      +0.0
wheel                700     700.0      +0.0
left and right: the same to a tenth of a millimetre
front tyre: air above 18, before 22, behind 25 mm; its face lies 26 mm inside the wing
rear tyre: air above 22, before 34, behind 29 mm; its face lies 24 mm inside the wing
ALL GOOD
```

Every car gets its blueprint. It is drawn from the finished model, so it cannot promise something the model does not keep:

![Blueprint of the grand tourer](images/blueprint-tourer.jpg)

![Blueprint of the rally hatchback](images/blueprint-rally.jpg)

The tape measure also finds what no picture shows. On my own car it caught a diffuser that stood 60 mm inside the rear tyre, hidden behind the wheel, and it names the part to blame. And it **reads measures off a side photo**, with the perspective taken out: within 3 mm in my test when the distance and height of the camera were known, about 4 cm with its default guesses.

## Four cars, one skill

![Four different cars, each from the front and from the back: Dusk, wedge, tourer, rally](images/starters.jpg)

The tourer and the rally were a test. Two fresh Claude agents got this skill, one short wish each and the request to be critical of their own pictures. Nobody helped them:

> *"Make me a calm electric grand tourer. Long bonnet, cabin set back, a smooth fastback roof, no wing, nothing shouting. Taut surfaces, not bubbly. Dark green with copper details. 4.75 m long, 1.95 wide, 1.28 high, wheelbase 2.90. It has to look as good from the front as from the back."*

> *"I want a small boxy rally hatchback, like the eighties but from the future. Short, upright, wide square arches, a steep rear window with a little roof spoiler, big square lamps and a row of extra lights in front. Sand coloured with black and a bit of orange. 3.95 m long, 1.82 wide, 1.42 high, wheelbase 2.50, sits a bit high. Detailed all around please."*

Afterwards I moved the best parts they had invented onto the shelf, fixed the faults they had found in the skill, and tidied both cars. Now they are starters for you. **Dusk** is the wedge again with another recipe: one deep colour over black, fuller surfaces, an open back full of machinery.

## What it takes

| | Tourer | Rally |
|---|---:|---:|
| From the wish to the finished car | **24 minutes** | **26 minutes** |
| Rounds of pictures, looked at and corrected | 12 | 10 |
| Tokens | 276,000 | 294,000 |
| Help from a person | none | none |
| Triangles, body | 107,600 | 127,100 |
| Triangles, each wheel | 7,600 | 6,700 |
| Size against the wish | exact to 0.1 mm | exact to 0.1 mm |
| File (`.glb`) | 3 MB | 4 MB |

Both ran at the same time on one MacBook (M2, 16 GB) with Claude Opus 5.6 and took turns with Blender, so one car alone may be quicker. Those were completely new figures. Smaller wishes are much faster:

| | |
|---|---|
| New colours, another size, no wing: check, two pictures, export | 24 seconds, plus the time Claude thinks |
| Measuring a car | 6 seconds |
| One picture | 6 to 12 seconds |
| Pictures from all six sides | 35 seconds |
| Blueprint | 30 seconds |
| Final picture, 2000 pixels wide | 36 seconds |

Everything besides Claude Code is free: Blender, Python, numpy. No paid 3D models, no plug-ins, no graphics workstation.

And any colours you can name:

![Dusk in crimson, copper, silver and violet](images/colours.jpg)

## How a car grows

![Four steps from the same camera: lines, net, bare body, finished](images/how-a-car-grows.jpg)

A car is about eight lines from nose to tail, each a handful of points in metres. Smooth surfaces run through them, and the parts find their place on those surfaces by themselves: move a line, and the lamp moves with it.

## Start

You need [Claude Code](https://claude.com/claude-code), [Blender](https://www.blender.org/download/) (free) and Python 3 with numpy.

```sh
git clone https://github.com/VaidikV/blender-car-skill ~/.claude/skills/blender-car
cd ~/.claude/skills/blender-car && scripts/studio.sh starters/wedge front
```

The second line is a test: half a minute later there is a picture in `starters/wedge/pics`. If Blender is not found, set `BLENDER=/path/to/blender`.

Then open Claude Code in any folder and say what you want. Some first sentences:

- *"Make the wedge in graphite and copper, 4.4 m long, no wing."* (the 24 seconds above)
- *"A small friendly city car, round, mint green."*
- *"Here are three photos in refs/. Same feeling, but my own car."*
- *"Give me the car as .glb with wheels I can turn."*

You see pictures early. Say what bothers you in your own words ("the nose is too thick"), that is all the skill needs from you.

## Without Claude

It is plain Python, so you can use it by hand as well:

```sh
scripts/new.sh cars/mine                            # copy a finished car
python3 scripts/measure.py cars/mine                # check it, a few seconds
scripts/studio.sh cars/mine all                     # pictures from all sides, in bright light
LOOK=night scripts/studio.sh cars/mine hero,rear    # the dark studio of the pictures above
EXPORT=car.glb scripts/studio.sh cars/mine blueprint
```

The top of `cars/mine/car.py` holds the size and the colours, below it the lines, below them the list of parts.

## What is inside

| | |
|---|---|
| [`SKILL.md`](SKILL.md) | The way of working: the quick way, the long way, what did not work |
| [`CRAFT.md`](CRAFT.md) | How to get good surfaces, good numbers, a list for finding mistakes |
| [`starters/`](starters) | Finished cars to begin with |
| [`scripts/parts.py`](scripts/parts.py) | The parts shelf: lamps, intakes, vents, doors, mirrors, wings, exhausts, wheels |
| [`scripts/body.py`](scripts/body.py) | A body from a table of lines |
| [`scripts/measure.py`](scripts/measure.py) | The tape measure for scripts, finished files and photos |
| [`scripts/studio.sh`](scripts/studio.sh) | Pictures, blueprint, stripe test, photo overlay, export |

## Good to know

- **Your eye matters.** The biggest jumps came from short remarks and from good photos.
- **What it cannot do yet:** doors that open and an interior. The glass is dark. Both are planned.
- **An exact copy of a real car** is not the aim. Learn from photos, leave out brands and logos.
- **Tested** with Blender 5.3 on a Mac. Linux should work, Windows needs a bash shell; neither is tested yet.

## Where it comes from

I made the first two cars this way for my flying-car racing game, [Marine Drive](https://www.vaidikv.me/marine-drive).

![The teal car from the game, from behind, with blued exhausts and glowing wheels](images/the-first-car.jpg)

![Two cars on the start platform of the game, in a neon city](images/in-the-game.jpg)

## License

[MIT](LICENSE), the starter cars included: use them for anything. Only the two cars from my game are not part of this repo.
