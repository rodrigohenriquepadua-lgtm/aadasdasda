# The rally: a short, upright rally hatchback, the eighties seen from the future.
# The gesture: a black core that runs over the whole car (grille, bonnet, glass, roof, tailgate), held between two upright sand slabs, an orange hairline on the seam.
# The idea that comes back everywhere: a square frame of light in a square box. Lamps, extra lamps, tail lights, exhausts, arches, wheel windows.
# Axes: x right, y forward, z up, metres; only the right half is drawn.
from parts import *

C = COLOURS
PAINT, PAINT_TWO, SECOND, GLOW = C['sand'], (.012, .012, .013), (.80, .13, .012), C['amber']
FINISH = 'gloss', 'satin'
SIZE = dict(length=3.95, width=1.82, height=1.42, wheelbase=2.50, clearance=.190, wheel=.68)

R, FRONT, REAR = SIZE['wheel'] / 2, 1.25, -1.25
WHEELS = [(.772, FRONT, R), (.772, REAR, R)]
LIMITS = {'triangles': 170000, 'wheel': 9000}
WIDE, LOW = SIZE['width'] / 2, .392 # the outer face of the arches; below LOW everything is black

B = Body(stations={'nose': 1.93, 'cowl': .74, 'header': .31, 'roofend': -1.53, 'deck': -1.785, 'tail': -1.90},
  lines=[
    line('middle',   [('nose', 0, .818), (1.3, 0, .888), ('cowl!', 0, .944), ('header!', 0, 1.386), (-.5, 0, 1.420), ('roofend!', 0, 1.394), ('deck!', 0, .950), ('tail', 0, .932)]),
    line('rail',     [('nose', .600, .812), (1.3, .640, .878), ('cowl!', .690, .922), ('header!', .644, 1.356), (-.5, .650, 1.390), ('roofend!', .642, 1.364), ('deck!', .688, .938), ('tail', .696, .922)], r=.010, crown=.002),
    line('belt',     [('nose', .752, .796), (1.3, .764, .860), ('cowl', .774, .894), (-.5, .780, .908), ('roofend', .778, .914), ('tail', .766, .908)], r=.007, crown=.003),
    line('shoulder', [('nose', .802, .776), (1.3, .816, .836), ('cowl', .820, .866), (-.5, .826, .878), ('roofend', .824, .884), ('tail', .810, .878)], r=.010, crown=.002),
    line('crease',   [('nose', .838, .650), (1.3, .850, .684), (0, .858, .700), (-1.3, .854, .718), ('tail', .840, .726)], r=.006, crown=-.010),
    line('sill',     [('nose', .824, .392), (1.3, .840, .392), (0, .842, .392), (-1.3, .840, .392), ('tail', .824, .404)], r=.006, crown=0),
    line('skirt',    [('nose', .786, .262), (1.3, .800, .240), (.45, .800, .240), (-.45, .800, .240), (-1.3, .800, .240), ('tail', .786, .300)], r=.012, crown=0),
    line('floor',    [('nose', 0, .262), (1.3, 0, .236), (.45, 0, .236), (-.45, 0, .236), (-1.3, 0, .236), ('tail', 0, .300)])],
  # the nose: a black mask that lies back, a shelf for the extra lamps, a square bumper. The tail is built the same way
  nose=dict(plan=[(0, 0), (.50, -.014), (.780, -.040, .012), (.86, -.115)], lean=[(.85, -.026), (.796, -.004, .007), (.572, -.052, .006), (.530, .046, .008), (.402, .052, .008), (.300, .010), (.22, -.050)], until=1.45),
  tail=dict(plan=[(0, 0), (.50, .012), (.780, .034, .012), (.86, .105)], lean=[(.96, .020), (.900, .0, .007), (.596, .046, .006), (.552, -.040, .008), (.414, -.046, .008), (.30, .030)], until=-1.55))

