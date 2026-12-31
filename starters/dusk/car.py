# Dusk: the wedge after dark. One deep colour over black, full surfaces, an open back with real machinery, glowing wheels, thin orange edges.
# Everything here may be changed. Axes: x right, y forward, z up, metres; only the right half is drawn. How: CRAFT.md
from parts import *

# ---- colours: names from COLOURS in parts.py, or (red, green, blue) from 0 to 1
C = COLOURS
PAINT, PAINT_TWO, SECOND, GLOW = (.004, .125, .150), (.012, .012, .014), (.80, .22, .02), C['ice'] # deep petrol over black, thin orange edges, icy light
FINISH = 'metallic', 'satin', 'metallic'

# ---- size: the car is built to these numbers exactly, mirrors and wing not counted
SIZE = dict(length=4.60, width=2.06, height=1.09, wheelbase=2.72, clearance=.090, wheel=.70)

R, FRONT, REAR = SIZE['wheel'] / 2, 1.36, -1.36 # radius of the wheels, where the axles are in this drawing
WHEELS = [(.842, FRONT, R), (.888, REAR, R, 1.16)] # middle of the wheels; the rear ones are 1.16 times as wide
LIMITS = {'triangles': 130000, 'wheel': 9000} # the tape measure warns above this

# ---- the figure: lines from nose to tail, each a few points (y, x, z)
B = Body(stations={'nose': 2.28, 'cowl': 1.03, 'header': .22, 'roofend': -.62, 'tail': -2.26},
  lines=[
    line('middle',   [('nose', 0, .438), (1.9, 0, .556), (1.36, 0, .693), ('cowl!', 0, .768), ('header!', 0, 1.066), (-.15, 0, 1.084), ('roofend!', 0, 1.060, .02), (-1.3, 0, .960), (-1.8, 0, .896), ('tail', 0, .848)]),
    line('rail',     [('nose', .40, .436), (1.9, .46, .555), (1.36, .585, .694), ('cowl!', .700, .762), ('header!', .565, 1.046), (-.15, .548, 1.064), ('roofend!', .560, 1.036, .02), (-1.3, .665, .950), (-1.8, .77, .890), ('tail', .82, .845)], r=.016, crown=.006),
    line('belt',     [('nose', .800, .431), (1.72, .800, .633), (1.36, .780, .763), ('cowl', .795, .778), (.4, .795, .784), (-.2, .795, .800), (-.7, .815, .824), (-1.36, .885, .868), (-1.8, .915, .866), ('tail', .925, .841)], r=.022, crown=.010),
    line('shoulder', [('nose', .900, .424), (1.72, .966, .627), (1.36, .978, .762), (.95, .950, .768), (.4, .912, .768), (-.2, .904, .774), (-.7, .942, .800), (-1.36, 1.014, .858), (-1.8, 1.016, .856), ('tail', .992, .826)], r=.026, crown=.020),
    line('crease',   [('nose', .925, .350), (1.9, .980, .440), (1.36, 1.000, .545), (.7, .964, .590), (0, .946, .608), (-.7, .982, .640), (-1.36, 1.058, .676), (-1.8, 1.050, .694), ('tail', 1.005, .705)], r=.012, crown=.002),
    line('sill',     [('nose', .915, .235), (1.36, .980, .285), (.7, .930, .262), (0, .908, .262), (-.7, .940, .285), (-1.36, 1.010, .340), (-1.8, 1.000, .400), ('tail', .960, .440)], r=.007, crown=0),
    line('skirt',    [('nose', .890, .125), (1.36, .950, .125), (.7, .930, .118), (-.7, .940, .120), (-1.36, .960, .150), ('tail', .900, .270)], r=.012, crown=0),
    line('floor',    [('nose', 0, .125), (1.36, 0, .116), (.4, 0, .115), (-.5, 0, .115), (-1.2, 0, .124), ('tail', 0, .270)])],
  # nose and tail seen from above (x, dy) and from the side (z, dy)
  nose=dict(plan=[(0, 0), (.34, -.014), (.66, -.055, .012), (.92, -.225)], lean=[(.44, -.012), (.388, 0, .006), (.330, -.030, .006), (.292, .012, .006), (.12, -.030)], until=1.25),
  tail=dict(plan=[(0, 0), (.40, .012), (.66, .035, .012), (.90, .095, .012), (1.02, .190)], lean=[(.86, .012), (.815, 0, .006), (.700, .045, .006), (.640, .020, .006), (.600, .030, .008), (.27, .150)], until=-1.30))

def ribbon(car, z=.752, x1=.965):
    """lines of red light round the whole back; two more join them outside, over a kink"""
    H, st, h = .128, .0205, .0085; P = [(0, z - H / 2), (x1 - .050, z - H / 2), (x1, z + H / 2), (0, z + H / 2)]; core = car.cutout('tail', sides(P, 'back'), box_near([vec(*p) for p in P]), deep=.045, b=.005, gap=.002); add(DARK, core.moved(-.045))
    for i in range(5):
        v = z + .041 - i * st; e = x1 - .030 - .006 * i
        if i < 3: x = np.linspace(0, e, 26); q = np.stack([x, 0 * x + v], -1)
        else: a = .50 + .035 * (i - 3); q = np.array([(a, v + st * .9), (a + .020, v)] + [(x, v) for x in np.linspace(a + .05, e, 12)])
        S, N = car.back(q[:, 0], q[:, 1], -.004); w = unit(np.cross(N, along_line(S))); w = w * np.sign(w[:, 2:].sum()); add(TAIL, sweep(S, N, w, [(-.008, -h / 2), (-.0015, -h / 2), (0, -h / 2 + .0015), (0, h / 2 - .0015), (-.0015, h / 2), (-.008, h / 2)]))
