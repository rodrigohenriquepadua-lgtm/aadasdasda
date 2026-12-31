# A calm electric grand tourer. The one gesture: two arches of paint that start as the ridges of the long bonnet, become the pillars and the roof edge and
# run down to the tail in one stroke; between them one teardrop of dark glass. Cabin set back, broad quiet haunches.
# One idea comes back everywhere: the fine line. In copper round the windows, along splitter, sill and diffuser, in light in the lamps front and back.
# Front and back are the same drawing: a slim dark visor that opens outwards, tall outlets at the corners, a wide low mouth.
# Everything here may be changed. Axes: x right, y forward, z up, metres; only the right half is drawn. How: CRAFT.md
from parts import *

# ---- colours: names from COLOURS in parts.py, or (red, green, blue) from 0 to 1
C = COLOURS
PAINT, PAINT_TWO, SECOND, GLOW = C['forest'], C['graphite'], (.62, .235, .095), C['amber'] # body, lower edge, fine lines (copper), glow (not used here)
FINISH = 'metallic', 'satin', 'chrome' # of body, lower edge and fine lines: chrome makes the copper real metal

SIZE = dict(length=4.75, width=1.95, height=1.28, wheelbase=2.90, clearance=.120, wheel=.74)
R, FRONT, REAR = SIZE['wheel'] / 2, 1.45, -1.45
WHEELS = [(.804, FRONT, R), (.806, REAR, R, 1.12)]
LIMITS = {'triangles': 130000, 'wheel': 9000}


# ---- the figure. All lines share the stations 'wing', 'axle' and 'haunch', so they swing alike
B = Body(stations={'nose': 2.28, 'wing': 1.86, 'axle': 1.50, 'cowl': .62, 'header': -.14, 'glassend': -1.98, 'haunch': -2.05, 'tail': -2.45},
  lines=[
    line('middle',   [('nose', 0, .628), ('wing', 0, .764), ('axle', 0, .816), ('cowl!', 0, .902), ('header!', 0, 1.250, .075), (-.42, 0, 1.280), (-.90, 0, 1.245), (-1.5, 0, 1.115), ('haunch', 0, .975), ('tail', 0, .930)]),
    line('rail',     [('nose', .47, .630), ('wing', .555, .776), ('axle', .610, .830), ('cowl!', .695, .905), ('header!', .575, 1.218, .075), (-.42, .562, 1.246), (-.90, .545, 1.212), (-1.5, .520, 1.084), ('haunch', .540, .955), ('tail', .600, .922)], r=.010, crown=.002),
    line('belt',     [('nose', .775, .621), ('wing', .775, .774), ('axle', .776, .826), ('cowl', .787, .888), (0, .800, .900), (-.75, .795, .912), (-1.45, .755, .938), ('haunch', .765, .930), ('tail', .800, .908)], r=.018, crown=.004),
    line('shoulder', [('nose', .900, .604), ('wing', .918, .750), ('axle', .924, .801), ('cowl', .900, .861), (0, .892, .876), (-.75, .910, .889), (-1.45, .950, .905), ('haunch', .930, .900), ('tail', .890, .882)], r=.020, crown=.010),
    line('crease',   [('nose', .930, .490), ('wing', .957, .578), ('axle', .965, .612), ('cowl', .945, .640), (0, .935, .656), (-.75, .946, .678), (-1.45, .975, .704), ('haunch', .955, .722), ('tail', .905, .735)], r=.010, crown=[(2.28, 0), (1.55, -.002), (.80, -.013), (-.95, -.013), (-1.60, -.003), (-2.45, 0)]),
    line('sill',     [('nose', .922, .280), ('wing', .940, .286), ('axle', .945, .290), ('cowl', .925, .272), (0, .916, .270), (-.75, .926, .282), (-1.45, .950, .330), ('tail', .880, .420)], r=.010, crown=0),
    line('skirt',    [('nose', .885, .150), ('axle', .918, .150), (.6, .895, .150), (-.75, .900, .152), (-1.45, .920, .175), ('tail', .840, .285)], r=.014, crown=0),
    line('floor',    [('nose', 0, .152), ('axle', 0, .152), (.4, 0, .151), (-.6, 0, .152), (-1.35, 0, .154), (-1.75, 0, .165), ('tail', 0, .285)])],
  nose=dict(plan=[(0, 0), (.40, -.030), (.72, -.125, .03), (.94, -.320)], lean=[(.62, -.046), (.565, 0, .012), (.455, -.018, .006), (.345, -.046, .008), (.15, -.012)], until=1.10),
  tail=dict(plan=[(0, 0), (.45, .020), (.74, .095, .03), (.93, .260)], lean=[(.935, .004), (.905, 0, .006), (.850, .052, .006), (.690, .018, .010), (.440, .085, .010), (.28, .150)], until=-1.30))