ARCH = [(8, .390), (49, .460), (90, .388), (131, .460), (172, .390)]
def body():
    begin(); car = Shell(B)
    for x, y, z, *_ in WHEELS:
        arch(car, y, z, R, gap=.058, shape=[(0, .420), (49, .482), (90, .410), (131, .482), (180, .420)], deep=.52)
        brake(y, x - .045, z, R=.185, mat=ACCENT); box_flare(car, y, z, ARCH, WIDE)
        mud_flap(y - .428, .690, .895, .125, .335)
    # glass
    windscreen(car, side=.048); rear_window(car, side=.048); rear_wiper(car); side_window(car, front=((.632, .90), (.232, 1.36)), rear=((-1.02, .90), (-.94, 1.36)), split=-.50, top=.034); wipers(car, foot=(.12, .775), tip=(.56, .60))
    louvres(car, [(-1.115, 1.275), (-1.400, 1.275), (-1.515, 1.000), (-1.155, 1.000)], n=6, seen='side', lines=('rail', 'belt'))
    # front
    intake(car, square(0, .465, .606, .770), deep=.12, blades=(), slats=5, floor_mat=DARK)
    lamp_box(car, 'nose', .512, .758, .592, .782)
    for x in (.114, .334): pod(x, float(car.front(x, .48)[0][1]) - .006, .690, foot=.574)
    for x in (.640, .690, .740): pixel(car, 'nose', x, .466, mat=ACCENT)
    intake(car, [(0, .318), (.500, .318), (.540, .384), (0, .384)], deep=.14, blades=(), slats=2, floor_mat=DARK)
    duct(car, 'nose', [(.620, .304), (.730, .308), (.720, .380), (.600, .380)], vanes=2)
    rub_strip(car, 'nose', .466, .600)
    skid_plate([(1.985, .318), (1.965, .280), (1.80, .212), (1.50, .200), (1.20, .200)], .42)
    louvres(car, [(.260, 1.500), (.520, 1.480), (.540, 1.230), (.260, 1.250)], n=5, mat=FAN)
    scoop(car, 1.40, .98, .150, .040)
    # back
    lamp_box(car, 'tail', .512, .758, .614, .876, mat=TAIL, cells=('RRR', '..A', 'W.A'))
    light_slot(car, 'tail', (0, .864), (.480, .864), h=.022, mat=TAIL)
    intake(car, square(0, .470, .620, .838), deep=.05, blades=(), mesh=False, slats=7, floor_mat=DARK, where='tail')
    for x in (.640, .690, .740): pixel(car, 'tail', x, .482, mat=TAIL)
    rub_strip(car, 'tail', .482, .600)
    exhaust(.078, -1.965, .350, .122, .088, .016, .20, shell_=FAN); skid_plate([(-1.960, .292), (-1.925, .262), (-1.80, .212), (-1.55, .200), (-1.35, .200)], .185, ribs=(.055, .125))
    for x in (.26, .39, .52): add(DARK, plate([(-1.900, .385), (-1.950, .345), (-1.945, .250), (-1.905, .212), (-1.55, .200), (-1.50, .240), (-1.70, .385)], (x, 0, 0), AHEAD, UP, .014, .003))
    roof_spoiler(car, -1.50, -1.72, .600); ribs(car, (.27, .37, .47), .10, -1.36)
    # below
    underbody(car, FRONT, REAR, R)
    # the core: one shut line from nose to tail, black inside it, an orange hairline outside it
    f = car.above('rail', .022); car.seam(f, lambda V, A: np.maximum(np.maximum(np.abs(f(V, A)) - .05, B.c('rail', -.9) - A[:, 1]), A[:, 1] - B.c('belt', -.1)), w=.0018)
    car.paint([car.above('rail', .005), lambda V, A: -car.above('rail', .0165)(V, A)], ACCENT)
    # flank
    door(car, [(.680, .90), (.680, .49), (.612, .416), (-.440, .416), (-.520, .496), (-.520, .90)])
    handle(car, -.385, .800, w=.185, h=.032); disc(car, -.690, .830, .028); side_step(car, -.765, .765); box_mirror(car, .60, .790)
    # on the skin
    studs(car, [(.545, 1.80), (.600, .86)]); scoop(car, .16, -.20, .155, .040); tow_hook((.440, 1.975, .466)); tow_hook((-.440, -1.955, .482), (0, -1, 0))
    for x in (.32, .42): aerial(x, -1.40, float(car.top([x], [-1.40])[0][0, 2]), h=.17)
    car.paint([lambda V, A: V[:, 0] - .775, lambda V, A: .572 - V[:, 2]], PAINT2, ('nose',)); car.paint([lambda V, A: V[:, 0] - .775, lambda V, A: .596 - V[:, 2]], PAINT2, ('tail',))
    car.done(two=[[lambda V, A: V[:, 2] - LOW], [car.over('rail', .022), lambda V, A: .77 - V[:, 2]],
                  # the painted edges of the openings in the two black masks
                  [lambda V, A: V[:, 0] - .775, lambda V, A: .574 - V[:, 2], lambda V, A: V[:, 2] - .789, lambda V, A: B.face_y(1, V[:, 0], V[:, 2]) - .014 - V[:, 1]],
                  [lambda V, A: V[:, 0] - .775, lambda V, A: .598 - V[:, 2], lambda V, A: V[:, 2] - .889, lambda V, A: V[:, 1] - B.face_y(-1, V[:, 0], V[:, 2]) - .014]])
    flush(size=SIZE, axles=(FRONT, REAR))

def wheel(): begin(); wheel_box(R); flush('wheel')

