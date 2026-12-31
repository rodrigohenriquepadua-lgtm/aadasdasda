"""The parts shelf: everything that turns a bare body into a car, front, sides, roof, back and wheels.

    from parts import *                    (brings kit.py and body.py along)
    def body():
        car = Shell(B)                     (B: the Body, see body.py)
        arch(car, 1.36, .345); windscreen(car); headlamp(car, [...]); ...
        car.done(two=[...])                (hands in the paint, cut into two colours)

Every part takes its measures in metres and finds the skin by itself: move a line of the body and the lamp moves with it. Outlines are drawn in the view where the part is
seen best: from above (x, y), from the side (y, z), from the front or back (x, z). They must be convex. Right side only, the left one is mirrored. The order counts: first
arches, then glass, then openings, then shut lines, then what is laid on top, then done()."""
from kit import *
from body import *
import functools
def extra(f):
    """marks a part that does not count for the size of the car"""
    @functools.wraps(f)
    def g(*a, **k):
        with aside(): return f(*a, **k)
    return g

PAINT2 = 14 # the second colour of the body
UP, OUT, AHEAD = Z_, X_, Y_
COLOURS = dict( # linear RGB, for PAINT, PAINT_TWO, SECOND and GLOW
    white=(.74, .74, .73), bone=(.70, .66, .57), silver=(.42, .43, .45), graphite=(.055, .058, .065), black=(.010, .010, .012), crimson=(.40, .008, .022), scarlet=(.60, .022, .010), orange=(.80, .13, .012), copper=(.55, .20, .07), gold=(.62, .38, .10), yellow=(.80, .48, .01), lime=(.42, .70, .02),
    green=(.012, .14, .06), forest=(.006, .046, .026), teal=(.006, .16, .17), sky=(.16, .42, .66), cobalt=(.010, .050, .42), navy=(.008, .018, .075), violet=(.12, .03, .42), plum=(.10, .010, .06), sand=(.52, .40, .25), ice=(.70, .88, 1), amber=(1, .38, .05), mint=(.20, 1, .62), pink=(1, .16, .36))

def sides(P, seen):
    """the sides of an outline as cutting functions. A side that lies on the middle line of the car is left out, so the opening runs through to the other half"""
    P = [vec(*q) for q in P]; f = sides_of(P, seen)
    if seen == 'side': return f
    a = sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(P, P[1:] + P[:1])); P = P if a > 0 else P[::-1]; return [g for i, g in enumerate(f) if abs(P[i - 1][0]) > 1e-6 or abs(P[i][0]) > 1e-6]

