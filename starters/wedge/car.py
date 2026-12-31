# The wedge: a low, wide supercar. One idea runs through it: blades. Lamps, intakes, engine deck, wheels and tail light are all shutters.
# Everything here may be changed. Axes: x right, y forward, z up, metres; only the right half is drawn. How: CRAFT.md
from parts import *

# ---- colours: names from COLOURS in parts.py, or (red, green, blue) from 0 to 1
C = COLOURS
PAINT, PAINT_TWO, SECOND, GLOW = C['white'], C['cobalt'], C['orange'], C['amber'] # body, second colour, small accents, glow in the engine bay
FINISH = 'gloss', 'metallic' # of the two paints: gloss, pearl, metallic, satin, chrome

# ---- size: the car is built to these numbers exactly, mirrors and wing not counted
SIZE = dict(length=4.60, width=2.06, height=1.09, wheelbase=2.72, clearance=.090, wheel=.70)

R, FRONT, REAR = SIZE['wheel'] / 2, 1.36, -1.36 # radius of the wheels, where the axles are in this drawing
WHEELS = [(.842, FRONT, R), (.876, REAR, R, 1.16)] # middle of the wheels; the rear ones are 1.16 times as wide
LIMITS = {'triangles': 120000, 'wheel': 9000} # the tape measure warns above this

# ---- the figure: lines from nose to tail, each a few points (y, x, z)
B = Body(stations={'nose': 2.28, 'cowl': 1.03, 'header': .22, 'roofend': -.62, 'tail': -2.26},
  lines=[
    line('middle',   [('nose', 0, .438), (1.9, 0, .556), (1.36, 0, .693), ('cowl!', 0, .768), ('header!', 0, 1.066), (-.15, 0, 1.084), ('roofend!', 0, 1.060, .02), (-1.3, 0, .960), (-1.8, 0, .896), ('tail', 0, .848)]),
    line('rail',     [('nose', .40, .436), (1.9, .46, .555), (1.36, .585, .694), ('cowl!', .700, .762), ('header!', .565, 1.046), (-.15, .548, 1.064), ('roofend!', .560, 1.036, .02), (-1.3, .665, .950), (-1.8, .77, .890), ('tail', .82, .845)], r=.007, crown=.002),
    line('belt',     [('nose', .800, .431), (1.72, .800, .633), (1.36, .780, .763), ('cowl', .795, .778), (.4, .795, .784), (-.2, .795, .800), (-.7, .815, .824), (-1.36, .885, .868), (-1.8, .915, .866), ('tail', .925, .841)], r=.007, crown=.003),
    line('shoulder', [('nose', .900, .424), (1.72, .966, .627), (1.36, .978, .762), (.95, .950, .768), (.4, .912, .768), (-.2, .904, .774), (-.7, .942, .800), (-1.36, 1.012, .850), (-1.8, 1.014, .850), ('tail', .992, .826)], r=.007, crown=.010),
    line('crease',   [('nose', .925, .350), (1.9, .980, .440), (1.36, 1.000, .545), (.7, .964, .590), (0, .946, .608), (-.7, .982, .640), (-1.36, 1.042, .676), (-1.8, 1.036, .694), ('tail', 1.005, .705)], r=.007, crown=-.006),
    line('sill',     [('nose', .915, .235), (1.36, .980, .285), (.7, .930, .262), (0, .908, .262), (-.7, .940, .285), (-1.36, 1.010, .340), (-1.8, 1.000, .400), ('tail', .960, .440)], r=.007, crown=0),
    line('skirt',    [('nose', .890, .125), (1.36, .950, .125), (.7, .930, .118), (-.7, .940, .120), (-1.36, .960, .150), ('tail', .900, .270)], r=.012, crown=0),
    line('floor',    [('nose', 0, .125), (1.36, 0, .116), (.4, 0, .115), (-.5, 0, .115), (-1.2, 0, .124), ('tail', 0, .270)])],
  # nose and tail seen from above (x, dy) and from the side (z, dy)
  nose=dict(plan=[(0, 0), (.34, -.014), (.66, -.055, .012), (.92, -.225)], lean=[(.44, -.012), (.388, 0, .006), (.330, -.030, .006), (.292, .012, .006), (.12, -.030)], until=1.25),
  tail=dict(plan=[(0, 0), (.40, .012), (.66, .035, .012), (.90, .095, .012), (1.02, .190)], lean=[(.86, .012), (.815, 0, .006), (.700, .045, .006), (.660, .012, .006), (.480, .035, .008), (.27, .150)], until=-1.30))

