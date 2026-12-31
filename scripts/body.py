"""The body of a car from one table of lines, nose and tail included.

    from parts import *          (brings kit.py and this file along)

A car is described by about eight lines that run from the nose to the tail: the middle, the roof edge, the foot of the side window, the shoulder, the crease of the
flank, the sill, the lower edge, the floor. Each line is a few points (y, x, z) in real metres, right side only. Between two lines the skin is a gently swollen panel, along
every line it has a rounded edge. Nose and tail are faces with their own shape from above (plan) and from the side (lean).

    B = Body(stations={'nose': 2.30, 'cowl': 1.02, 'header': .22, 'tail': -2.28},
             lines=[line('middle', [('nose', 0, .45), (1.4, 0, .70), ('cowl!', 0, .78), ('header!', 0, 1.07), (-.6, 0, 1.06), ('tail', 0, .86)], crown=0), ...],
             nose=dict(plan=[(0, 0), (.6, -.04, .02), (.95, -.30)], lean=[(.45, 0), (.36, .02, .01), (.12, -.10)], until=1.4), tail=dict(...))

A station is a cross-section with a name. 'cowl!' (with an exclamation mark) puts a real edge across the line there. A point with a plain number stands at that y.
Every sheet carries A = (s, c): s runs along the car (it is y before plan and lean are laid over it), c counts the lines: 2.5 is halfway between line 2 and line 3."""
from kit import *

def batten(*pts):
    """a smooth curve through (s, value) points; a third number r makes a real edge at that point, rounded over 2 r"""
    pts = sorted(pts, key=lambda p: p[0]); runs, ks = [[pts[0]]], []
    for p in pts[1:]:
        runs[-1].append(p)
        if len(p) > 2 and p is not pts[-1]: runs.append([p]); ks.append(p)
    runs = [r for r in runs if len(r) > 1]; fs = [(r[-1][0], cs([p[0] for p in r], [p[1] for p in r])) for r in runs]
    ks = [(p[0], p[2], (b[1](p[0] + 1e-4) - b[1](p[0])) / 1e-4 - (a[1](p[0]) - a[1](p[0] - 1e-4)) / 1e-4) for p, a, b in zip(ks, fs, fs[1:])]
    def g(t):
        t = np.asarray(t, float); v = fs[-1][1](t)
        for e, f in fs[-2::-1]: v = np.where(t <= e, f(t), v)
        for k, r, d in ks: u = t - k; v = v + np.where(np.abs(u) < r, d * ((u + r) ** 2 / (4 * r) - np.maximum(0, u)), 0)
        return v
    g.kinks = [(k, r) for k, r, _ in ks]; return g

def line(name, points, r=.010, crown=.005, cells=None):
    """one line of the body. points: (y or name of a station, x, z). r: radius of the edge along it (number, or [(y, r), ...]), big = soft. crown: how far the panel from here to the next line swells (minus: hollow), number or [(y, crown), ...]. cells: how many cells wide that panel is"""
    return dict(name=name, points=points, r=r, crown=crown, cells=cells)