class Shell:
    """the sheets of a car while it is being cut: skin (nose to tail, A = (s, c)), nose and tail (faces, A = (x, z)) and their rounded edges"""
    def __init__(s, B, under='skirt', step=.052):
        """step: length of the cells of the net along the car, wider = fewer triangles"""
        s.B = B; m = B.sheet(step=step); k = B.c(under); s.under, s.skin = (lambda r: (r[1], r[0]))(cut(m, lambda V, A: A[:, 1] - k)[:2]); (s.nose_edge, s.nose), (s.tail_edge, s.tail) = B.face(1), B.face(-1); s.find = B.finder(); s.trims = []
    # distances for cutting, in metres, negative = the side you mean
    def below(s, name, d=0):
        """further down the side than a line of the body, by at least d"""
        i = s.B.c(name); a, b = s.B.L[i]; return lambda V, A: d - np.sign(A[:, 1] - i) * np.hypot(V[:, 0] - a(A[:, 0]), V[:, 2] - b(A[:, 0]))
    def above(s, name, d=0):
        """nearer to the middle of the roof than a line of the body, by at least d"""
        f = s.below(name); return lambda V, A: d - f(V, A)
    def over(s, name, d=0):
        """like above(), but from the position alone, so it also holds for nose, tail and the edges of openings: for the areas of the second colour"""
        i = s.B.c(name); a, b = s.B.L[i]
        def f(V, A):
            lo, hi = np.full(len(V), s.B.REAR), np.full(len(V), s.B.NOSE)
            for _ in range(26): m = (lo + hi) / 2; k = m + s.B.shift(m, V[:, 0], V[:, 2]) < V[:, 1]; lo, hi = np.where(k, m, lo), np.where(k, hi, m)
            u, v = V[:, 0] - a(lo), V[:, 2] - b(lo); return np.sign(u - v) * np.hypot(u, v) + d
        return f
    def zone(s, a, b, y0, y1):
        """a piece of the skin to look at: from line a to line b (names or numbers), from y0 to y1"""
        a, b = [s.B.c(v) if isinstance(v, str) else v for v in (a, b)]; y0, y1 = min(y0, y1), max(y0, y1); return lambda V, A: np.maximum(np.maximum(a - A[:, 1], A[:, 1] - b), np.maximum(y0 - V[:, 1], V[:, 1] - y1))
    def side(s, y, z):
        """points and normals of the flank at (y, z)"""
        return s._on(0, y, z, "beside the car at y = {:.2f}, z = {:.2f}: too far forward or back, above the shoulder or below the body")
    def top(s, x, y):
        """points and normals of the top at (x, y)"""
        return s._on(2, x, y, "above x = {:.2f}, y = {:.2f}: beyond the side, the nose or the tail")
    def _on(s, axis, u, v, where):
        U = np.stack(np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)), -1); P, N = s.find.hit(axis, U); bad = np.isnan(P[:, 0])
        if bad.any():
            import inspect; f = next((q.function for q in inspect.stack()[1:] if q.function not in ('_on', 'top', 'side', '<lambda>', '<listcomp>') and 'parts.py' in q.filename), '?')
            raise SystemExit(f"Error: the part {f}() finds no skin " + where.format(*U.reshape(-1, 2)[int(np.nonzero(bad)[0][0])]) + f". The car reaches from y = {s.B.REAR:.2f} to {s.B.NOSE:.2f}: move the part or make it smaller.")
        return P, N
    def front(s, x, z, d=0, end=1):
        """points and normals of the nose (or tail) at (x, z)"""
        x, z = [np.asarray(v, float) for v in np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))]; n = s.B.face_n(end, x, z); return np.stack([x, s.B.face_y(end, x, z), z], -1) + n * d, n
    def back(s, x, z, d=0): return s.front(x, z, d, -1)
    def ring(s, end, name, until, n=30, d=0):
        """a line round the nose (end = 1) or tail (-1) at the height of a line of the body: from the middle, round the corner, along the side to y = until. gives points and flat outward directions"""
        B = s.B; q = B.NOSE if end > 0 else B.REAR; a, b = B.L[B.c(name)]; xc, zc = float(a(q)), float(b(q)); x = np.linspace(0, xc - .012, n // 2); P0, N0 = s.front(x, 0 * x + zc, 0, end); qq = np.linspace(q - end * .012, B.s_of(until, xc, zc), n - n // 2); P1, N1 = B.skin(qq, B.c(name)); N1 = N1 * [1, 1, 0]
        P, N = np.concatenate([P0, P1]), unit(np.concatenate([N0 * [1, 1, 0], N1])); N[0] = [0, end, 0]; return P + N * d, N
    def seam(s, f, near, which=('skin',), **k):
        """a shut line along f = 0, across several sheets"""
        for w in which: setattr(s, w, seam(getattr(s, w), f, within=near, **k))
    def cutout(s, where, fs, near, **k):
        """an opening with frame and wall in 'skin', 'nose' or 'tail'; gives its bottom piece"""
        m, core = opening(getattr(s, where), fs, near, **k); setattr(s, where, m); return core
    def paint(s, fs, mat, where=('skin',)):
        """gives a piece of the skin another material at once: stripes, masks, a black bonnet. fs: distances, all negative = inside"""
        for w in where:
            got, m = take(getattr(s, w), fs); setattr(s, w, m)
            if len(got.F): add(mat, got)
    def done(s, two=(), mat2=PAINT2, sill=None):
        """hands in the skin. two: the areas of the second colour, each a list of distances (all negative = inside), or (material, [distances]) for a third colour. sill: name of the line below which the side is black"""
        add(DARK, s.under)
        if sill: k = s.B.c(sill); lo, s.skin, _ = cut(s.skin, lambda V, A: k - A[:, 1]); add(DARK, lo)
        add(PAINTED, s.skin, s.nose, s.nose_edge, s.tail, s.tail_edge); old, new = BAG.pop(PAINTED), []
        for m in old:
            keep = m
            for fs in two:
                mat, fs = fs if isinstance(fs, tuple) else (mat2, fs); got, m = take(m, fs); got.aside, got.who = keep.aside, keep.who
                if len(got.F): add(mat, got)
            m.aside, m.who = keep.aside, keep.who
            if len(m.F): new.append(m)
        BAG[PAINTED] = new

def square(x0, x1, z0, z1):
    """a rectangle as an outline"""
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
def soft_profile(prof, r, k=3):
    """an open outline (u, w) with its inner corners rounded over r: points and normals, smooth round the corners"""
    P = [vec(*p) for p in prof]; pts, nrm = [], []; n = lambda a, b: (lambda e: vec(e[1], -e[0]))(unit(b - a))
    for i, p in enumerate(P):
        if i in (0, len(P) - 1): pts.append(p); nrm.append(n(P[0], P[1]) if i == 0 else n(P[-2], P[-1])); continue
        a, b = p + unit(P[i - 1] - p) * r, p + unit(P[i + 1] - p) * r; m, o = n(P[i - 1], p), n(p, P[i + 1])
        for t in np.linspace(0, 1, k + 1): pts.append(a * (1 - t) ** 2 + 2 * t * (1 - t) * p + b * t * t); nrm.append(unit(m * (1 - t) + o * t))
    return np.array(pts), np.array(nrm)
def draw(P, U, W, prof, r, k=3):
    """like sweep(), for an open outline with rounded edges. The outside lies to the right of the outline's direction"""
    p, n = soft_profile(prof, r, k); P, U, W = P[:, None], np.broadcast_to(U, P.shape)[:, None], np.broadcast_to(W, P.shape)[:, None]
    return grid(P + U * p[:, :1] + W * p[:, 1:], unit(U * n[:, :1] + W * n[:, 1:]))

# ================================================================== wheels and their houses
def arch(car, y, z, R, gap=.030, shape=None, soft=.05, lip=.014, lip_mat=PAINTED, deep=.40, trim=True):
    """cuts a wheel opening and builds the house behind it. y, z: the hub, R: radius of the tyre, gap: air above it. shape: [(degrees from the front, distance from the hub), ...] for straight sides instead of a circle. lip: thickness of the edge"""
    B, k = car.B, .15; shape = shape or [(a, R + gap + .010 * abs(math.cos(math.radians(a)))) for a in np.linspace(-15, 195, 53)]; g = [(math.cos(math.radians(a)), math.sin(math.radians(a)), d) for a, d in shape]; own = len(g) < 12; foot_ = lambda q: (q[2] + .7 * q[1]) / q[0]; poly = [(foot_(g[0]) if own else g[0][2] * 1.03, -.7)]
    for (a, b, d), (e, f, h) in zip(g, g[1:]): q = a * f - b * e; poly.append(((d * f - b * h) / q, (a * h - d * e) / q))
    poly.append((foot_(g[-1]) if own else -g[-1][2] * 1.03, -.7)); start = B.c('shoulder', -.35) if 'shoulder' in B.names else B.n / 3; hollow = polydist
    _, m, loops = cut(car.skin, lambda V, A: np.where(A[:, 1] > start, hollow(V[:, 1] - y, V[:, 2] - z, poly, soft if len(shape) < 12 else 0), 1)); car.skin = m; car.under = cut(car.under, lambda V, A: np.maximum(np.abs(V[:, 1] - y) - g[0][2] * 1.03, deep - V[:, 0]))[1]
    P, N, A, W = max(loops, key=lambda l: len(l[0])); k = thin(P, .0004); P, N, A, W = P[k], N[k], A[k], W[k]; C = np.cross(N, along_line(P)); C = unit(C * np.sign((C * -W).sum(-1, keepdims=True)))
    wall, e = rim((P, N, A, W), None, .004, lip, 2, along=-X_); add(lip_mat, wall)
    if trim: add(DARK, sweep(e, np.tile(X_, (len(e), 1)), C, [(.001, -.005), (.001, .001), (-.030, .001), (-.030, -.005)], closed=True, caps=False))
    e = dots(e[thin(e, .0015)], .07) - X_ * .004; mid = vec(0, y, z); d = e - mid; n = unit(np.stack([d[:, 1], np.maximum(d[:, 2], 0)], -1)); rb = R + gap * .9
    raw = lambda x, k=1.: np.stack([0 * d[:, 0] + x, y + n[:, 0] * rb * k, np.where(d[:, 2] > 0, z + n[:, 1] * rb * k, e[:, 2])], -1)
    def under_skin(q):
        q = q.copy(); h = np.min([np.where(np.isnan(v := car.find.hit(2, np.stack([np.minimum(q[:, 0], B.x('shoulder', y) - .03) + a, q[:, 1] + b], -1))[0][:, 2]), .5, v) for a in (-.025, 0) for b in (-.03, 0, .03)], 0); q[:, 2] = np.minimum(q[:, 2], h - .006 - .016 * (1 - smooth(q[:, 0], deep, deep + .09))); return q
    f0, f1 = raw(e[:, 0] - .030), raw(deep, .97); front, inner = under_skin(f0), under_skin(f1); rings = [e, front] + [under_skin(f0 * (1 - f) + f1 * f) for f in (.12, .24, .36, .48, .62, .8)] + [inner, inner * [1, 0, 1] + [0, y, 0]]
    for k in (2, 4): add(FAN, sweep(rings[k], unit((mid - rings[k]) * [0, 1, 1]), X_, [(-.002, -.005), (.004, -.003), (.004, .003), (-.002, .005)], closed=False, caps=False))
    for a, b in zip(rings, rings[1:]): l = grid(np.stack([a, b], 1)); l.N = np.where(((mid + X_ * e[:, 0].mean() - l.V) * l.N).sum(-1, keepdims=True) < 0, -l.N, l.N); add(DARK, turn(l))

def square_arch(y, z, shape, foot, rho=.05, k=5):
    """a wheel arch with straight sides and round corners as a line: points (y, z) and outward directions. shape: [(degrees, distance from the hub), ...]; foot: z where it ends. Moved outwards by d it stays parallel to itself"""
    S = [(math.radians(a), d) for a, d in shape]; P, A = [], []
    for (a, d), (b, e) in zip(S, S[1:]):
        D, E = d - rho, e - rho; q = math.sin(b - a); c = vec((D * math.sin(b) - E * math.sin(a)) / q, (E * math.cos(a) - D * math.cos(b)) / q)
        for t in np.linspace(a, b, k + 1): P.append(c + rho * vec(math.cos(t), math.sin(t))); A.append(t)
    v = foot - z; end = lambda a, d: vec((d - v * math.sin(a)) / math.cos(a), v); P = [end(*S[0])] + P + [end(*S[-1])]; A = [S[0][0]] + A + [S[-1][0]]
    P, A = np.array(P), np.array(A); Q, T = [P[0]], [A[0]] # more points on the straight parts, so that a seal can follow the skin
    for p, q, t in zip(P, P[1:], A[1:]): n = max(1, int(np.linalg.norm(q - p) / .05)) if t in A[[0, -1]] or np.linalg.norm(q - p) > .06 else 1; Q += [p + (q - p) * i / n for i in range(1, n + 1)]; T += [t] * n
    P, A = np.array(Q), np.array(T); return np.stack([0 * A, y + P[:, 0], z + P[:, 1]], -1), np.stack([0 * A, np.cos(A), np.sin(A)], -1)
def box_flare(car, y, z, shape, out, skin=None, w=.078, face=.048, foot=None, mat=PAINTED, lip=DARK, bolts=True):
    """a square flare set on the flank round a wheel: a steep shelf, a flat outer face, a black lip. out: x of its face, shape: as in arch(), but closer to the tyre, w: how wide it is at the skin, face: width of the flat face"""
    skin = skin or car.B.x('crease', y); foot = foot or car.B.z('skirt', y) + .006; P, U = square_arch(y, z, shape, foot); s = (w - face) / (out - skin); q = [(w + s * .07, skin - .07), (face, out), (.010, out), (.010, out - .012)]
    add(mat, draw(P, U, X_, q, .007)); add(lip, draw(P, U, X_, [(.010, out - .006), (-.002, out - .003), (-.006, out - .012), (-.006, skin - .105)], .003, 2))
    for k, n in ((0, -Z_), (-1, -Z_)): add(mat, lid(P[k] + U[k] * np.array([a for a, _ in q])[:, None] + X_ * np.array([b for _, b in q])[:, None], n))
    # a rubber seal where it meets the flank
    k = slice(1, -1); d = np.full(len(P) - 2, w)
    for _ in range(7): G = P[k] + U[k] * d[:, None]; S, N = car.side(G[:, 1], G[:, 2]); d = np.minimum((d + face + s * (out - S[:, 0])) / 2, w + .014)
    add(DARK, sweep(S, N, U[k], [(-.01, -.012), (.0025, -.012), (.0025, .003), (-.01, .004)]))
    if bolts:
        d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        for t in np.linspace(.10, d[-1] - .10, 8): p = vec(*[np.interp(t, d, P[:, i]) for i in range(3)]) + unit(vec(*[np.interp(t, d, U[:, i]) for i in range(3)])) * .031; add(DARK, turned(p + X_ * (out - .001), X_, [(.0098, 0), (.0098, .0014), (.0085, .0022), (0, .0022)], 14)); add(METAL, bolt(p + X_ * (out + .0008), X_, .0042))
def hub(f):
    """marks a part that belongs to the wheels"""
    @functools.wraps(f)
    def g(*a, **k):
        with at_hub(): return f(*a, **k)
    return g
@hub
def brake(y, x, z, R=.19, at=20, mat=ACCENT):
    """a brake disc with cooling slots and a caliper that stays still while the wheel turns. x: outer face of the disc, at: where the caliper sits, degrees from the front"""
    o = vec(x, y, z); add(METAL, turned(o - X_ * .030, X_, [(R * .5, .002), (R, .002), (R, .013), (R * .97, .013), (R * .97, .019), (R, .019), (R, .030), (R * .5, .030)], 48)); add(DARK, turned(o - X_ * .010, X_, [(R * .52, 0), (R * .52, .016), (R * .3, .022), (0, .022)], 32)); a = np.radians(at + np.linspace(-34, 34, 9)); ring = lambda r, d: np.stack([0 * a + o[0] + d, y + np.cos(a) * r, z + np.sin(a) * r], -1); rows = [np.stack([ring(r, d)[i] for r, d in ((R * .72, .012), (R * .74, .030), (R * 1.0, .034), (R * 1.07, .024), (R * 1.07, -.040), (R * .74, -.042))]) for i in range(len(a))]; add(mat, loftm(rows, (0, 1, 2, 3, 4, 5)))
    k = np.arange(0, 360, 15); add(DARK, [box(o + X_ * .0004 + vec(0, math.cos(math.radians(t)), math.sin(math.radians(t))) * R * .80, (R * .22, .004, .0008), .0002, (unit(vec(0, math.cos(math.radians(t + 25)), math.sin(math.radians(t + 25)))), unit(vec(0, -math.sin(math.radians(t + 25)), math.cos(math.radians(t + 25)))))) for t in k])

def wheel_blades(R=.345, half=.128, rim_r=.262, spokes=5, dish=.018, face=FAN, edge=METAL, cover=DARK, nut=ACCENT, width=(.030, .062), split=.34, blocks=40):
    """a wheel of forked blades with a flat aero cover between them. rim_r: radius of the rim, spokes: how many, width: of a blade at the hub and at the rim, split: how far (part of the radius) the fork opens, dish: how deep the middle lies. Lies flat, outer face up"""
    solo(DARK, tyre(R, half, rim_r - .004, blocks)); h = half * .80; r = rim_r
    solo(edge, spun([(r - .013, h - .012), (r - .010, h + .002), (r - .002, h + .006), (r + .003, h + .002), (r + .002, h - .012)], 72, (1, 2, 3))); solo(face, spun([(r + .002, -h), (r - .016, -h + .01), (r - .030, -.02), (r - .026, h - .030), (r - .013, h - .012)][::-1], 60)); zf = lambda q: h - .010 - dish * (1 - np.clip(q / r, 0, 1) ** 1.6)
    n = 40; q = np.linspace(.050, r - .012, 7); a = np.linspace(0, 2 * math.pi, 73); G = np.array([polar(np.full(73, v), a, float(zf(v)) - .024) for v in q]); solo(cover, grid(G, side=Z_))
    for k in range(spokes):
        t0 = 2 * math.pi * (k + .5) / spokes + math.pi / 2; ex, ey = vec(math.cos(t0), math.sin(t0), 0), vec(-math.sin(t0), math.cos(t0), 0)
        for s in (1, -1):
            rows, tops = [], []
            for f in np.linspace(0, 1, 7):
                rr = .040 + (r - .0125 - .040) * f; mid = s * (width[0] * .5 + (split * r * .62) * max(0, f - .22) ** 1.15 / .78 ** 1.15); w = width[0] * (1 - f) * .52 + width[1] * .36 * f; rr = math.sqrt(max(rr * rr - mid * mid, 1e-4)); z = float(zf(math.hypot(rr, mid))) + .004; o = ex * rr + ey * mid; inn, out = -s * w * .5, s * w * .5
                rows.append([o + ey * inn - Z_ * .030 + Z_ * z, o + ey * inn * .92 + Z_ * (z - .0035), o + ey * out * .55 + Z_ * z, o + ey * out + Z_ * (z - .010), o + ey * out - Z_ * .030 + Z_ * z]); tops.append(o + ey * inn * .80 + Z_ * (z - .0022))
            solo(face, loftm(rows, (0, 1, 2, 3, 4))); solo(edge, sweep(np.array(tops), Z_, unit(np.cross(Z_, along_line(np.array(tops)))), [(-.004, -.0022), (.0016, -.0018), (.0016, .0018), (-.004, .0022)]))
        # one slot in the cover between two blades, with a raised lip
        t1 = t0 + math.pi / spokes; e1, e2 = vec(math.cos(t1), math.sin(t1), 0), vec(-math.sin(t1), math.cos(t1), 0); z = float(zf(r * .74)) - .022; solo(GLASS, plate([(-.052, -.036), (.040, -.060), (.052, -.050), (.052, .050), (.040, .060), (-.052, .036)], e1 * r * .70 + Z_ * (z + .001), e1, e2, .006, .002)); solo(face, [box(e1 * (r * .70 + d) + Z_ * (z + .005), (.0035, .066 + d * .5, .004), .001, (e1, e2)) for d in (-.024, 0, .024)])
        solo(METAL, bolt(ex * (r - .030) + Z_ * (float(zf(r - .03)) + .0035), Z_, .0042))
    z = float(zf(0)); solo(face, turned(Z_ * (z - .020), Z_, [(.066, 0), (.066, .020), (.058, .026), (.040, .027)], 40)); solo(METAL, turned(Z_ * z, Z_, [(.040, .004), (.040, .010), (.034, .013), (.031, .013)], 40)); solo(nut, turned(Z_ * z, Z_, [(.031, .004), (.031, .020), (.026, .025), (.015, .025), (.013, .016), (0, .016)], 6))

def wheel_iris(R=.350, half=.128, rim_r=.272, blades=10, turn_=.55, drop=.020, dish=.022, face=FAN, edge=METAL, nut=ACCENT, blocks=40):
    """a wheel like a camera shutter: broad flat blades, each lying under the next, with a bright cut edge. turn_: how far a blade leans round (radians), drop: how deep its far edge dives"""
    h = half * .80; r = rim_r; solo(DARK, tyre(R, half, r - .004, blocks)); zf = lambda q: h - .008 - dish * (1 - np.clip(q / r, 0, 1) ** 1.8)
    solo(edge, spun([(r - .011, h - .014), (r - .009, h + .001), (r - .002, h + .006), (r + .003, h + .002), (r + .002, h - .012)], 72, (1, 2, 3))); solo(DARK, spun([(r + .002, -h), (r - .016, -h + .01), (r - .026, -.02), (r - .022, h - .040), (r - .011, h - .014)][::-1], 60), spun([(r - .02, h - .075), (0, h - .085)], 48)); q = np.linspace(.050, r - .0125, 9); t = np.linspace(0, 1, 5); da = 2 * math.pi / blades
    for k in range(blades):
        lead = k * da - turn_ * ((q - q[0]) / (r - q[0])) ** 1.3; G = np.array([polar(np.full(5, a), l + da * t * 1.02, float(zf(a)) - drop * (.25 + .75 * min(1, a / r)) * t) for a, l in zip(q, lead)]); solo(face, grid(G, side=Z_)); W = G[:, 0]; solo(DARK, grid(np.stack([W, W - Z_ * .030], 1), side=unit(np.cross(Z_, along_line(W))).mean(0) * (1 if (np.cross(Z_, along_line(W)) * (W - G[:, 1])).sum() > 0 else -1)))
        n = unit(np.cross(Z_, along_line(W))); solo(edge, sweep(W, Z_, n, [(-.006, -.0020), (.0012, -.0016), (.0012, .0016), (-.006, .0020)])); solo(METAL, bolt(G[-2, 1] + Z_ * .0005, Z_, .0036)) if k % 2 == 0 else None
    z = float(zf(0)); solo(face, turned(Z_ * (z - .020), Z_, [(.064, 0), (.064, .022), (.056, .028), (.040, .029)], 40)); solo(METAL, turned(Z_ * z, Z_, [(.040, .004), (.040, .012), (.034, .015), (.031, .015)], 40)); solo(nut, turned(Z_ * z, Z_, [(.031, .004), (.031, .022), (.026, .027), (.015, .027), (.013, .016), (0, .016)], 6))
def wheel_turbine(R=.345, half=.128, rim_r=.262, blades=17, face=FAN, edge=METAL, nut=ACCENT, blocks=40):
    """a wheel of slim turbine blades with a bright rim"""
    h = half * .80; r = rim_r; solo(DARK, tyre(R, half, r - .004, blocks)); solo(edge, spun([(r - .013, h - .012), (r - .010, h + .002), (r - .002, h + .006), (r + .003, h + .002), (r + .002, h - .012)], 72, (1, 2, 3))); solo(DARK, spun([(r + .002, -h), (r - .016, -h + .01), (r - .030, -.02), (r - .026, h - .030), (r - .013, h - .012)][::-1], 60)); solo(face, rise(fan(blades, .050, r - .012, (.030, .060), (.95, .55), .25, h - .036), 0)); solo(DARK, spun([(r - .02, h - .075), (0, h - .085)], 48)); solo(METAL, turned(Z_ * (h - .040), Z_, [(.058, 0), (.058, .022), (.046, .034), (.032, .034)], 40)); solo(nut, turned(Z_ * (h - .040), Z_, [(.032, .02), (.032, .044), (.026, .050), (.014, .050), (.012, .040), (0, .040)], 6))

def wheel_pairs(R=.350, half=.128, rim_r=.276, pairs=10, dish=.030, face=METAL, nut=ACCENT):
    """a calm wheel of slim spokes that stand in pairs, bright faces on dark flanks, a fine ring in the accent colour round the hub"""
    h = half * .80; r = rim_r; solo(DARK, tyre(R, half, r - .004, 40)); zf = lambda q: h - .006 - dish * (1 - np.clip(q / r, 0, 1) ** 1.5)
    solo(face, spun([(r - .010, h - .014), (r - .008, h + .001), (r - .002, h + .005), (r + .003, h + .002), (r + .002, h - .012)], 72, (1, 2, 3))); solo(DARK, spun([(r + .002, -h), (r - .016, -h + .01), (r - .028, -.02), (r - .024, h - .040), (r - .010, h - .014)][::-1], 60))
    for k in range(pairs):
        t = 2 * math.pi * (k + .5) / pairs; ex, ey = vec(math.cos(t), math.sin(t), 0), vec(-math.sin(t), math.cos(t), 0)
        for s in (1, -1):
            rows, tops = [], []
            for f in np.linspace(0, 1, 7): q = .052 + (r - .0095 - .052) * f; m = s * (.0105 + .0130 * f); w = .0068 + .0030 * f; q = math.sqrt(q * q - m * m); o = ex * q + ey * m + Z_ * float(zf(math.hypot(q, m))); rows.append([o + ey * a * w + Z_ * b for a, b in ((-.75, -.034), (-1, -.004), (-.7, 0), (.7, 0), (1, -.004), (.75, -.034))]); tops.append(o + Z_ * .0002)
            solo(FAN, loftm(rows, tuple(range(6)))); solo(face, grid(np.array([[p + ey * a * (.0068 + .0030 * f) * .62 for a in (-1, 1)] for p, f in zip(tops, np.linspace(0, 1, 7))]), side=Z_))
    z = float(zf(0)); solo(FAN, turned(Z_ * (z - .026), Z_, [(.070, 0), (.070, .026), (.064, .031), (.044, .032)], 40)); solo(nut, turned(Z_ * z, Z_, [(.0535, .005), (.0535, .0072), (.0505, .0072), (.0505, .005)], 40)); solo(DARK, turned(Z_ * z, Z_, [(.044, .002), (.044, .010), (.038, .014), (0, .014)], 40)); solo(nut, turned(Z_ * z, Z_, [(.020, .014), (.020, .0160), (.0165, .0160), (.0165, .014)], 32))
    solo(FAN, [bolt(polar(.058, np.array([a]), z + .005)[0], Z_, .0036) for a in np.arange(5) * 2 * math.pi / 5 + .3])

def wheel_box(R=.34, half=.115, rim_r=.226, n=8, face=PAINTED, edge=METAL, nut=ACCENT, blocks=34):
    """a flat rally wheel with square windows, a bolted rim and one big nut"""
    h = half * .80; r = rim_r; solo(DARK, tyre(R, half, r - .004, blocks)); solo(edge, spun([(r - .012, h - .014), (r - .010, h + .002), (r - .002, h + .006), (r + .003, h + .002), (r + .002, h - .012)], 72, (1, 2, 3))); solo(DARK, spun([(r + .002, -h), (r - .010, -h + .01), (r - .014, 0), (r - .013, h - .040)][::-1], 60)); t = h - .006; d = .036; a, b = r - .034, .082
    solo(face, spun([(a, t - d), (a, t - .003), (a + .003, t), (r - .015, t), (r - .012, t - .004)][::-1], 72, ()), spun([(b, t - d), (b, t - .003), (b - .003, t), (.040, t)], 48))
    for k in range(n):
        q = 2 * math.pi * (k + .5) / n; e, f = vec(math.cos(q), math.sin(q), 0), vec(-math.sin(q), math.cos(q), 0); sec = lambda s, w: [e * s + f * -w + Z_ * (t - d), e * s + f * -w + Z_ * (t - .003), e * s + f * (-w + .003) + Z_ * t, e * s + f * (w - .003) + Z_ * t, e * s + f * w + Z_ * (t - .003), e * s + f * w + Z_ * (t - d)]
        solo(face, loftm([sec(b - .006, .0215), sec(a + .004, .030)], (0, 1, 2, 3, 4, 5), caps=False)); solo(DARK, plate([(-.020, -.0045), (.020, -.0045), (.020, .0045), (-.020, .0045)], e * (a + b) / 2 + Z_ * (t + .0002), e, f, .0012, .0004)); solo(METAL, [bolt(polar(r - .0235, np.array([q + s]), t)[0], Z_, .0042) for s in (0, math.pi / n)])
    solo(METAL, [turned(polar(.061, np.array([q]), t)[0], Z_, [(.0085, 0), (.0085, .010), (.006, .012), (0, .012)], 6) for q in np.arange(4) * math.pi / 2 + math.pi / 4]); solo(DARK, turned(Z_ * t, Z_, [(.041, 0), (.041, .004), (.032, .008)], 40)); solo(nut, turned(Z_ * t, Z_, [(.031, 0), (.031, .020), (.026, .025), (.015, .025), (.013, .014), (0, .014)], 6))

# ================================================================== glass and roof
def windscreen(car, side=.036, foot=.030, head=.020, rail='rail', cowl='cowl', header='header'):
    """the windscreen between two hard stations; side, foot, head: how much paint stays around it"""
    a, b = car.B.st[cowl], car.B.st[header]; add(GLASS, car.cutout('skin', [lambda V, A: A[:, 0] - a + foot, lambda V, A: b + head - A[:, 0], car.above(rail, side)], car.zone(0, rail, b - .1, a + .2), deep=.012).moved(-.006))
def roof(car, mat=GLASS, side=.036, front=.014, back=.030, rail='rail', header='header', end='roofend', strips=0):
    """a black roof between the rails, flush, with a hairline round it. strips: raised ribs along it"""
    a, b = car.B.st[header], car.B.st[end]; add(mat, car.cutout('skin', [lambda V, A: A[:, 0] - a + front, lambda V, A: b + back - A[:, 0], car.above(rail, side)], car.zone(0, rail, b - .1, a + .1), deep=.010, b=.006).moved(-.0025))
def side_window(car, front, rear, top=.026, bottom=.018, split=None, rail='rail', belt='belt', lip=PAINTED, r=.003):
    """the side window between roof edge and belt. front, rear: its ends, each ((y, z) low, (y, z) high) as seen from the side. split: y of a thin post. lip, r: material and radius of its edge, e.g. ACCENT, .0055 for a fine trim"""
    ends = [slant(front[0], front[1], SEEN['side']), slant(rear[1], rear[0], SEEN['side'])]; ys = [p[0] for p in (*front, *rear)]; near = car.zone(rail, belt, min(ys) - .05, max(ys) + .05); g = car.cutout('skin', [car.below(rail, top), car.above(belt, bottom), *ends], near, deep=.012, lip=lip, r=r).moved(-.006)
    if split is not None: a, g, _ = cut(g, lambda V, A: split - .010 - V[:, 1]); post, b, _ = cut(a, lambda V, A: V[:, 1] - split - .010); add(DARK, post.moved(.002)); add(GLASS, b)
    add(GLASS, g)
def wipers(car, foot=None, tip=None, n=9):
    """one long arm with its blade on each side, lying on the glass. foot, tip: (x, y), default: from the foot of the windscreen a third of the way up"""
    c, h = car.B.st['cowl'], car.B.st['header']; foot, tip = foot or (.10, c + .03), tip or (.50, c - .28 * (c - h)); a, b = vec(*foot), vec(*tip); q = a + (b - a) * np.linspace(0, 1, n)[:, None]; P, N = car.top(q[:, 0], q[:, 1]); w = unit(np.cross(N, along_line(P))); add(DARK, sweep(P, N, w, [(-.003, -.004), (.004, -.002), (.004, .002), (-.003, .004)])); P2 = P + N * .012; add(DARK, sweep(P2[:6] - w[:6] * .014, N[:6], w[:6], [(-.004, -.006), (.003, -.005), (.003, .005), (-.004, .006)])); add(DARK, turned(P[0] - N[0] * .002 - w[0] * .014, N[0], [(.013, 0), (.013, .016), (.009, .020), (0, .020)], 14))

def rear_window(car, side=.045, head=.030, foot=.030):
    """the glass in the tailgate, between the stations 'roofend' and 'deck'"""
    a, b = car.B.st['roofend'], car.B.st['deck']; add(GLASS, car.cutout('skin', [lambda V, A: A[:, 0] - a + head, lambda V, A: b + foot - A[:, 0], car.above('rail', side)], car.zone(0, 'rail', b - .2, a + .1), deep=.012).moved(-.006))
def rear_wiper(car, foot=None, tip=None):
    """one arm on the rear glass"""
    d = car.B.st['deck']; foot, tip = foot or (0, d + .017), tip or (.36, d + .050); q = vec(*foot) + (vec(*tip) - vec(*foot)) * np.linspace(0, 1, 8)[:, None]; P, N = car.top(q[:, 0], q[:, 1]); w = unit(np.cross(N, along_line(P))); solo(DARK, sweep(P + N * .012, N, w, [(-.004, -.006), (.003, -.005), (.003, .005), (-.004, .006)]), sweep(P[2:] + N[2:] * .002, N[2:], w[2:], [(-.006, -.002), (.008, -.0015), (.008, .0015), (-.006, .002)]), turned(P[0] - N[0] * .004, N[0], [(.020, 0), (.020, .018), (.015, .022), (0, .022)], 20))

# ================================================================== the front
def headlamp(car, corners, chin=.045, ribs=13, shutters=0, deep=.060, near=None, glow=HEAD, frame=GLASS):
    """a deep box in the upper body with a lit field behind fine ribs. corners: 4 points (x, y) seen from above, the first two are the front edge (inner, outer), then outer and inner at the back. chin: a black step in front of the light. shutters: so many glowing blades across instead of the ribs"""
    P = [vec(*p) for p in corners]; xs, ys = [p[0] for p in P], [p[1] for p in P]; core = car.cutout('skin', sides(P, 'top'), lambda V, A: np.maximum(np.maximum(min(xs) - .06 - V[:, 0], V[:, 0] - max(xs) - .06), np.maximum(min(ys) - .06 - V[:, 1], np.maximum(V[:, 1] - max(ys) - .06, A[:, 1] - car.B.c('shoulder', .3)))), deep=deep, b=.010, bez=frame); add(DARK, core.moved(-deep))
    at = lambda u, v, d: (lambda q: (lambda a, n: a[0] + n[0] * d)(*car.top(*q)))((P[0] * (1 - u) + P[1] * u) * (1 - v) + (P[3] * (1 - u) + P[2] * u) * v); c = chin / float(np.linalg.norm(P[3] - P[0])); u0, u1 = .055, .945
    f = lambda v, d, n=9: np.array([at(u, v, d) for u in np.linspace(u0, u1, n)]); S = np.array([f(.02, -.030), f(c, -.024), f(c, -.050)]); add(DARK, grid(S[:2], side=UP), grid(S[1:], side=-AHEAD)) # the step
    chord = lambda v, d: np.linspace(at(u0, v, d), at(u1, v, d), 5)
    if shutters: # lit blades lying across, one behind the other
        add(DARK, [grid(np.array([[at(u, .02, -.050), at(u, .97, -.050)], [at(u, .02, -.006), at(u, .97, -.006)]]), side=X_ * s) for u, s in ((u0 - .012, 1), (u1 + .012, -1))]); pitch = (.93 - c) / shutters; w = float(np.linalg.norm(P[3] - P[0])) * pitch
        for k in range(shutters): v = c + pitch * (k + .75); L = chord(v, -.022 + .008 * k / shutters); add(glow, sweep(L, UP, AHEAD, [(-.016, w * .10), (.004, w * .10), (.0055, w * .07), (-.016, w * .07)])); add(FAN, sweep(L, UP, AHEAD, [(.0045, w * .13), (.0070, w * .13), (-.008, -w * .62), (-.0105, -w * .62)]))
    else:
        L = np.array([f(v, d) for v, d in ((c + .01, -.046), (.45, -.040), (.93, -.020))]); add(glow, grid(L, side=UP)); add(DARK, [grid(np.array([[at(u, .02, -.050), at(u, .97, -.050)], [at(u, .02, -.006), at(u, .97, -.006)]]), side=X_ * s) for u, s in ((u0 - .012, 1), (u1 + .012, -1))])
        for k in range(ribs + 1):
            u = u0 + (u1 - u0) * k / ribs; a, b = at(u, c + .012, -.045), at(u, .93, -.019); P2 = np.stack([a, b]); add(METAL, sweep(P2, UP, X_, [(0, -.0016), (.013, -.0008), (.013, .0008), (0, .0016)]))
    a, b = f(.945, -.022, 7), f(.945, -.006, 7); add(FAN, grid(np.array([a, b]), side=AHEAD)); m = at(.72, .06, -.012); add(METAL, turned(m, UP, [(.006, 0), (.006, .002), (0, .002)], 12))
def light_slot(car, where, a, b, h=.020, line_h=.0075, mat=HEAD, deep=.022, bez=GLASS, lip=PAINTED):
    """a slim light in a dark slot in 'nose' or 'tail': from a = (x, z) to b = (x, z), h high"""
    a, b = vec(*a), vec(*b); u = unit(b - a); n = vec(-u[1], u[0]) * h / 2; end = 1 if where == 'nose' else -1; P = [a - n, b - n + u * h * .3, b + n - u * h * .3, a + n]; core = car.cutout(where, sides(P, 'back'), box_near(P), deep=deep, b=.0025, gap=.0015, r=.002, bez=bez, lip=lip); add(DARK, core.moved(-deep)); k = np.linspace(.04, .96, 9)[:, None] if a[0] > .001 else np.linspace(0, .97, 9)[:, None]; q = a + (b - a) * k; Q, N = car.front(q[:, 0], q[:, 1], -.004, end); w = unit(np.cross(N, along_line(Q))); add(mat, sweep(Q, N, w, [(-.012, -line_h / 2), (-.001, -line_h / 2), (0, -line_h / 2 + .0012), (0, line_h / 2 - .0012), (-.001, line_h / 2), (-.012, line_h / 2)]))
def box_near(P, d=.05):
    """looks only near an outline (x, z)"""
    P = np.array(P); lo, hi = P.min(0) - d, P.max(0) + d; return lambda V, A: np.maximum(np.maximum(lo[0] - V[:, 0], V[:, 0] - hi[0]), np.maximum(lo[1] - V[:, 2], V[:, 2] - hi[1]))
def intake(car, outline, deep=.20, blades=(.16, .40), mesh=True, floor_mat=PAINT2, where='nose', lip=PAINTED, slats=0, wall=DARK):
    """a big opening in the nose (or tail) you can look into: walls, a floor in the second colour, a mesh at the back and upright blades. outline: (x, z), start at x = 0 for one that crosses the middle. blades: their x"""
    P = [vec(*p) for p in outline]; end = 1 if where == 'nose' else -1; core = car.cutout(where, sides(P, 'back'), box_near(P), deep=.030, b=.007, bez=GLASS, lip=lip, along=-AHEAD * end); Q = np.array(P); k = .010 * 1.4; I = inset(Q, .012); I[:, 0] = np.where(Q[:, 0] < 1e-6, 0, I[:, 0]); lo, hi = I.min(0), I.max(0); D = AHEAD * -end
    pt = lambda x, z, d: car.front(x, z, 0, end)[0] + D * d; c = I.mean(0)
    for a, b in zip(I, np.roll(I, -1, 0)):
        if a[0] < 1e-6 and b[0] < 1e-6: continue
        t = np.linspace(0, 1, max(2, int(np.linalg.norm(b - a) / .06) + 1))[:, None]; l = a + (b - a) * t; s0 = pt(l[:, 0], l[:, 1], .028); q = vec(c[0] - l[:, 0].mean(), 0, c[1] - l[:, 1].mean()); flat = abs(b[1] - a[1]) < .3 * abs(b[0] - a[0]); mat = floor_mat if flat and l[:, 1].mean() < c[1] else wall; e = 1 - .10 * (not flat); s1 = s0 + D * deep; s1[:, 2] = c[1] + (s1[:, 2] - c[1]) * .92; add(mat, grid(np.stack([s0, s1], 1), side=q))
    yb = float(car.front(float(lo[0]), float(c[1]), 0, end)[0][1]) - end * (deep + .012); R = [(x, c[1] + (z - c[1]) * .95) for x, z in I]; add(DARK, lid(np.array([(x, yb - end * .02, z) for x, z in R]), AHEAD * end))
    if mesh: o = vec(0, yb, 0); add(FAN, gauze(R, o, X_, Z_, .022, .0030))
    for x in blades:
        z = np.array([np.interp(x, [q[0] for q in sorted(map(tuple, I)) if q[1] < c[1]], [q[1] for q in sorted(map(tuple, I)) if q[1] < c[1]]), np.interp(x, [q[0] for q in sorted(map(tuple, I)) if q[1] > c[1]], [q[1] for q in sorted(map(tuple, I)) if q[1] > c[1]])]); y0, y1 = [float(car.front(x, v, 0, end)[0][1]) for v in z]; outl = [(y0 - end * .030, z[0]), (y1 - end * .040, z[1]), (y1 - end * deep, z[1]), (y0 - end * deep, z[0])]; add(DARK, plate(outl, (x, 0, 0), AHEAD, UP, .008, .002))
    for z in (np.linspace(lo[1], hi[1], slats + 2)[1:-1] if slats else ()): xe = max(np.interp(z, [a[1], b[1]], [a[0], b[0]]) for a, b in zip(I, np.roll(I, -1, 0)) if min(a[1], b[1]) <= z <= max(a[1], b[1]) and a[1] != b[1]); x = np.linspace(lo[0], xe, 12); S, N = car.front(x, 0 * x + z, -.012, end); add(FAN, slat(S, N, .05, .006, .010, 0))
def splitter(car, reach=.045, until=1.86, z=None, th=.012, fence=.075, mat=DARK, edge=None, line_='skirt'):
    """a flat blade round the chin, with upright ends in front of the wheels. reach: how far it sticks out, until: y where it ends"""
    P, N = car.ring(1, line_, until, 40); z = P[:, 2] * 0 + (P[:, 2].min() - .010 if z is None else z); P = np.c_[P[:, :2], z]; k = smooth(P[:, 1], until - .02, until + .22)[:, None]; U = N * (.35 + .65 * k); f = reach; add(mat, sweep(P, U, UP, [(-.12, 0), (f - .003, 0), (f, .003), (f, th - .004), (f - .006, th), (-.12, th + .010)]))
    if edge is not None: add(edge, sweep(P + UP * (th - .001), U, UP, [(f - .012, 0), (f - .0055, 0), (f - .0055, .0024), (f - .012, .0024)]))
    k = np.argmin(np.abs(P[:, 1] - (until + .16))); q = P[k:]; o = q + U[k:] * (f - .010); h = np.linspace(.25, 1, len(q)) * fence; add(mat, grid(np.stack([o, o + UP * h[:, None]], 1), side=X_), grid(np.stack([o - N[k:] * .007, o - N[k:] * .007 + UP * h[:, None]], 1), side=-X_), sweep(o + UP * h[:, None] - N[k:] * .0035, UP, N[k:], [(-.004, -.0035), (0, -.0035), (.001, 0), (0, .0035), (-.004, .0035)]))
    b = np.arange(3, len(P) - 12, 5); add(METAL, [bolt(P[i] + U[i] * f * .35 + UP * (th + .001), UP, .0045) for i in b])
def duct(car, where, outline, deep=.10, vanes=2, mat=FAN, lip=PAINTED):
    """a small upright air duct in 'nose' or 'tail', dark inside, with slim vanes. outline: (x, z), convex"""
    P = [vec(*p) for p in outline]; end = 1 if where == 'nose' else -1; core = car.cutout(where, sides(P, 'back'), box_near(P), deep=deep, b=.005, gap=.0025, along=-AHEAD * end, lip=lip); add(DARK, M(core.V - AHEAD * end * deep, core.N, core.F, core.A)); I = inset(np.array(P), .010)
    for z in np.linspace(I[:, 1].min(), I[:, 1].max(), vanes + 2)[1:-1]:
        c = sorted(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(I, np.roll(I, -1, 0)) if (a[1] - z) * (b[1] - z) < 0)
        if len(c) == 2: x = np.linspace(c[0], c[1], 4); S, N = car.front(x, 0 * x + z, -.012, end); add(mat, slat(S, N, .05, .005, .008, 0))
def studs(car, points, view='top', r=.0065, mat=METAL):
    """quick fasteners: small round caps with a slot, at points (x, y) from above or (y, z) from the side"""
    P = np.array(points, float); S, N = (car.top if view == 'top' else car.side)(P[:, 0], P[:, 1])
    for p, n in zip(S, N): add(DARK, turned(p - n * .001, n, [(r * 1.5, 0), (r * 1.5, .0014), (r * 1.2, .0018)], 16)); add(mat, turned(p, n, [(r * 1.15, 0), (r * 1.15, .0016), (r, .0022), (0, .0022)], 16)); u = unit(np.cross(n, X_ + .4 * Y_)); add(DARK, box(p + n * .0023, (r * 1.5, r * .28, .0006), .0002, (u, np.cross(n, u))))
def visor(car, end, z, x1, h0=.030, h1=.066, split=.50, light=None, centre=None, deep=.045, lens=4):
    """a slim dark band across the whole nose (end = 1) or tail (-1) that opens outwards. Inside, a fine line in the middle and two lines of light that part towards the corner, small lenses between them.
    z: its middle, x1: how far out, h0, h1: height in the middle and at the corner, split: x where the lamp begins, lens: how many, light, centre: materials (default: white in front, red at the back)"""
    light = light if light is not None else HEAD if end > 0 else TAIL; centre = light if centre is None else centre; where = 'nose' if end > 0 else 'tail'; up = lambda x, k: z + k * (h0 + (h1 - h0) * np.asarray(x) / x1) / 2; P = [(0, up(0, -1)), (x1 - h1 * .8, up(x1 - h1 * .8, -1)), (x1, up(x1, 1)), (0, up(0, 1))]
    core = car.cutout(where, sides(P, 'back'), box_near([vec(*p) for p in P]), deep=deep, b=.004, gap=.002); add(DARK, core.moved(-deep))
    def bar_(x, k, h, mat, d=-.007, back=.030): S, N = car.front(x, up(x, k), d, end); w = unit(np.cross(N, along_line(S))); w = w * np.sign(w[:, 2:].sum()); add(mat, sweep(S, N, w, [(-back, -h / 2), (-.0015, -h / 2), (0, -h / 2 + .0013), (0, h / 2 - .0013), (-.0015, h / 2), (-back, h / 2)]))
    bar_(np.linspace(0, split - .030, 12), 0, .0050, centre)
    xe = lambda k: x1 - h1 * (.4 - .4 * k) - .020
    for k in (.42, -.42): x = np.linspace(split, xe(k), 12); bar_(x, k, .0065, light, back=.004); bar_(x, k, .0095, DARK, d=-.011) # a line of light on a dark shelf, or the whole box fills with light
    a = np.array([[split - .010, -.62], [split - .010, .62]]); S, N = car.front(a[:, 0], up(a[:, 0], a[:, 1]), -.004, end); add(FAN, sweep(S, N, X_, [(-.040, -.002), (0, -.002), (0, .002), (-.040, .002)]))
    for x in np.linspace(split + .045, xe(0) - .040, lens): S, N = car.front([x], [z], -.026, end); r = (h0 + (h1 - h0) * x / x1) * .19; add(METAL, turned(S[0], N[0], [(r * 1.25, -.02), (r * 1.25, .004), (r, .005), (r * .92, .001)], 20)); add(GLASS, turned(S[0], N[0], [(r * .92, .001), (r * .5, .0035), (0, .004)], 20))
def apron(car, end, until, z, reach=.026, th=.011, mat=DARK, edge=ACCENT):
    """a flat blade round the lower edge of the nose (end = 1) or tail (-1) with a fine line in its edge. until: the y where it has run out in the flank"""
    P, N = car.ring(end, 'skirt', until, 40); P = np.c_[P[:, :2], 0 * P[:, 2] + z]; k = smooth(end * P[:, 1], end * until, end * until + .30)[:, None]; f = reach * (.15 + .85 * k)
    U = N * f; add(mat, sweep(P, U, UP, [(-3, 0), (.88, 0), (1, .003), (1, th - .003), (.9, th), (-3, th + .010)])); add(edge, sweep(P + U + UP * th / 2, N, UP, [(-.004, -.0022), (.0012, -.0022), (.0012, .0022), (-.004, .0022)]))
    add(METAL, [bolt(P[i] + U[i] * .45 + UP * (th + .001), UP, .0040) for i in range(4, len(P) - 14, 6)]) if end > 0 else None
def louvres(car, corners, n=5, deep=.035, mat=FAN, seen='top', lip=PAINTED, lines=None):
    """a field of slats that lies in the skin, e.g. over the front wheel. corners: 4 points, (x, y) from above or (y, z) from the side; the slats run from the side 1-2 to the side 4-3. lines: between which lines of the body it lies, seen from the side, e.g. ('rail', 'belt') for the pillar behind the window"""
    P = [vec(*p) for p in corners]; hit = car.top if seen == 'top' else car.side; Q = np.array(P); lo, hi = Q.min(0) - .04, Q.max(0) + .04; i, j = (0, 1) if seen == 'top' else (1, 2); core = car.cutout('skin', sides(P, seen), lambda V, A: np.maximum(np.maximum(lo[0] - V[:, i], V[:, i] - hi[0]), np.maximum(lo[1] - V[:, j], np.maximum(V[:, j] - hi[1], (A[:, 1] - car.B.c('shoulder', .2)) if seen == 'top' else car.zone(*(lines or ('shoulder', 'skirt')), lo[0], hi[0])(V, A)))), deep=deep, b=.004, gap=.002, lip=lip); add(DARK, core.moved(-deep))
    for k in range(n):
        f = (k + .5) / n; a, b = P[0] + (P[3] - P[0]) * f, P[1] + (P[2] - P[1]) * f; q = a + (b - a) * np.linspace(.035, .965, 7)[:, None]; S, N = hit(q[:, 0], q[:, 1]); w = unit(np.cross(N, along_line(S))); w = w * np.sign(w[:, 1:2].sum() if seen == 'top' else w[:, 2:].sum()); h = np.linalg.norm(P[3] - P[0]) / n; add(mat, sweep(S, N, w, [(-.0015, -h * .24), (0, -h * .18), (-.006, h * .22), (-.013, h * .24), (-.016, h * .12)]))

def lamp_box(car, where, x0, x1, z0, z1, mat=HEAD, cells=None, deep=.085, wide=.0125):
    """a square lamp in the nose or tail: a deep box, a frame of light just inside, then either steps that lead to a lens, or a field of cells, e.g. ('RRR', 'A.W'), from the middle of the car outwards"""
    end = 1 if where == 'nose' else -1; D = AHEAD * end; P = square(x0, x1, z0, z1); core = car.cutout(where, sides(P, 'back'), box_near(P), deep=deep, b=.008, gap=.002, along=-D, bez=DARK); add(DARK, M(core.V - D * deep, core.N, core.F, core.A))
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2; pt = lambda x, z, d: car.front(np.array([x]), np.array([z]), 0, end)[0][0] - D * d
    def frame(i, d, w, thick, m): q = square(x0 + i, x1 - i, z0 + i, z1 - i); bar([pt(*p, d) for p in [(xm, z0 + i)] + q[1:] + q[:1] + [(xm, z0 + i)]], D, [(-thick, -w / 2), (-.0015, -w / 2), (0, -w / 2 + .0015), (0, w / 2 - .0015), (-.0015, w / 2), (-thick, w / 2)], m)
    e = .021; frame(e, .012, wide, .006, mat); frame(e, .018, wide + .008, .060, DARK)
    if cells is None:
        for k in range(2): frame(e + .020 + .014 * k, .022 + .012 * k, .0095, .050, FAN if k % 2 == 0 else DARK)
        i = e + .045; w, h = x1 - x0 - 2 * i, z1 - z0 - 2 * i; c = pt(xm, zm, .052); s = square(-w / 2, w / 2, -h / 2, h / 2); add(GLASS, plate(s, c, X_, UP, .010, .003)); g = .006
        for a in (-1, 1):
            for b in (-1, 1): add(mat, plate(square(-w * .19, w * .19, -h * .19, h * .19), c + X_ * a * (w * .23) + UP * b * h * .23 + D * .005, X_, UP, .004, .001))
    else:
        i = e + .020; W, H = x1 - x0 - 2 * i, z1 - z0 - 2 * i; m, n = len(cells), len(cells[0]); g = .008; w, h = (W - g * (n - 1)) / n, (H - g * (m - 1)) / m
        for r, row in enumerate(cells):
            for k, t in enumerate(row): c = pt(x0 + i + w / 2 + k * (w + g), z1 - i - h / 2 - r * (h + g), .026); add(DARK, plate(square(-w / 2, w / 2, -h / 2, h / 2), c - D * .012, X_, UP, .020, .002)); add({'R': mat, 'A': ACCENT, 'W': HEAD}.get(t, GLASS), plate(square(-w * .42, w * .42, -h * .42, h * .42), c, X_, UP, .006, .0015))
def pixel(car, where, x, z, s=.034, mat=AMBER, h=None):
    """a small square light, flush in the nose or tail"""
    h = h or s; end = 1 if where == 'nose' else -1; P = square(x - s / 2, x + s / 2, z - h / 2, z + h / 2); D = AHEAD * end; core = car.cutout(where, sides(P, 'back'), box_near(P), deep=.014, b=.003, gap=.0015, r=.002, along=-D); add(DARK, M(core.V - D * .014, core.N, core.F, core.A)); add(mat, plate(square(-s * .38, s * .38, -h * .38, h * .38), car.front(np.array([x]), np.array([z]), 0, end)[0][0] - D * .007, X_, UP, .006, .0015))
def pod(x, y, z, w=.180, h=.152, d=.075, mat=AMBER, bezel=METAL, foot=None):
    """an extra lamp: a square box with a deep rim, two bars of light behind a stone guard, on a bracket. y: its front, d: its depth, foot: z of what it stands on"""
    o = vec(x, y, z); k = .016; a = np.array([(w / 2, -h / 2 + k), (w / 2, h / 2 - k), (w / 2 - k, h / 2), (-w / 2 + k, h / 2), (-w / 2, h / 2 - k), (-w / 2, -h / 2 + k), (-w / 2 + k, -h / 2), (w / 2 - k, -h / 2)]); ring = lambda q, t: o + np.stack([q[:, 0], 0 * q[:, 0] - t, q[:, 1]], -1); H = tuple(range(8))
    add(DARK, loftm([ring(a * .72, d), ring(a * .94, d * .62), ring(a, d * .5), ring(a, .004), ring(inset(a, .004), 0)], H, caps=False), lid(ring(a * .72, d), -Y_)); add(bezel, loftm([ring(inset(a, .004), .002), ring(inset(a, .004), -.0015), ring(inset(a, .010), -.0015), ring(inset(a, .010), .002)], H, caps=False))
    inn = loftm([ring(inset(a, .010), -.0014), ring(inset(a, .014), .022)], H, caps=False); inn.N = -inn.N; add(DARK, turn(inn)); add(GLASS, lid(ring(inset(a, .013), .020), Y_)); W, Q = w - .046, h - .046
    for s in (1, -1): add(mat, plate(square(-W / 2, W / 2, -.0105, .0105), o + UP * s * Q * .25 - Y_ * .014, X_, UP, .010, .002)); add(FAN, plate(square(-W / 2, W / 2, -.0020, .0020), o + UP * s * Q * .25 + UP * .020 - Y_ * .012, X_, UP, .012, .0008))
    add(DARK, [box(o + X_ * u * W + UP * 0 - Y_ * .002, (.0035, .004, h - .024), .0008) for u in (-.25, 0, .25)]); add(METAL, [bolt(o + X_ * s * (w / 2) + UP * 0 - Y_ * d * .30, X_ * s, .0058) for s in (1, -1)])
    if foot is not None: add(FAN, box((x, y - d * .42, (z - h / 2 + foot) / 2), (.050, .026, z - h / 2 - foot + .01), .002), box((x, y - d * .42, foot + .002), (.085, .040, .006), .0015)); add(METAL, [bolt((x + s * .034, y - d * .42, foot + .005), UP, .004) for s in (1, -1)])
def skid_plate(path_, half, ribs=(.09, .20, .31), th=.007, mat=METAL):
    """a bent metal plate under the nose or tail, with ribs, slots and bolts. path_: (y, z) from the outer edge under the car"""
    P = np.array([(0, *p) for p in path_]); P = np.stack([0 * (t := np.linspace(0, 1, 18)), *[np.interp(t, np.linspace(0, 1, 60), wire(P, 60)[:, i]) for i in (1, 2)]], -1); T = along_line(P); U = np.cross(T, X_); U = U * np.sign(-U[-1, 2]); add(mat, sweep(P, U, X_, [(0, 0), (th, 0), (th, half - .03), (th * .4, half), (0, half)]))
    for x in ribs: add(mat, sweep(P[5:], U[5:], X_, [(th - .001, x - .011), (th + .006, x - .006), (th + .006, x + .006), (th - .001, x + .011)]))
    at = lambda x, k: P[k] + X_ * x + U[k] * th
    for x in [(a + b) / 2 for a, b in zip(ribs, ribs[1:])]: add(DARK, [plate(square(-.026, .026, -.010, .010), at(x, k) + U[k] * .0004, X_, T[k], .0012, .0003) for k in (3, 5)])
    add(DARK, [bolt(at(half - .045, k), U[k], .007) for k in (1, 6, 12, 16)], [bolt(at(.045, k), U[k], .007) for k in (1, 12)])
@extra
def scoop(car, y0, y1, w, h, mat=PAINT2, vanes=2):
    """a flat box on the bonnet or the roof with its mouth in front (y0), running out into the skin at y1. w: half its width, h: its height"""
    z0, z1 = [float(car.top([0.], [y])[0][0, 2]) for y in (y0, y1)]; k = .022; f = np.linspace(0, 1, 7); rows = []
    ring = lambda y, zb, t, i=0: np.array([(-w + i, y, zb - .02), (-w * .90 + i, y, zb + t - k - i), (-w * .90 + k, y, zb + t - i), (w * .90 - k, y, zb + t - i), (w * .90 - i, y, zb + t - k - i), (w - i, y, zb - .02)])
    for a in f: rows.append(ring(y0 + (y1 - y0) * a, z0 + (z1 - z0) * a, h * (1 - a ** 2.2) + .002))
    H = tuple(range(6)); solo(mat, loftm(rows, H, caps=False)); g = [ring(y0, z0, h), ring(y0 + .001, z0, h, .005), ring(y0 - .07, z0, h, .007)]; solo(ACCENT, loftm(g[:2], H, caps=False)); q = loftm(g[1:], H, caps=False); q.N = -q.N; solo(DARK, turn(q)); solo(FAN, gauze(g[2][:, [0, 2]], (0, y0 - .045, 0), X_, UP, .014, .0022)); solo(DARK, lid(g[2], Y_))
    solo(FAN, [box((x, y0 - .030, z0 + h * .5 - .005), (.004, .05, h - .008), .001) for x in np.linspace(-w, w, vanes + 2)[1:-1]])
def rub_strip(car, where, z, x1, h=.034, bolts=(.10, .30, .50)):
    """a sunk black band in the bumper with a rubber in it, from the middle to x1"""
    end = 1 if where == 'nose' else -1; P = square(0, x1, z - h / 2, z + h / 2); D = AHEAD * end; core = car.cutout(where, sides(P, 'back'), box_near(P), deep=.016, b=.003, gap=.0015, r=.002, along=-D, bez=DARK); add(DARK, M(core.V - D * .016, core.N, core.F, core.A)); x = np.linspace(0, x1 - .010, 9); S, N = car.front(x, 0 * x + z, -.006, end); add(FAN, sweep(S, N, UP, [(-.012, -.0095), (-.002, -.0095), (0, -.0075), (0, .0075), (-.002, .0095), (-.012, .0095)]))
    for a in bolts: S, N = car.front(np.array([a]), np.array([z]), -.006, end); add(METAL, bolt(S[0], N[0], .005))

# ================================================================== shut lines
def rounded(points, r=.03, n=6):
    """a line of straight pieces with its corners rounded: points (a, b) or (a, b, radius)"""
    P = [vec(*p[:2]) for p in points]; out = [P[0]]
    for i in range(1, len(P) - 1): a, b, c = P[i - 1], P[i], P[i + 1]; d = min(points[i][2] if len(points[i]) > 2 else r, .45 * np.linalg.norm(a - b), .45 * np.linalg.norm(c - b)); u, v = b + unit(a - b) * d, b + unit(c - b) * d; out += [u * (1 - t) ** 2 + 2 * t * (1 - t) * b + v * t * t for t in np.linspace(0, 1, n if d > .004 else 1)]
    return [tuple(p) for p in out + [P[-1]]]
def bonnet(car, points, w=.0029):
    """the shut line of the front lid, drawn from above: (x, y) from the outside at the windscreen to the middle at the front. A third number in a point is the radius of that corner"""
    points = rounded(points); f = lambda V, A: path(V[:, 0], V[:, 1], points); ys = [p[1] for p in points]; car.seam(f, lambda V, A: np.maximum(np.maximum(np.abs(f(V, A)) - .06, A[:, 1] - car.B.c('shoulder', -.2)), np.maximum(min(ys) - .05 - V[:, 1], V[:, 1] - max(ys) - .001 - car.B.st.get('cowl', 9))), w=w)
def door(car, points, w=.0029, top='belt'):
    """the shut line of a door, drawn from the side: (y, z) from the foot of the windscreen, down, along the sill and up again behind the window. A third number in a point is the radius of that corner"""
    points = rounded(points); f = lambda V, A: path(V[:, 1], V[:, 2], points); ys = [p[0] for p in points]; k = car.B.c(top); car.seam(f, lambda V, A: np.maximum(np.maximum(np.abs(f(V, A)) - .07, k + .02 - A[:, 1]), np.maximum(min(ys) - .06 - V[:, 1], V[:, 1] - max(ys) - .06)), w=w)
def panel_line(car, points, seen='side', w=.0026, where=('skin',), lines=(0, 99)):
    """any other shut line. points in the view `seen`: 'side' (y, z), 'top' (x, y), 'back' (x, z)"""
    points = rounded(points); xy = SEEN[seen]; f = lambda V, A: path(*xy(V), points); lo, hi = np.min(points, 0) - .004, np.max(points, 0) + .004; flat = hi - lo < .12; lo, hi = lo - flat * .06, hi + flat * .06 # a level or upright line needs room beside it, or the net misses it
    def near(V, A): u, v = xy(V); d = np.maximum(np.abs(f(V, A)) - .06, np.maximum(np.maximum(lo[0] - u, u - hi[0]), np.maximum(lo[1] - v, v - hi[1]))); return np.maximum(d, np.maximum(lines[0] - A[:, 1], A[:, 1] - lines[1])) if where == ('skin',) else d
    car.seam(f, near, where, w=w)

# ================================================================== the flanks
def side_intake(car, outline, blades=6, deep=.13, lip=PAINT2, mat=FAN, lines=('shoulder', 'skirt')):
    """the big air intake in the side, with blades that follow the skin. outline: (y, z), at least three points"""
    P = np.array(outline, float); near = lambda V, A: np.maximum(car.zone(lines[0], lines[1], P[:, 0].min() - .06, P[:, 0].max() + .06)(V, A), np.maximum(P[:, 1].min() - .06 - V[:, 2], V[:, 2] - P[:, 1].max() - .06)); core = car.cutout('skin', sides(outline, 'side'), near, deep=deep, along=unit(vec(-1, -.35, 0)), b=.008, bez=GLASS, lip=lip); q = core.moved(0); add(DARK, M(q.V + unit(vec(-1, -.35, 0)) * deep, q.N, q.F, q.A)); I = inset(P, .013)
    for z in np.linspace(I[:, 1].min(), I[:, 1].max(), blades + 2)[1:-1]:
        c = sorted(a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in zip(I, np.roll(I, -1, 0)) if (a[1] - z) * (b[1] - z) < 0)
        if len(c) == 2 and c[1] - c[0] > .03: S, N = car.side(np.linspace(c[0] - .004, c[1] + .004, 7), np.full(7, z)); add(mat, slat(S, N, deep * .7, .007, .022, -.012))
def side_skirt(car, y0, y1, reach=.030, th=.014, mat=DARK, line_='skirt', edge=None, fin=True):
    """a blade along the lower edge between the wheels; its rear end turns up"""
    B = car.B; q = np.linspace(y1, y0, 24); P = np.array([B.at(line_, y) for y in q]); N = np.tile(X_, (24, 1)); u = np.linspace(0, 1, 24); r = reach * (.35 + .65 * smooth(u, 0, .35)); U = N * r[:, None]; add(mat, sweep(P - UP * .004, U, UP, [(-3, 0), (.9, 0), (1, .003), (1, th - .004), (.85, th), (-3, th + .008)]))
    e_ = slice(0, 20 if fin else 24)
    if edge is not None: add(edge, sweep((P + U - N * reach)[e_] + UP * (th - .005), N[e_], UP, [(-.004 + reach, 0), (reach + .0012, 0), (reach + .0012, .0028), (-.004 + reach, .0028)]))
    if fin: e = P[-1] + X_ * (reach * .82); add(mat, plate([(0, 0), (.20, 0), (.17, .012), (.012, .088), (-.012, .080)], e + UP * .004, AHEAD, UP, .008, .002))
def handle(car, y, z, w=.15, h=.024):
    """a flush door handle: a thin gap round a flap that stands a hair proud, with a dark grip at one end"""
    P = [(y - w / 2, z - h / 2), (y + w / 2 - h * .6, z - h / 2), (y + w / 2, z + h / 2), (y - w / 2 + h * .6, z + h / 2)]; near = lambda V, A: np.maximum(np.maximum(np.abs(V[:, 1] - y) - w * .8, np.abs(V[:, 2] - z) - h * 2.5), .3 - V[:, 0]); g = car.cutout('skin', sides(P, 'side'), near, deep=.014, b=.0012, gap=.0008, r=.0015, bez=DARK); grip, flap, _ = cut(g, lambda V, A: V[:, 1] - (y - w * .20)); add(PAINTED, flap.moved(.0010)); add(DARK, grip.moved(-.014))
def disc(car, y, z, r=.032, mat=METAL, view='side', inner=DARK):
    """a round flush cap, e.g. for fuel or charging, with a ring and three screws. view 'top': y is x and z is y"""
    S, N = (car.side if view == 'side' else car.top)([y], [z]); p, n = S[0], N[0]; add(DARK, turned(p - n * .003, n, [(r * 1.12, 0), (r * 1.12, .0036), (r * 1.03, .0036)], 32)); add(mat, turned(p - n * .003, n, [(r * 1.03, 0), (r * 1.03, .0055), (r * .98, .0062), (r * .80, .0062)], 32)); add(inner, turned(p - n * .003, n, [(r * .80, .0050), (0, .0050)], 32)); u = unit(np.cross(n, UP)); v = np.cross(n, u); add(METAL, [bolt(p + n * .0018 + (u * math.cos(a) + v * math.sin(a)) * r * .52, n, r * .085) for a in (.5, 2.6, 4.7)], box(p + n * .0024, (r * .9, r * .10, .0012), .0003, (unit(u + v * .4), unit(v - u * .4))))
def gill(car, y, z0, z1, w=.050, lean=.10, mat=ACCENT):
    """a tall slim outlet behind the front wheel with one bright blade standing in it. y: its front edge at the bottom, lean: how far its top lies further back"""
    P = [(y - w, z0), (y, z0), (y - lean, z1), (y - lean - w * .55, z1)]; near = lambda V, A: np.maximum(np.maximum(y - lean - w - .08 - V[:, 1], V[:, 1] - y - .05), np.maximum(z0 - .05 - V[:, 2], np.maximum(V[:, 2] - z1 - .05, car.B.c('shoulder', .1) - A[:, 1])))
    core = car.cutout('skin', sides(P, 'side'), near, deep=.040, b=.004, gap=.002); add(DARK, core.moved(-.040)); t = np.linspace(.04, .96, 9); a = vec(y - w * .46, z0) + (vec(y - lean - w * .26, z1) - vec(y - w * .46, z0)) * t[:, None]; S, N = car.side(a[:, 0], a[:, 1]); w_ = unit(np.cross(N, along_line(S))); add(mat, sweep(S, N, w_, [(-.030, -.0022), (.001, -.0022), (.001, .0022), (-.030, .0022)]))
def pull(car, y0, y1, z, h=.017, mat=ACCENT):
    """a flush door pull: a slim recess with a bright bar in it. y0, y1: its rear and front end"""
    P = [(y0, z - h / 2), (y1 - h * .8, z - h / 2), (y1, z + h / 2), (y0 + h * .8, z + h / 2)]; near = lambda V, A: np.maximum(np.maximum(y0 - .06 - V[:, 1], V[:, 1] - y1 - .06), np.maximum(np.abs(V[:, 2] - z) - .06, .3 - V[:, 0]))
    core = car.cutout('skin', sides(P, 'side'), near, deep=.016, b=.002, gap=.001, r=.002, bez=DARK); add(DARK, core.moved(-.016)); y = np.linspace(y0 + h * .9, y1 - h * .9, 7); S, N = car.side(y, 0 * y + z); add(mat, sweep(S, N, UP, [(-.012, -.0028), (-.0002, -.0028), (.0008, 0), (-.0002, .0028), (-.012, .0028)]))
def side_step(car, y0, y1, reach=.088, th=.024, pads=9, edge=ACCENT):
    """a board along the sill between the arches: grip pads on top, a coloured line in its face, brackets under it. reach: how far it stands out from the lower edge"""
    y = np.linspace(y0, y1, 16); P = np.array([car.B.at('skirt', v) for v in y]) + UP * .010; h = th / 2; add(DARK, sweep(P, X_, UP, [(-.05, -h), (reach - .005, -h), (reach, -h + .005), (reach, h - .003), (reach - .003, h), (-.05, h)])); add(edge, sweep(P, X_, UP, [(reach - .002, -.0032), (reach + .0012, -.0032), (reach + .0012, .0032), (reach - .002, .0032)]))
    for v in np.linspace(y0 + .07, y1 - .07, pads): p = car.B.at('skirt', v) + UP * (.010 + h); add(FAN, box(p + X_ * (reach - .030), (.044, .070, .005), .0015)); add(METAL, bolt(p + X_ * (reach - .030) + UP * .0025, UP, .0038))
    for v in np.linspace(y0 + .16, y1 - .16, 3): p = car.B.at('skirt', v); add(FAN, plate([(-.06, -.002), (reach - .020, -.002), (-.06, -.030)], p + UP * 0, X_, UP, .030, .002))
@extra
def mud_flap(y, x0, x1, z0, z1, mat=ACCENT):
    """a flap behind a wheel, on a bolted strip"""
    n = unit(vec(0, -1, .10)); u = unit(np.cross(X_, n)); u = u * np.sign(u[2]); xm = (x0 + x1) / 2; w = (x1 - x0) / 2; o = vec(xm, y, z1); add(mat, plate([(-w, z0 - z1 + .02), (-w + .02, z0 - z1), (w - .02, z0 - z1), (w, z0 - z1 + .02), (w, 0), (-w, 0)], o, X_, u, .006, .0015)); add(DARK, plate(square(-w - .003, w + .003, -.028, .004), o, X_, u, .014, .002)); add(METAL, [bolt(o + X_ * a - UP * .012 - Y_ * s * .007, -Y_ * s, .005) for a in (-w * .7, 0, w * .7) for s in (1,)])
@extra
def box_mirror(car, y, x0, reach=.115, rise_=.075, mat=PAINT2, stripe=ACCENT):
    """a square mirror on a short flat arm. y, x0: its foot"""
    p = car.top([x0], [y])[0][0]; o = p + vec(reach, -.015, rise_); add(DARK, loftm([[c + AHEAD * a * k + UP * b for a, b in ((.030, 0), (.012, .007), (-.026, .004), (-.026, -.004), (.012, -.007))] for c, k in ((p - UP * .01, 1.1), (p + vec(reach * .35, -.004, rise_ * .55), .9), (o - X_ * .05 - UP * .012, .9))], (0, 1, 2, 3, 4)))
    ring = lambda t, k: [o + vec(a * .072 * k, t, b * .046 * k) for a, b in ((-1, -.72), (-.84, -1), (.84, -1), (1, -.72), (1, .72), (.84, 1), (-.84, 1), (-1, .72))]; H = tuple(range(8)); add(mat, loftm([ring(.060, .62), ring(.046, .86), ring(.010, 1), ring(-.040, 1)], H)); add(DARK, loftm([ring(-.0395, .97), ring(-.046, .97)], H)); add(GLASS, loftm([ring(-.045, .88), ring(-.0475, .88)], H)); add(stripe, box(o + vec(.0722, -.012, 0), (.0024, .030, .060), .0008))
@extra
def mirror(car, y, x0, reach=.17, rise_=.070, mat=PAINT2, arm=DARK, light=AMBER, length=.175, w=.040, h=.027):
    """a slim camera mirror: a sharp wedge on a flat arm. y, x0: its foot on the top or the shoulder, reach: how far out, rise_: how far up, w and h: half its width and height"""
    S, N = car.top([x0], [y]); p, n = S[0], N[0]; o = p + vec(reach, -.030, rise_); add(DARK, plate([(-.040, -.014), (.034, -.016), (.046, 0), (.034, .016), (-.040, .014)], p + n * .001, AHEAD, unit(np.cross(n, AHEAD)), .010, .002)); L = np.array([p + n * .003, p + vec(reach * .30, -.008, rise_ * .74), o + vec(-w * .7, 0, -.006)]); add(arm, loftm([[l + AHEAD * a * k + UP * b for a, b in ((.034, -.001), (.012, .006), (-.030, .003), (-.030, -.003), (.012, -.005))] for l, k in zip(L, (1, .85, 1))], (0, 1, 2, 3, 4)))
    ring = lambda f, k, up_: [o + vec(a * w * k, length * (.42 - f), b * h * k + up_) for a, b in ((-1, -.55), (-.55, -1), (.80, -.80), (1.08, .05), (.70, .92), (-.86, .80))]; hexa = tuple(range(6)); add(mat, loftm([ring(0, .16, -.004), ring(.10, .52, -.002), ring(.42, .90, 0), ring(.94, 1, .002)], hexa)); add(arm, loftm([ring(.935, 1.03, .002), ring(1., 1.03, .002)], hexa)); add(GLASS, loftm([ring(.99, .84, .002), ring(1.012, .84, .002)], hexa))
    q = np.array([ring(f, k * 1.012, .001)[3] for f, k in ((.20, .64), (.42, .90), (.80, .98))]); add(light, sweep(q, X_, UP, [(-.006, -.0022), (.0010, -.0022), (.0010, .0022), (-.006, .0022)]))

# ================================================================== the back
def tail_light(car, z, x0, x1, bars=2, step=.020, h=.0075, slope=0., deep=.030, pad=.012, mat=TAIL):
    """thin red lines across the back in a black slot. z: height, x0, x1: where it runs (0 = through the middle), slope: how much it climbs outwards"""
    H = (bars - 1) * step + h + 2 * pad; zz = lambda x: z + slope * (x - x0); P = [(x0, zz(x0) - H / 2), (x1 - H * .35, zz(x1) - H / 2), (x1, zz(x1) + H / 2), (x0, zz(x0) + H / 2)]; core = car.cutout('tail', sides(P, 'back'), box_near(P), deep=deep, b=.004, gap=.002); add(DARK, core.moved(-deep))
    for i in range(bars): v = -((bars - 1) / 2 - i) * step; x = np.linspace(x0 + (.012 if x0 > 0 else 0), x1 - H * .35 + (H * .35) * (v + H / 2) / H - .012, 12); S, N = car.back(x, zz(x) + v, -.003); add(mat, sweep(S, N, UP, [(-.022, -h / 2), (-.0015, -h / 2), (0, -h / 2 + .0015), (0, h / 2 - .0015), (-.0015, h / 2), (-.022, h / 2)])); add(FAN, sweep(S - N * .022, N, UP, [(-.010, -h), (0, -h), (0, h), (-.010, h)]))
def exhaust(x, y, z, w=.150, h=.090, cut_=.026, length=.20, solo_=False, glow=None, shell_=BLUED, slant_=.0):
    """an angular exhaust with a bright lip, black inside, a mesh deep in it (or a fire: glow=JET; two of them easily look like eyes). y: its mouth. slant_: how far the top edge stands back"""
    a = np.array([(w / 2, -h / 2 + cut_), (w / 2, h / 2 - cut_), (w / 2 - cut_, h / 2), (-w / 2 + cut_, h / 2), (-w / 2, h / 2 - cut_), (-w / 2, -h / 2 + cut_), (-w / 2 + cut_, -h / 2), (w / 2 - cut_, -h / 2)]); o = vec(x, y, z); R = lambda q, d: o + np.stack([q[:, 0], d + slant_ * (q[:, 1] / h + .5), q[:, 1]], -1); hand = solo if solo_ else add; H = tuple(range(8))
    hand(shell_, loftm([R(a * .8, length), R(a, length * .7), R(a, .014)], H, caps=False)); hand(METAL, loftm([R(a, .014), R(a, .002), R(inset(a, .002), 0), R(inset(a, .009), 0), R(inset(a, .011), .004)], H, caps=False)); inn = loftm([R(inset(a, .011), .004), R(inset(a, .013), length * .9)], H, caps=False); inn.N = -inn.N; hand(DARK, turn(inn), lid(R(inset(a, .013), length * .9), -Y_)); hand(FAN, [sweep(np.array([o + vec(-w * .40, d, v), o + vec(w * .40, d, v)]), -Y_, UP, [(0, -.0015), (.030, -.0015), (.030, .0015), (0, .0015)]) for d, v in ((length * .55, h * .14), (length * .55, -h * .14))]); hand(glow, lid(R(roundrect(w * .46, h * .20, h * .09), length * .85) - vec(0, slant_ * .5, 0), -Y_)) if glow is not None else hand(FAN, gauze(inset(a, .014), o + vec(0, length * .62, 0), X_, Z_, .013, .0022))
def diffuser(car, outline, fins=(.12, .30, .50), deep=.34, floor_mat=PAINT2, drop=.075, fin_mat=DARK, narrow=.66):
    """the lower back: a wide opening, a ramp that climbs to it from under the car, upright fins that stick out below. narrow: half its width between the rear tyres. outline: (x, z) from the middle, its bottom at the lower edge of the body"""
    intake(car, outline, deep=deep, blades=(), mesh=False, floor_mat=DARK, where='tail', lip=PAINTED); P = np.array(outline, float); zb, zt = P[:, 1].min(), P[:, 1].max(); xm = P[:, 0].max(); y = float(car.back(0., zb)[0][1]); f = car.B.L[car.B.c('floor')][1]; zf = min(float(f(y + .62)), zb - .02); m_ = zb + (zf - zb) * .36; prof = [(y - .015, zb + .012), (y + .30, m_), (y + .62, zf + .006)]; q = np.array([[(x, a, b) for x in (0, w_ * .5, w_)] for (a, b), w_ in zip(prof, (xm - .02, min(xm - .02, narrow + .04), min(xm - .02, narrow)))]); add(floor_mat, grid(q, side=-UP), grid(q + UP * .008, side=UP)); add(METAL, sweep(np.array([(0, prof[0][0], prof[0][1]), (xm - .02, prof[0][0], prof[0][1])]), -Y_, UP, [(-.004, 0), (.0015, 0), (.0015, .008), (-.004, .008)]))
    for x in fins: (add if x else solo)(fin_mat, plate([(y - .055, zb + .050), (y - .050, zb - drop + .030), (y - .010, zb - drop), (y + .52, zf - .012), (y + .52, zf + .020), (y + .30, m_), (y - .015, zb + .012)], (x, 0, 0), AHEAD, UP, .009, .002))
def tail_fins(car, xs, z0, low, length=.55):
    """upright fins under the tail that follow the climbing floor. z0: where they hang, low: how deep they reach at their front end"""
    y = float(car.back(0., z0)[0][1])
    for x in xs: q = plate([(y + .010, z0 + .004), (y + .016, z0 - .040), (y + .040, z0 - .052), (y + length, low), (y + length + .06, low + .010), (y + length + .06, low + .060), (y + .20, z0 + .004)], (x, 0, 0), AHEAD, UP, .008, .002); (add if x else solo)(DARK, q)
def tail_insert(x, z0, z1, y, mat=PAINT2, light=TAIL):
    """a coloured block in the middle of the diffuser, with mesh and a rain light. x: half its width, y: its face"""
    P = [(0, z0), (x, z0), (x * .86, z1), (0, z1)]; add(mat, [sweep(np.array([(a, y, b), (c, y, d)]), -Y_, unit(vec(-(d - b), 0, c - a)), [(-.10, -.012), (.004, -.012), (.008, -.008), (.008, .002), (-.10, .002)]) for (a, b), (c, d) in ((P[0], P[1]), (P[1], P[2]), (P[2], P[3]))]); add(DARK, lid(np.array([(a, y + .05, b) for a, b in P]), -Y_)); add(FAN, gauze(P, (0, y + .035, 0), X_, Z_, .018, .003)); w = min(.05, x * .4); solo(DARK, box((0, y + .012, (z0 + z1) / 2), (w * 2.3, .030, .042), .003)); solo(light, box((0, y - .004, (z0 + z1) / 2), (w * 2, .004, .009), .001), box((0, y - .004, (z0 + z1) / 2 + .013), (w * 2, .004, .004), .001), box((0, y - .004, (z0 + z1) / 2 - .013), (w * 2, .004, .004), .001))
def engine_deck(car, y0, y1, side=.060, deep=.13, blades=7, rail='rail', spine=.05, window=.26, glow=NEON, engine=True):
    """behind the roof: a sunk rear window, then a cassette of blades with the engine glowing under it. y0: at the roof, y1: at the tail. side: paint left beside it"""
    B = car.B; sy = lambda y, x=.3: B.s_of(y, x, B.z('middle', y)); s0, s1 = sy(y0), sy(y1); fs = [lambda V, A: A[:, 0] - s0, lambda V, A: s1 - A[:, 0], car.above(rail, side)]; core = car.cutout('skin', fs, car.zone(0, rail, y1 - .1, y0 + .1), deep=deep, along=-UP, b=.010, lip=PAINT2); add(DARK, M(core.V - UP * deep, core.N, core.F, core.A))
    a, b = B.L[B.c(rail)]; edge = lambda y: float(a(B.s_of(y, .5, .9))) - side - .014; yw = y0 - window; pt = lambda x, y, d: (lambda q: q[0] + UP * d)(car.top(x, y)); n = 7
    X = lambda y: np.linspace(0, edge(y), n); g = np.array([pt(X(y), 0 * X(y) + y, d) for y, d in ((y0 - .012, -.030), (yw, -deep * .72))]); add(GLASS, grid(g, side=UP)); add(DARK, sweep(g[1] + UP * .004, UP, AHEAD, [(-.05, -.010), (.004, -.010), (.004, .010), (-.05, .010)]))
    ys = np.linspace(yw - .045, y1 + .050, blades)
    for y in ys: x = np.linspace(spine + .008 if spine else 0, edge(y), n); P = pt(x, 0 * x + y, 0); add(DARK, sweep(P, UP, AHEAD, [(-.062, .036), (-.004, -.040), (.002, -.042), (-.056, .038)])); add(FAN, sweep(P, UP, AHEAD, [(-.006, -.0415), (.0035, -.0415), (.0035, -.0465), (-.006, -.0465)]))
    if spine: y = np.linspace(yw - .012, y1 + .012, 8); P = pt(0 * y, y, 0); solo(PAINT2, sweep(P, UP, X_, [(-.07, -spine), (-.004, -spine), (.004, -spine + .010), (.004, spine - .010), (-.004, spine), (-.07, spine)])); add(METAL, [bolt(p + UP * .004 + X_ * (spine - .018), UP, .0045) for p in P[1:-1:2]])
    if engine:
        for x in (.17, .34): y = np.linspace(yw - .02, y1 + .03, 6); P = pt(0 * y + x, y, -deep * .70); add(glow, tube(P, .009, 8)); add(METAL, [turned(P[k] - Y_ * .010, Y_, [(.017, 0), (.017, .020), (0, .020)], 12) for k in (1, 4)])
        for y in np.linspace(yw - .07, y1 + .08, 4): P = pt(np.array([.09]), np.array([y]), -deep * .80)[0]; add(METAL, pipe_run([P, P + vec(.06, 0, .035), P + vec(.14, 0, .030), P + vec(.20, 0, -.02)], .018))
def pipe_run(pts, r, n=12): return tube(wire(pts, n), r, 10)
@extra
def fin(car, base, top, x, lean=.04, th=.030, mat=PAINT2, tip_mat=None, below=.05):
    """an upright blade on the rear shoulder. base: (y front, y rear) where it stands, top: (y front, y rear, z) its upper edge, x: at its foot, lean: how far the top lies further out. gives a function (part of the height, y part) -> point, to hang a wing on"""
    zb = [float(car.top([x], [y])[0][0, 2]) for y in base]; zb = [z if z == z else car.B.z('shoulder', y) for z, y in zip(zb, base)]; rows = []
    P = lambda h, f: vec(x + lean * h, (base[0] + (base[1] - base[0]) * f) * (1 - h) + (top[0] + (top[1] - top[0]) * f) * h, (zb[0] + (zb[1] - zb[0]) * f - below * (1 - h) ** 6) * (1 - h) + top[2] * h)
    for h in (0, .15, .35, .6, .85, .97, 1.): t = th * (1 - .62 * h) * (1 if h < 1 else .55); rows.append([P(h, f) + X_ * d * t for f, d in ((0, 0), (.10, .42), (.35, .55), (.75, .40), (1, .12), (1, -.12), (.75, -.34), (.35, -.40), (.10, -.30))])
    m = loftm(rows, (0, 4, 5)); add(mat, m); return P
@extra
def wing(car, y, z, half, chord=.30, th=.030, sag=.0, angle=6, mat=DARK, edge=None, supports=(.30,), foot=None, gurney=.018):
    """a blade across the car. y: its front edge, half: half its width, sag: how much lower the middle lies, angle: degrees, supports: x of the struts, foot: y where they stand"""
    f = np.array([0, .04, .14, .32, .60, .86, 1, 1, .86, .60, .32, .14, .04]); g = np.array([0, .30, .52, .62, .50, .24, .06, -.06, -.05, -.18, -.36, -.42, -.26]); a = math.radians(angle); rows = []
    for x in np.linspace(0, half, 9): c = chord * (1 - .10 * (x / half) ** 2); Y, Z = -f * c, g * th; rows.append(np.stack([0 * f + x, y - .03 * (x / half) ** 2 + Y * math.cos(a) + Z * math.sin(a), z - sag * (1 - (x / half) ** 2) - Y * math.sin(a) + Z * math.cos(a)], -1))
    m = loftm(rows, (0, 6, 7), caps=False); add(mat, m); R = np.array(rows)[:, 6]
    if gurney: add(edge if edge is not None else mat, sweep(R + UP * .001, -Y_, UP, [(-.004, 0), (.002, 0), (.002, gurney), (-.002, gurney)]))
    for x in supports:
        i = np.array(rows); k = x / half; zz = z - sag * (1 - k * k); fy = foot if foot is not None else max(y - chord * .3, car.B.REAR + .13); base = car.top([x], [fy])[0][0]; hz = base[2]; outl = [(fy + .075, hz - .03), (fy - .055, hz - .03), (y - chord * .55, zz + chord * .55 * math.sin(a) - th * .25), (y - chord * .18, zz + chord * .18 * math.sin(a) - th * .30)]; add(FAN, plate(outl, (x, 0, 0), AHEAD, UP, .010, .0025)); add(DARK, plate([(.09, -.022), (.10, .022), (-.08, .022), (-.07, -.022)], (x, fy, hz + .002), AHEAD, X_, .008, .002)); add(METAL, [bolt((x + s * .014, fy + d, hz + .006), UP, .0042) for s in (1, -1) for d in (-.05, .06)])
    return rows

@extra
def roof_spoiler(car, y0, y1, half, up=.012, drop=.17, mat=PAINT2):
    """a short blade that carries the roof on over the rear window, with ends that come down beside the glass"""
    x = np.linspace(0, half, 10); T = car.top(x, 0 * x + y0)[0]; rows = []
    for p in T: z = p[2]; rows.append(np.array([(p[0], y0 + .02, z - .020), (p[0], y0 + .02, z + .003), (p[0], (y0 + y1) / 2, z + .004 + up * .35), (p[0], y1 + .012, z + up), (p[0], y1, z + up - .004), (p[0], y1 + .004, z + up - .016), (p[0], (y0 + y1) / 2, z - .026)]))
    add(mat, loftm(rows, (0, 1, 3, 4, 5), caps=False)); e = rows[-1]; o = T[-1]
    add(mat, plate([(y0 + .02, o[2] - .02), (y0 + .02, o[2] + .003), ((y0 + y1) / 2, o[2] + .004 + up * .35), (y1 + .012, o[2] + up), (y1, o[2] + up - .006), (y1 - .012, o[2] - drop * .55), (y1 + .010, o[2] - drop)], (half + .004, 0, 0), AHEAD, UP, .016, .003))
    r = np.array(rows)[:, 4]; q = r[r[:, 0] < half * .62] - UP * .006 + Y_ * .001; add(DARK, sweep(q, -Y_, UP, [(-.004, -.0075), (.002, -.0075), (.002, .0075), (-.004, .0075)])); q = r[r[:, 0] < half * .52] - UP * .006; add(TAIL, sweep(q, -Y_, UP, [(-.004, -.0035), (.003, -.0035), (.003, .0035), (-.004, .0035)]))
    for a in (half * .34, half * .72): z = float(car.top([a], [y0])[0][0, 2]); g = lambda y: float(car.top([a], [y])[0][0, 2]); add(DARK, plate([(y0 - .045, z - .008), (y1 + .050, z + up - .012), (y1 + .062, g(y1 + .062) - .01), (y0 - .055, g(y0 - .055) - .01)], (a, 0, 0), AHEAD, UP, .008, .002))
def ribs(car, xs, y0, y1, w=.011, h=.0045, mat=PAINT2):
    """pressed ribs along the roof, running out at both ends"""
    for x in xs: y = np.linspace(y0, y1, 14); S, N = car.top(0 * y + x, y); k = np.minimum(1, np.minimum(np.arange(14), 13 - np.arange(14)) / 1.5)[:, None]; add(mat, draw(S, N * (.02 + .98 * k), X_, [(-.002, -w), (h, -w * .55), (h, w * .55), (-.002, w)], .003))

# ================================================================== small things
@extra
def aerial(x, y, z, h=.11, lean=.5, solo_=False):
    """a thin rod on a small foot, leaning back"""
    o = vec(x, y, z); (solo if solo_ else add)(DARK, turned(o - UP * .003, UP, [(.010, 0), (.010, .006), (.006, .010), (0, .010)], 12)); (solo if solo_ else add)(DARK, tube(np.array([o, o + vec(0, -h * lean * .5, h * .5), o + vec(0, -h * lean, h)]), np.array([.0034, .0026, .0018]), 7))
@extra
def tow_hook(o, d=(0, 1, 0), r=.024, mat=ACCENT, both=False):
    """a towing ring on a short bar; one, on the side where x lies, or both"""
    o, d = vec(*o), unit(vec(*d)); hand = add if both else solo; hand(METAL, tube(np.stack([o - d * .05, o + d * .012]), .0065, 10)); hand(mat, torus(o + d * (.012 + r), UP if abs(d[2]) < .5 else X_, r, .0055, 24, 8))
def nose_tray(car, y0, y1, half=.46):
    """a bolted tray under the nose with three shallow strakes, the counterpart of the battery plates behind it"""
    f = car.B.L[car.B.c('floor')][1]; z = lambda y: float(f(y)) - .004
    for x0, x1, c in ((.005, half * .5 - .005, 0), (half * .5 + .005, half, .07)): m = (y0 + y1) / 2; add(FAN, plate([(x0, y0), (x1, y0), (x1, y1 - c), (x0, y1)], (0, 0, z(m)), X_, Y_, .005, .0015)); add(METAL, [bolt((x, y, z(m) - .0028), -Z_, .0050) for x in (x0 + .025, x1 - .025) for y in (y0 + .04, y1 - c - .04)])
    for x in (half * .25, half * .5, half * .77): add(DARK, plate([(y0 + .05, .010), (y0 + .09, -.016), (y1 - .22, -.012), (y1 - .16, .010)], (x, 0, z(y0)), AHEAD, UP, .007, .002))
def underbody(car, front=1.36, rear=-1.36, R=.35, half=.60, plate_mat=FAN):
    """a finished underside between the wheels: bolted plates with gaps, long strakes, two air ducts, jacking points, a drive unit at the back with its half shafts. half: half its width"""
    B = car.B; z = lambda y: float(B.L[B.c('floor')][1](y)) - .004; ys = np.linspace(front - R - .10, rear + R + .16, 4)
    for a, b in zip(ys, ys[1:]):
        for x0, x1 in ((.010, half * .46), (half * .46 + .010, half)): c, d = a - .006, b + .006; zz = z((c + d) / 2); add(plate_mat, plate([(x0, d), (x1, d + (.05 if x1 == half else 0)), (x1, c - (.05 if x1 == half else 0)), (x0, c)], (0, 0, zz), X_, Y_, .005, .0015)); add(METAL, [bolt((x, y, zz - .0028), -Z_, .0050) for x in (x0 + .022, x1 - .022) for y in (d + .075, c - .075)])
    y0, y1 = ys[0] - .03, ys[-1] + .03
    for x in (half * .23, half * .46 + .005, half * .75): add(DARK, plate([(y0, .012), (y0 - .10, -.020), (y1 + .06, -.026), (y1, .012)], (x, 0, z((y0 + y1) / 2)), AHEAD, UP, .007, .002))
    for y in (ys[1] - .16,): o = vec(half * .60, y, z(y) - .003); add(DARK, plate([(-.012, .13), (-.055, -.06), (.055, -.06), (.012, .13)], o, X_, Y_, .004, .0015)); add(METAL, sweep(o + np.array([(-.012, .13, -.002), (-.055, -.06, -.002), (.055, -.06, -.002), (.012, .13, -.002)]), -UP, unit(np.array([(-1, .2, 0), (-1, -.2, 0), (1, -.2, 0), (1, .2, 0)])), [(0, -.002), (.004, -.002), (.004, .002), (0, .002)]))
    for y in (ys[0] - .16, ys[-1] + .16): add(ACCENT, turned((half + .12, y, z(y) + .012), -Z_, [(.030, 0), (.030, .012), (.022, .016), (.022, .010), (0, .010)], 20))
    zz = z(rear) + .030; sl = unit(vec(0, .4, z(rear + .22) - z(rear - .18))); ax = (X_, sl); nn = np.cross(X_, sl); o = vec(0, rear + .02, (z(rear + .22) + z(rear - .18)) / 2 + .030); solo(METAL, box(o, (.34, .40, .070), .012, ax)); solo(FAN, [box(o + sl * d - nn * .037, (.28, .010, .012), .002, ax) for d in np.linspace(-.15, .15, 9)]); add(METAL, tube(np.array([(.17, rear, zz + .03), (.60, rear, R * .92)]), .020, 12), [turned((x, rear, zz + .03 + (x - .17) * (R * .92 - zz - .03) / .43), X_, [(.020, 0), (.040, .010), (.034, .022), (.042, .034), (.036, .046), (.044, .058), (.020, .070)], 18) for x in (.18, .48)])
    for y, s in ((front, 1), (rear, 1)): add(DARK, tube(np.array([(.30, y + .16, z(y) + .035), (.64, y + .02, R * .62)]), .013, 8), tube(np.array([(.30, y - .16, z(y) + .035), (.64, y - .02, R * .62)]), .013, 8))