def body():
    begin(); car = Shell(B)
    # wheels
    arch(car, FRONT, R, R, gap=.024, deep=.56); arch(car, REAR, R, R, gap=.028)
    for x, y, z, *_ in WHEELS: brake(y, x - .050, z)
    # glass and roof
    windscreen(car); roof(car); side_window(car, front=((.86, .74), (.10, 1.10)), rear=((-.60, .78), (-.36, 1.08)), split=.40); wipers(car)
    # front
    headlamp(car, [(.490, 2.090), (.784, 2.015), (.780, 1.725), (.535, 1.755)], shutters=5)
    light_slot(car, 'nose', (0, .342), (.868, .342), h=.040, deep=.034)
    intake(car, [(0, .150), (.60, .150), (.545, .272), (0, .272)], blades=(), slats=3)
    duct(car, 'nose', [(.735, .155), (.850, .160), (.820, .262), (.705, .262)])
    splitter(car, edge=PAINT2)
    louvres(car, [(.230, 1.470), (.480, 1.430), (.505, 1.300), (.230, 1.335)], n=4, mat=PAINT2)
    # flank
    louvres(car, [(.880, .600), (.925, .360), (.870, .360), (.800, .600)][::-1], n=3, seen='side')
    side_intake(car, [(-.34, .36), (-.70, .36), (-.80, .62), (-.62, .70)])
    # back
    engine_deck(car, -.66, -2.02)
    tail_light(car, .757, 0, .965, bars=2, step=.030, h=.0085, deep=.040)
    louvres(car, [(-1.93, .640), (-1.845, .430), (-1.965, .455), (-2.040, .640)], n=4, seen='side')
    diffuser(car, [(0, .285), (.70, .285), (.800, .410), (.680, .545), (0, .545)], fins=(.14, .36, .58))
    exhaust(.515, -2.165, .425, .205, .125, .034); tail_insert(.27, .325, .500, -2.150)
    # below
    underbody(car, FRONT, REAR, R)
    # shut lines
    bonnet(car, [(.650, 1.01), (.505, 1.70), (.410, 2.10), (0, 2.10)])
    door(car, [(.80, .86), (.70, .60), (.62, .31), (-.20, .31), (-.52, .70), (-.60, .86)])
    panel_line(car, [(.80, .70), (.74, .56), (.80, .41)], 'back', where=('tail',))
    # on the skin
    studs(car, [(.46, 1.93), (.60, 1.12), (.12, 2.06), (.30, 2.06)]); studs(car, [(.945, .30), (.76, .30), (-.88, .32)], 'side')
    handle(car, -.22, .665); disc(car, -.93, .815, .030); disc(car, 1.90, .340, .015)
    side_skirt(car, -.90, .92); mirror(car, .80, .80); tow_hook((.42, 2.285, .195))
    fin(car, (-1.50, -2.07), (-2.16, -2.50, 1.085), .945)
    wing(car, -2.17, 1.045, .975, chord=.28)
    for x, y in ((.13, -.42), (.20, -.46)): aerial(x, y, 1.068)
    car.done(two=[[lambda V, A: V[:, 2] - .285],
                  [lambda V, A: V[:, 1] - 1.00, car.over('belt'), lambda V, A: -2.10 - V[:, 1]],
                  [slant((-.20, .31), (-.52, .70), SEEN['side']), slant((-1.38, .86), (-.985, .285), SEEN['side'])]])
    flush(size=SIZE, axles=(FRONT, REAR))

def wheel(): begin(); wheel_iris(R, face=DARK); flush('wheel')