class Body:
    EDGE = .014 # half length of a hard edge across the car
    def __init__(s, stations, lines, nose, tail):
        """stations: {name: y}. lines: from the middle of the top to the middle of the floor. nose, tail: dict(plan=[(x, dy), ...] seen from above, lean=[(z, dy), ...] seen from the side, until=y where both have faded out). A third number in plan or lean is the radius of a real edge there"""
        s.st, s.lines, s.names = stations, lines, [l['name'] for l in lines]; ys = sorted(stations.values()); s.REAR, s.NOSE = ys[0], ys[-1]; s.ends = {}
        for k, e in ((1, nose), (-1, tail)): s.ends[k] = dict(plan=batten(*e['plan']), lean=batten(*e['lean']), until=e['until'], soon=(lambda end, r: max(e['until'], end - r) if k > 0 else min(e['until'], end + r))(ys[-1] if k > 0 else ys[0], max(.42, 4.5 * np.ptp([p[1] for p in e['lean']])))) # the lean fades out sooner than the plan, or a groove in the nose runs on into the flank
        s.L = []
        for l in lines:
            X, Z = [], []
            for p in l['points']:
                key, x, z = p[:3]; hard = isinstance(key, str) and key.endswith('!'); q = stations[key.rstrip('!')] if isinstance(key, str) else s.s_of(key, x, z); e = (p[3] if len(p) > 3 else s.EDGE,) if hard else (); X.append((q, x, *e)); Z.append((q, z, *e))
            q = sorted(zip([v[0] for v in X], [str(v[0]) for v in l['points']])); near = [(a, b) for a, b in zip(q, q[1:]) if b[0] - a[0] < .07]
            if near: raise SystemExit(f"Error: line '{l['name']}': its points {near[0][0][1]} and {near[0][1][1]} fall on the same place, because plan and lean push nose and tail back there. A curve through both would shoot up. Move the plain y further from the end, or use a named station that all lines share, e.g. 'wing': 1.86")
            s.L.append((batten(*X), batten(*Z)))
        s.fr = [s._num(l['r']) for l in lines]; s.fk = [s._num(l['crown']) for l in lines[:-1]]; s.n = len(lines)
        ks = {round(k + r * d, 4) for a, b in s.L for f in (a, b) for k, r in f.kinks for d in (-1, -.4, 0, .4, 1)}; s.kinks = sorted(ks)
    @staticmethod
    def _num(v):
        if isinstance(v, (list, tuple)): p = sorted(v); return lambda t: np.interp(t, [a for a, _ in p], [b for _, b in p])
        return v if callable(v) else (lambda t: v + 0 * np.asarray(t, float))
    # ---- where things are
    def shift(s, q, x, z):
        """how far plan and lean move a point of station q along the car"""
        d = 0
        for k, e in s.ends.items(): end = s.NOSE if k > 0 else s.REAR; d = d + smooth(k * q, k * e['until'], k * end) ** 1.5 * e['plan'](np.abs(x)) + smooth(k * q, k * e['soon'], k * end) ** 1.5 * e['lean'](z)
        return d
    def s_of(s, y, x, z):
        """the station a real point (x, y, z) belongs to"""
        lo, hi = s.REAR, s.NOSE
        for _ in range(40): m = (lo + hi) / 2; lo, hi = (m, hi) if m + float(s.shift(m, x, z)) < y else (lo, m)
        return (lo + hi) / 2
    def c(s, name, d=0):
        """number of a line, by its name"""
        return s.names.index(name) + d
    def corners(s, q): return np.stack([np.stack([a(q), b(q)], -1) for a, b in s.L], -2)
    def section(s, q, c):
        """points (x, z) of the skin at station q. The last tenth before and after a whole number c is the rounding of that line"""
        q, c = [np.ravel(a) for a in np.broadcast_arrays(np.asarray(q, float), np.asarray(c, float))]; P, N = s.corners(q), s.n; n = np.arange(len(q)); L = np.maximum(np.linalg.norm(np.diff(P, axis=1), axis=2), 1e-6); K = np.stack([f(q) for f in s.fk], -1) * smooth(np.minimum(s.NOSE - q, q - s.REAR), 0, .22)[:, None]; RD = np.stack([f(q) for f in s.fr], -1)
        tb, te = np.minimum(.42, RD[:, :-1] / L), 1 - np.minimum(.42, RD[:, 1:] / L); tb[:, 0] = 0; te[:, -1] = 1
        def on(i, t):
            a, b = P[n, i], P[n, i + 1]; d = b - a; m = np.stack([-d[:, 1], d[:, 0]], -1) / np.linalg.norm(d, axis=1, keepdims=True).clip(1e-6); u = t[:, None]; k = 4 * K[n, i][:, None]; z = (i == 0)[:, None]
            return np.where(z, np.stack([b[:, 0] * t, a[:, 1] - (a[:, 1] - b[:, 1]) * t * t], -1), a + d * u + m * k * u * (1 - u)), np.where(z, np.stack([b[:, 0], -2 * t * (a[:, 1] - b[:, 1])], -1), d + m * k * (1 - 2 * u))
        j = np.round(c).astype(int); r = c - j; cor = (np.abs(r) < .1) & (j >= 1) & (j <= N - 2); i = np.clip(np.floor(c).astype(int), 0, N - 2); lo, hi = np.where(i == 0, 0, .1), np.where(i == N - 2, 1, .9); f = (c - i - lo) / (hi - lo); out = on(i, tb[n, i] + (te[n, i] - tb[n, i]) * f)[0]
        j = np.clip(j, 1, N - 2); A, U = on(j - 1, te[n, j - 1]); C, W = on(j, tb[n, j]); U, W = unit(U), unit(W); x = lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]; w = x(U, W); al = x(C - A, W) / np.where(np.abs(w) < .02, 1, w); g = np.linalg.norm(C - A, axis=1); mid = np.where(((np.abs(w) >= .02) & (al > 0) & (al < g))[:, None], A + U * al[:, None], (A + C) / 2)
        u = ((r + .1) / .2)[:, None]; return np.where(cor[:, None], A * (1 - u) ** 2 + 2 * u * (1 - u) * mid + C * u * u, out)
    def skin(s, q, c, d=0):
        """points and exact normals of the skin at station q and line number c, d above it"""
        q, c = np.broadcast_arrays(np.asarray(q, float), np.asarray(c, float)); shape = (*q.shape, 3); top = s.n - 1
        def p(q, c): v = s.section(q, c); return np.stack([v[:, 0], np.ravel(q) + s.shift(np.ravel(q), v[:, 0], v[:, 1]), v[:, 1]], -1)
        e, h = 1.5e-3, 1e-3; P = p(q, c); N = unit(np.cross(p(q, np.minimum(c + h, top)) - p(q, np.maximum(c - h, 0)), p(q + e, c) - p(q - e, c))); N[P[:, 0] < 1e-6, 0] = 0; N = unit(N); return (P + N * d).reshape(shape), N.reshape(shape)
    def at(s, name, y):
        """the real point of a line at the height y along the car, e.g. B.at('crease', 0)"""
        a, b = s.L[s.names.index(name)]; lo, hi = s.REAR, s.NOSE
        for _ in range(40):
            m = (lo + hi) / 2; lo, hi = (m, hi) if m + float(s.shift(m, a(m), b(m))) < y else (lo, m)
        return vec(a(lo), y, b(lo))
    def x(s, name, y): return float(s.at(name, y)[0])
    def z(s, name, y): return float(s.at(name, y)[2])
    # ---- the sheets
    def stations(s, step=.052):
        n = int((s.NOSE - s.REAR) / step); k = s.kinks + [s.REAR, s.NOSE]; q = [v for v in np.linspace(s.REAR, s.NOSE, n) if min(abs(v - a) for a in k) > step * .3]; return np.array(sorted(k + q))
    def columns(s, a=0, b=None):
        P = s.corners(np.linspace(s.REAR, s.NOSE, 40)); w = np.linalg.norm(np.diff(P, axis=1), axis=2).max(0); N = s.n; b = N - 1 if b is None else b; c = [np.array([0.])]
        for i in range(N - 1): n = s.lines[i]['cells'] or max(1, int(math.ceil(w[i] / .055))); c += [np.linspace(i + (.1 if i else 0), i + (.9 if i < N - 2 else 1), n + 1)] + ([i + np.array([.9 + .2 / 3, 1.1 - .2 / 3])] if i < N - 2 else [])
        c = np.unique(np.concatenate(c).round(6)); return c[(c >= a - 1e-6) & (c <= b + 1e-6)]
    def snapped(s, C, end):
        """the columns C, the nearest ones moved onto the kinks of the nose or tail outline: skin, edge and face then share every point and no slit can open"""
        q = s.NOSE if end > 0 else s.REAR; cc = np.linspace(0, s.n - 1, 4000); v = s.section(q, cc); e = s.ends[end]; K = []
        for w, kinks in ((v[:, 0], e['plan'].kinks), (v[:, 1], e['lean'].kinks)):
            for k in [a + b * d for a, b in kinks for d in (-1, 0, 1)]: i = np.nonzero((w[:-1] - k) * (w[1:] - k) < 0)[0]; K += [cc[j] + (cc[j + 1] - cc[j]) * (k - w[j]) / (w[j + 1] - w[j]) for j in i]
        C = C.copy(); free = np.ones(len(C), bool); free[[0, -1]] = False
        for k in sorted(K):
            j = np.where(free, np.abs(C - k), 9).argmin()
            if abs(C[j] - k) < .6: C[j] = k; free[j] = False
        return np.sort(C)
    def sheet(s, a=0, b=None, step=.052):
        """the skin between the lines a and b (numbers or names)"""
        a, b = [s.c(v) if isinstance(v, str) else v for v in (a, b)]; C = s.columns(); q = s.stations(step); w = [smooth(k * q, k * end - .45, k * end - .02)[:, None] for k, end in ((1, s.NOSE), (-1, s.REAR))]; c = C[None] + w[0] * (s.snapped(C, 1) - C)[None] + w[1] * (s.snapped(C, -1) - C)[None]; k = (C >= a - 1e-6) & (C <= (s.n - 1 if b is None else b) + 1e-6); c = c[:, k]; q = np.repeat(q[:, None], c.shape[1], 1); P, N = s.skin(q, c); return grid(P, N, np.stack([q, c], -1))
    def finder(s):
        """for laying things on the skin: B.finder().hit(0, [(y, z), ...]) from the side, hit(2, [(x, y), ...]) from above"""
        q, c = np.meshgrid(s.stations(.04), s.columns(0, s.n - 2), indexing='ij'); return Finder(*s.skin(q, c))
    def face_y(s, end, x, z, r=.008):
        """y of the nose (end = 1) or tail (-1) face at (x, z)"""
        q = s.NOSE if end > 0 else s.REAR; return q + s.shift(q, x, z) + end * r
    def face_n(s, end, x, z):
        h = 1e-3; f = lambda x, z: s.face_y(end, x, z); return unit(np.stack([-(f(x + h, z) - f(np.abs(x - h), z)) / (2 * h), 1 + 0 * x, -(f(x, z + h) - f(x, z - h)) / (2 * h)], -1)) * end
    def face(s, end, r=.008, rows=.035, cols=.045):
        """nose (end = 1) or tail (-1): the rounded edge that closes the skin, and the face inside it. A of the face = (x, z)"""
        q = s.NOSE if end > 0 else s.REAR; C = s.snapped(s.columns(), end); e = s.ends[end]; Q, N = s.skin(q, C); fn = lambda x, z: s.face_n(end, x, z); E = fn(Q[:, 0], Q[:, 2]); I = unit(-N + (N * E).sum(-1, keepdims=True) * E); K = Q + E * r; R = K + I * r; R[:, 1] = s.face_y(end, R[:, 0], R[:, 2], r); u = np.linspace(0, 1, 4)[None, :, None]; R[C == 0, 0] = 0; R[C == C[-1], 0] = 0
        edge = grid(Q[:, None] * (1 - u) ** 2 + 2 * u * (1 - u) * K[:, None] + u * u * R[:, None], unit(N[:, None] * (1 - u) + E[:, None] * u), np.stack([np.full((len(C), 4), q), np.repeat(C[:, None], 4, 1)], -1))
        w = int(R[:, 0].argmax()); up, dn = R[:w + 1], R[w:][::-1]; x = np.unique(np.r_[up[:, 0], dn[:, 0]]); x = x[np.r_[True, np.diff(x) > 1e-5]]
        top, bot = np.interp(x, np.maximum.accumulate(up[:, 0]) + 1e-9 * np.arange(len(up)), up[:, 2]), np.interp(x, np.maximum.accumulate(dn[:, 0]) + 1e-9 * np.arange(len(dn)), dn[:, 2]); hz = [a + b * d for a, b in e['lean'].kinks for d in (-1, 0, 1)]; lo, hi = float(bot.min()), float(top.max())
        # rows: evenly between top and bottom, bent so that they pass through every hard edge of the lean
        zs = sorted({round(v, 5) for v in np.linspace(lo, hi, max(3, int((hi - lo) / rows))) if not hz or min(abs(v - h) for h in hz) > rows * .3} | {round(h, 5) for h in hz if lo < h < hi} | {lo, hi}); X = np.repeat(x[:, None], len(zs), 1); Z = np.clip(np.array(zs)[None], bot[:, None], top[:, None])
        return edge, grid(np.stack([X, s.face_y(end, X, Z, r), Z], -1), fn(X, Z), np.stack([X, Z], -1))
    def size(s):
        """length, half width and height of the skin"""
        P = s.sheet().V; return dict(front=P[:, 1].max(), rear=P[:, 1].min(), half=P[:, 0].max(), top=P[:, 2].max(), low=P[:, 2].min())