VALANCE = .462 # the dark lower part of the back ends at this height

def body():
    begin(); car = Shell(B)
    # wheels
    arch(car, FRONT, R, R, gap=.022, deep=.52); arch(car, REAR, R, R, gap=.022, deep=.50)
    for x, y, z, *_ in WHEELS: brake(y, x - .050, z, R=.205)
    # glass
    windscreen(car); roof(car, end='glassend'); side_window(car, front=((.64, .86), (.50, 1.10)), rear=((-.86, .90), (-1.36, 1.10)), top=.024, bottom=.016, lip=ACCENT, r=.0055); wipers(car, (.10, .600), (.58, .525))
    # front
    visor(car, 1, .520, .868, centre=ACCENT)
    intake(car, [(0, .190), (.60, .190), (.555, .318), (0, .318)], blades=(), slats=3, floor_mat=DARK)
    duct(car, 'nose', [(.745, .195), (.838, .200), (.850, .405), (.795, .405)], vanes=3)
    apron(car, 1, 1.90, .140)
    # flank
    gill(car, .965, .355, .640)
    # back
    visor(car, -1, .775, .872)
    intake(car, [(0, .322), (.60, .322), (.660, .366), (.632, .440), (0, .440)], deep=.14, blades=(), slats=3, floor_mat=DARK, where='tail')
    apron(car, -1, -1.98, .290); tail_fins(car, (0, .22, .44), .292, .150)
    duct(car, 'tail', [(.778, .490), (.844, .490), (.860, .675), (.826, .675)], vanes=3)
    # below
    underbody(car, FRONT, REAR, R); nose_tray(car, 1.12, 1.98)
    # shut lines
    bonnet(car, [(.752, .640), (.672, 1.45, .3), (.565, 2.075, .10), (.26, 2.128, .2), (0, 2.128)])
    door(car, [(.545, .92), (.560, .66, .15), (.505, .310, .05), (-.580, .310, .09), (-.780, .620, .14), (-.850, .92)])
    panel_line(car, [(.550, -1.336), (.560, -1.70, .2), (.600, -2.05, .2), (.690, -2.46)], 'top', lines=(1.02, 2.98))
    panel_line(car, [(0, VALANCE), (1, VALANCE)], 'back', where=('tail', 'tail_edge')); panel_line(car, [(REAR, VALANCE), (-2.6, VALANCE)], lines=(3, 6))
    # on the skin
    mirror(car, .50, .84, mat=PAINTED, light=ACCENT, reach=.135, rise_=.062); pull(car, -.62, -.42, .772); side_skirt(car, -.98, .98, edge=ACCENT, reach=.022, fin=False)
    car.done(two=[[lambda V, A: V[:, 2] - .262, lambda V, A: np.abs(V[:, 1]) - 1.25], [lambda V, A: V[:, 2] - VALANCE, lambda V, A: V[:, 1] - REAR]])
    flush(size=SIZE, axles=(FRONT, REAR))

def wheel(): begin(); wheel_pairs(R); flush('wheel')
