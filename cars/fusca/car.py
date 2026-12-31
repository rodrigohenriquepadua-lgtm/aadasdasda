# A red rear-engine small car, after the reference photo: a tall dome of a roof sloping steeply at the front and falling in a soft curve at the back.
# The one gesture: the wings swell round the wheels like separate balls, and the body narrows between them at the doors.
# Round lamps set into the front wings, a plain chrome-like sill strip, steel wheels with a flat hub. No emblems, no plates.
# Everything here may be changed. Axes: x right, y forward, z up, metres; only the right half is drawn. How: CRAFT.md
from parts import *

C = COLOURS
PAINT, PAINT_TWO, SECOND, GLOW = (.62, .05, .04), (.62, .05, .04), (.80, .80, .80), C['amber']
FINISH = 'gloss', 'gloss', 'chrome'

SIZE = dict(length=4.06, width=1.56, height=1.50, wheelbase=2.40, clearance=.061, wheel=.60)
R, FRONT, REAR = SIZE['wheel'] / 2, 1.20, -1.20
WHEELS = [(.600, FRONT, R), (.600, REAR, R)]
LIMITS = {'triangles': 130000, 'wheel': 9000}

B = Body(stations={'nose': 2.03, 'wing': 1.42, 'axle': 1.20, 'cowl': .52, 'header': -.30, 'glassend': -1.30, 'haunch': -1.50, 'tail': -2.03},
  lines=[
    line('middle',   [('nose', 0, .600), ('wing', 0, .830), ('axle', 0, .900), ('cowl!', 0, .980), ('header!', 0, 1.480, .090), (-.50, 0, 1.500), (-.95, 0, 1.400), (-1.35, 0, 1.250), ('haunch', 0, 1.060), ('tail', 0, .860)]),
    line('rail',     [('nose', .40, .600), ('wing', .48, .820), ('axle', .52, .895), ('cowl!', .58, .975), ('header!', .52, 1.440, .090), (-.50, .48, 1.460), (-.95, .46, 1.360), (-1.35, .44, 1.210), ('haunch', .46, 1.030), ('tail', .50, .840)], r=.012, crown=.002),
    line('belt',     [('nose', .70, .590), ('wing', .74, .790), ('axle', .76, .860), ('cowl', .72, .930), (0, .72, 1.000), (-.75, .70, 1.010), (-1.35, .66, 1.000), ('haunch', .66, .960), ('tail', .66, .850)], r=.020, crown=.005),
    line('shoulder', [('nose', .74, .560), ('wing', .78, .760), ('axle', .80, .830), ('cowl', .74, .900), (0, .74, .950), (-.75, .74, .950), (-1.35, .72, .920), ('haunch', .70, .860), ('tail', .70, .800)], r=.030, crown=.012),
    line('crease',   [('nose', .72, .430), ('wing', .74, .520), ('axle', .75, .560), ('cowl', .73, .600), (0, .72, .620), (-.75, .72, .640), (-1.35, .72, .660), ('haunch', .70, .680), ('tail', .66, .690)], r=.012, crown=[(2.03, 0), (1.20, -.002), (-.40, -.012), (-1.60, -.003), (-2.03, 0)]),
    line('sill',     [('nose', .70, .260), ('wing', .72, .270), ('axle', .72, .280), ('cowl', .70, .270), (0, .70, .270), (-.75, .71, .290), (-1.35, .72, .340), ('tail', .66, .400)], r=.012, crown=0),
    line('skirt',    [('nose', .66, .150), ('axle', .68, .150), (.4, .66, .150), (-.75, .66, .152), (-1.35, .68, .175), ('tail', .62, .280)], r=.016, crown=0),
    line('floor',    [('nose', 0, .152), ('axle', 0, .152), (.4, 0, .151), (-.6, 0, .152), (-1.35, 0, .154), (-1.75, 0, .165), ('tail', 0, .285)])],
  nose=dict(plan=[(0, 0), (.45, -.04), (.80, -.16, .05), (1.00, -.36)], lean=[(.62, -.05), (.56, 0, .02), (.45, -.02, .01), (.34, -.05, .01), (.15, -.02)], until=1.10),
  tail=dict(plan=[(0, 0), (.40, .02), (.74, .12, .05), (.93, .30)], lean=[(.90, .00), (.86, 0, .02), (.80, .05, .02), (.64, .03, .03), (.42, .10, .02), (.26, .16)], until=-1.30))

VALANCE = .462

def body():
    begin(); car = Shell(B)
    arch(car, FRONT, R, R, gap=.022, deep=.46); arch(car, REAR, R, R, gap=.022, deep=.46)
    for x, y, z, *_ in WHEELS: brake(y, x - .050, z, R=.180)
    windscreen(car); roof(car, end='glassend')
    side_window(car, front=((.46, .80), (.32, 1.02)), rear=((-.70, .80), (-1.22, 1.02)), top=.024, bottom=.016, lip=ACCENT, r=.0055)
    wipers(car, (.06, .560), (.50, .490))
    visor(car, 1, .460, .840, centre=ACCENT)
    apron(car, 1, 1.90, .120)
    visor(car, -1, .700, .840)
    apron(car, -1, -1.98, .260)
    underbody(car, FRONT, REAR, R); nose_tray(car, 1.12, 1.98)
    bonnet(car, [(.700, .600), (.640, 1.30, .3), (.520, 1.90, .10), (.24, 1.96, .2), (0, 1.96)])
    door(car, [(.520, .90), (.530, .640, .15), (.480, .300, .05), (-.520, .300, .09), (-.700, .640, .14), (-.760, .90)])
    panel_line(car, [(.500, -1.200), (.520, -1.60, .2), (.560, -1.90, .2), (.640, -2.10)], 'top', lines=(1.02, 2.98))
    panel_line(car, [(0, VALANCE), (1, VALANCE)], 'back', where=('tail', 'tail_edge')); panel_line(car, [(REAR, VALANCE), (-2.6, VALANCE)], lines=(3, 6))
    mirror(car, 0.60, 0.72, mat=PAINTED, light=ACCENT, reach=.120, rise_=.060); side_skirt(car, -.90, .90, edge=ACCENT, reach=.020, fin=False)
    car.done(two=[[lambda V, A: V[:, 2] - .262, lambda V, A: np.abs(V[:, 1]) - 1.10], [lambda V, A: V[:, 2] - VALANCE, lambda V, A: V[:, 1] - REAR]])
    flush(size=SIZE, axles=(FRONT, REAR))

def wheel(): begin(); wheel_pairs(R); flush('wheel')