def machinery(car):
    """what hangs in the open back: collectors, bent pipes, flat tips of blued steel, a plate, a cold line of light on the lip"""
    for x in (.36, .50):
        tip((x, -2.170, .500), .122, .066, .20, .024); pipe([(x * .62 + .10, -1.86, .43), (x * .62 + .10, -2.02, .40), (x - .03, -2.10, .345), (x + .02, -2.06, .345), (x, -1.99, .44), (x, -1.97, .500)], .0235, 27, .3)
    add(METAL, turned((.27, -1.93, .43), X_, [(0, 0), (.040, .004), (.048, .014), (.048, .17), (.040, .18), (0, .184)], 22)); add(FAN, [box((x, -2.02, .555), (.022, .20, .012)) for x in (.36, .50)], box((.43, -2.12, .557), (.26, .018, .014)))
    solo(DARK, box((0, -2.150, .480), (.40, .012, .125), .003)); solo(HEAD, box((-.09, -2.156, .546), (.05, .010, .005), .001), box((.09, -2.156, .546), (.05, .010, .005), .001)); solo(METAL, [bolt((x, -2.157, z), -Y_, .004) for x in (-.17, .17) for z in (.44, .52)])
    y = float(car.back(0., .300)[0][1]) - .002; x = np.linspace(0, .66, 8); S = car.back(x, 0 * x + .298)[0]; add(RING, sweep(S, -Y_, UP, [(-.004, -.0035), (.003, -.0035), (.003, .0035), (-.004, .0035)]))
    add(FAN, gauze([(.655, .315), (.700, .315), (.765, .410), (.700, .540), (.655, .540)], (0, -2.10, 0), X_, UP, .016, .0026)); tow_hook((.17, -2.145, .325), (0, -1, 0), .027)
def blades(car, xs, y0=-2.165, z0=.300):
    """fins under the tail with a thin edge of colour"""
    for x in xs:
        P = [(y0, z0), (y0 - .015, z0 - .075), (y0 + .030, z0 - .125), (y0 + .42, .135), (y0 + .52, .165), (y0 + .20, z0 - .02)]; add(DARK, plate(P, (x, 0, 0), AHEAD, UP, .008, .002)); q = np.array([(x, *p) for p in P[:4]]); bar(q, unit(np.array([(0, -1, .1), (0, -1, -.4), (0, -.5, -1), (0, -.3, -1)])), [(-.002, -.0042), (.0022, -.0036), (.0022, .0036), (-.002, .0042)], ACCENT)
def block(car):
    """the ribbed plenums that glow through the engine cover"""
    for x in (.17,):
        y0, y1 = -1.02, -1.92; n = 15; prof = [(0, 0)] + [q for k in range(n) for q in ((.062, (k + .12) / n), (.078, (k + .40) / n), (.078, (k + .62) / n), (.062, (k + .90) / n))] + [(0, 1)]; a, b = [car.top([x], [y])[0][0] - UP * .125 for y in (y0, y1)]; L = float(np.linalg.norm(b - a)); add(ACCENT, turned(a, unit(b - a), [(r, h * L) for r, h in prof], 20))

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
    splitter(car, edge=ACCENT)
    louvres(car, [(.230, 1.470), (.480, 1.430), (.505, 1.300), (.230, 1.335)], n=4)
    # flank
    louvres(car, [(.880, .600), (.925, .360), (.870, .360), (.800, .600)][::-1], n=3, seen='side')
    side_intake(car, [(-.10, .345), (-.80, .345), (-.86, .56), (-.70, .60)], blades=6, lip=PAINTED)
    # back
    engine_deck(car, -.66, -2.02, glow=AMBER, spine=0, blades=9, engine=True); block(car)
    ribbon(car)
    intake(car, [(0, .285), (.72, .285), (.800, .415), (.715, .575), (0, .575)], deep=.30, blades=(), mesh=False, floor_mat=DARK, where='tail'); machinery(car); blades(car, (.13, .34, .55))
    # below
    underbody(car, FRONT, REAR, R)
    # shut lines
    bonnet(car, [(.650, 1.01), (.505, 1.70), (.410, 2.10), (0, 2.10)])
    door(car, [(.80, .86), (.70, .60), (.62, .31), (-.20, .31), (-.52, .70), (-.60, .86)])
    # on the skin
    studs(car, [(.46, 1.93), (.60, 1.12), (.12, 2.06), (.30, 2.06)]); studs(car, [(.945, .30), (.76, .30), (-.88, .32)], 'side')
    handle(car, -.22, .665); disc(car, -.93, .815, .030); disc(car, 1.90, .340, .015)
    side_skirt(car, -.90, .92, edge=ACCENT); mirror(car, .80, .80, mat=PAINTED); tow_hook((.42, 2.285, .195))
    fin(car, (-1.50, -2.07), (-2.16, -2.50, 1.085), .945, mat=PAINTED)
    wing(car, -2.17, 1.045, .975, chord=.28, edge=ACCENT, gurney=.007)
    for x, y in ((.13, -.42), (.20, -.46)): aerial(x, y, 1.068)
    car.done(two=[[lambda V, A: V[:, 2] - .285], [lambda V, A: V[:, 2] - .600, lambda V, A: V[:, 1] - REAR + .10]])
    flush(size=SIZE, axles=(FRONT, REAR))

def wheel():
    begin(); wheel_turbine(R, blades=11); h = .128 * .80; r = .262; solo(RING, spun([(r - .016, h - .016), (r - .025, h - .018)][::-1], 72)); flush('wheel')
