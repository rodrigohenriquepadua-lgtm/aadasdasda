"""A kit for modelling cars by script in Blender. It holds no car shape: numpy does the geometry, Blender only receives it.

In your car.py:   from kit import *        (the studio puts this folder on the path)
Bodies: body.py. Finished parts: parts.py. A whole car: starters/wedge/car.py. How and why: CRAFT.md

Axes: x right, y forward, z up, metres. Only the right half (x >= 0) is built; flush() adds the mirror image.
A sheet (class M) carries points, exact normals, two numbers per point (where on the surface) and polygons. Cutting a sheet keeps the normals of the
smooth surface it came from, so reflections stay calm however small the pieces get. Every opening is: take a piece out, give the edge a rounded rim and a wall, put something inside.
Functions that say where to cut have the form f(V, A): V the points (n, 3), A the two numbers (n, 2); negative = inside / the first piece returned."""
import bpy, math, sys
import numpy as np

PAINTED, GLASS, DARK, METAL, TAIL, HEAD, NEON, JET, AMBER, ACCENT, FAN, RING, BLUED, INK = range(14) # ob['mat'], listed in brief.md
X_, Y_, Z_ = np.eye(3)
YZ, XY, TZ, TW = (lambda V, A: (V[:, 1], V[:, 2])), (lambda V, A: (V[:, 0], V[:, 1])), (lambda V, A: (A[:, 0], V[:, 2])), (lambda V, A: (A[:, 0], A[:, 1])) # which two numbers an outline is drawn in: from the side, from above, round the corner (t, height), on the surface

# ================================================================== output
BAG, SOLO, FIT, ASIDE = {}, [], [], [0]
NAMES = 'paint glass dark metal tail_light headlight neon exhaust_glow amber accent gunmetal wheel_light blued_steel ink paint_two'.split() # names of the materials, in the order of their numbers
OUTERMOST = {} # which part reaches furthest on every side, filled by flush(size=...)
def maker():
    """name of the part that is just handing something in"""
    f = sys._getframe(2)
    while f and f.f_code.co_name in ('add', 'solo', 'sound', '<listcomp>', '<lambda>', '<genexpr>', 'bar', 'pipe', 'seam', 'opening', 'cutout'): f = f.f_back
    return f.f_code.co_name if f else '?'
def sound(m):
    """stops with the name of the part when it made points that are no numbers"""
    if not (np.isfinite(m.V).all() and np.isfinite(m.N).all()): raise SystemExit(f'Error: the part {maker()}() made broken points. Usually one of its measures lies outside the car or two of its points are the same')
HUB = [0]
class at_hub:
    """with at_hub(): add(...)   parts that belong to a wheel but do not turn: brakes. They stay at the height of the hub when the body is brought to size"""
    def __enter__(s): HUB[0] += 1
    def __exit__(s, *a): HUB[0] -= 1
class aside:
    """with aside(): add(...)   parts that do not count for length, width and height: mirrors, wing, aerials, hooks"""
    def __enter__(s): ASIDE[0] += 1
    def __exit__(s, *a): ASIDE[0] -= 1
def add(mat, *ms):
    """hands in finished sheets (or lists of them) of the right half, by material"""
    for m in ms:
        if isinstance(m, (list, tuple)): add(mat, *m)
        else: sound(m); m.aside = ASIDE[0] > 0 or getattr(m, 'aside', False); m.hub = HUB[0] > 0 or getattr(m, 'hub', False); m.who = getattr(m, 'who', None) or maker(); BAG.setdefault(mat, []).append(m)
def solo(mat, *ms):
    """hands in parts on the middle line, which are not mirrored"""
    for m in ms:
        if isinstance(m, (list, tuple)): solo(mat, *m)
        else: sound(m); m.aside = ASIDE[0] > 0 or getattr(m, 'aside', False); m.hub = HUB[0] > 0 or getattr(m, 'hub', False); m.who = getattr(m, 'who', None) or maker(); SOLO.append((mat, m))
def begin():
    """empties the bag: first line of body() and wheel()"""
    BAG.clear(); SOLO.clear()
def flush(name='body', size=None, axles=None):
    """makes the Blender objects of all that was handed in, one per material, and forgets it. Call begin() first and flush() last in body() and wheel().
    size: dict(length, width, height, wheelbase, clearance) in metres, any of them: the car is brought to exactly these measures. axles: (y front, y rear) of the drawing. Mirrors, wing, aerials do not count"""
    if name[0] != 'w': FIT[:] = fitting(size or {}, axles, [m for ms in BAG.values() for m in ms] + [m for _, m in SOLO]) if size else []
    f = (lambda m: fitted(m)) if FIT and name[0] != 'w' else (lambda m: m)
    for mat, ms in BAG.items():
        for k in ('_', '_extra_', '_brake_'): q = [f(m) for m in ms if ('_brake_' if getattr(m, 'hub', False) else '_extra_' if getattr(m, 'aside', False) else '_') == k]; emit(name + k + NAMES[mat], mat, q) if q else None
    group = {}
    for mat, m in SOLO: group.setdefault((mat, getattr(m, 'aside', False)), []).append(f(m))
    for (mat, k), q in group.items(): emit(name + ('_extra_' if k else '_') + 'middle_' + NAMES[mat], mat, q, mirror=False)
    begin()

# ================================================================== exact size
class Stretch:
    """a map of one axis that adds a length inside zones [(from, to, how much), ...] and moves everything outside them unchanged: wheels, arches, lamps keep their shape, the doors grow"""
    def __init__(s, zones, shift=0):
        s.t = np.linspace(-6, 6, 24001); d = np.ones_like(s.t)
        for a, b, much in zones: e = (b - a) * .3; w = smooth(s.t, a, a + e) * (1 - smooth(s.t, b - e, b)); d += much * w / (w.sum() * (s.t[1] - s.t[0]))
        if d.min() < .35 or d.max() > 2.2: print(f'WARNING: a measure is far from the drawing (a zone is stretched to {d.max():.0%} or pressed to {d.min():.0%}). It will look odd: change the lines of the body as well')
        s.d = d; v = np.r_[0, np.cumsum((d[1:] + d[:-1]) / 2 * np.diff(s.t))]; s.v = v - np.interp(0, s.t, v) + shift
    def __call__(s, x): return np.interp(x, s.t, s.v)
    def slope(s, x): return np.interp(x, s.t, s.d)
def fitting(size, axles, ms):
    """the three maps (x, y, z) that bring the parts ms to the wanted size"""
    ms = [m for m in ms if not getattr(m, 'aside', False) and not getattr(m, 'hub', False) and len(m.V)]; V = np.concatenate([m.V for m in ms]); lo, hi = V.min(0), V.max(0); OUTERMOST.update({k: getattr(ms[int(np.argmax([(m.V[:, i] * sg).max() for m in ms]))], 'who', '?') for k, i, sg in (('front', 1, 1), ('rear', 1, -1), ('side', 0, 1), ('top', 2, 1), ('lowest', 2, -1))}); f, r = axles or (hi[1] * .6, lo[1] * .6); base = size.get('wheelbase', f - r); db = base - (f - r); over = (hi[1] - f, r - lo[1]); do = size.get('length', hi[1] - lo[1] + db) - base - sum(over); df, dr = [do * o / sum(over) for o in over]; k = .46 # nothing is stretched this close to a wheel
    if 'length' in size and size['length'] - base < 1.0: raise SystemExit('Error: length must be at least 1 m more than the wheelbase')
    mid = (f + r) / 2; half = (f - r) / 2; Y = Stretch([(mid - half + k, mid + half - k, db), (f + k * .8, hi[1] + .1, df), (lo[1] - .1, r - k * .8, dr)]); sh = -(float(Y(f)) + float(Y(r))) / 2
    for _ in range(6): # the last bit of the overhangs lies outside the car: bring the ends in exactly
        ef, er = float(Y(hi[1]) - Y(f)) - over[0] - do * over[0] / sum(over), float(Y(r) - Y(lo[1])) - over[1] - do * over[1] / sum(over); df -= ef; dr -= er; Y = Stretch([(mid - half + k, mid + half - k, db), (f + k * .8, hi[1] + .1, df), (lo[1] - .1, r - k * .8, dr)], 0); sh = -(float(Y(f)) + float(Y(r))) / 2
    Y.v = Y.v + sh; dw = size.get('width', 2 * hi[0]) / 2 - hi[0]; X = Stretch([(.12, .72 * hi[0], dw), (-.72 * hi[0], -.12, dw)]); dc = size.get('clearance', lo[2]) - lo[2]; dh = size.get('height', hi[2] + dc) - hi[2] - dc; Z = Stretch([(.70 * hi[2], .97 * hi[2], dh)], dc); return [X, Y, Z]
def fitted(m):
    """a sheet, brought to size. Its normals turn along"""
    level = getattr(m, 'hub', False); V = np.stack([f(m.V[:, i]) for i, f in enumerate(FIT)], -1); V[:, 2] = m.V[:, 2] if level else V[:, 2]; k = np.stack([f.slope(m.V[:, i]) for i, f in enumerate(FIT)], -1); k[:, 2] = 1 if level else k[:, 2]; o = M(V, unit(m.N / k), m.F, m.A); o.who = getattr(m, 'who', '?'); return o
def wheels_at(W):
    """where the wheels end up after flush(size=...): the hubs move with the body, but always stand on the ground"""
    return [(float(FIT[0](x)), float(FIT[1](y)), z, *w) if FIT else (x, y, z, *w) for x, y, z, *w in W]
def triangles(ms):
    """how many triangles a sheet or a list of them has"""
    return sum(len(f) - 2 for f in join(ms if isinstance(ms, (list, tuple)) else [ms]).F)
def budget():
    """prints how many triangles each material has so far (both halves). Call it before flush()"""
    for mat, ms in sorted(BAG.items()): print('! material', mat, 2 * triangles(ms), 'triangles')
def emit(name, mat, ms, mirror=True):
    """makes one Blender object with exact normals (ob['exact'] = 1), mirrored if wanted; flush() calls it"""
    m = join(ms if isinstance(ms, (list, tuple)) else [ms]); V, N, F = m.V, m.N, list(m.F); n = len(V)
    if mirror: k = np.array([-1, 1, 1]); V = np.concatenate([V, V * k]); N = np.concatenate([N, N * k]); F += [tuple(i + n for i in f[::-1]) for f in m.F]
    me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(unit(N).tolist()); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); o['mat'] = mat; o['exact'] = 1; return o

# ================================================================== curves and small sums
def cs(s, p, lo=None, hi=None):
    """smooth (C2) curve through p at s. lo, hi: slope at the ends, None = free. gives f(t)"""
    s, p = np.asarray(s, float), np.asarray(p, float); n = len(s); h = np.diff(s); d = np.diff(p) / h; A = np.zeros((n, n)); b = np.zeros(n)
    for i in range(1, n - 1): A[i, i - 1:i + 2] = 1 / h[i - 1], 2 / h[i - 1] + 2 / h[i], 1 / h[i]; b[i] = 3 * (d[i - 1] / h[i - 1] + d[i] / h[i])
    if lo is None: A[0, :2] = 2, 1; b[0] = 3 * d[0]
    else: A[0, 0] = 1; b[0] = lo
    if hi is None: A[-1, -2:] = 1, 2; b[-1] = 3 * d[-1]
    else: A[-1, -1] = 1; b[-1] = hi
    m = np.linalg.solve(A, b)
    def f(t):
        t = np.asarray(t, float); i = np.clip(np.searchsorted(s, t, 'right') - 1, 0, n - 2); H = h[i]; q = (t - s[i]) / H; tc = np.clip(q, 0, 1); q2, q3 = tc * tc, tc ** 3
        r = p[i] * (2 * q3 - 3 * q2 + 1) + m[i] * H * (q3 - 2 * q2 + tc) + p[i + 1] * (3 * q2 - 2 * q3) + m[i + 1] * H * (q3 - q2)
        return r + np.where(q > 1, (q - 1) * H * m[i + 1], 0) + np.where(q < 0, q * H * m[i], 0)
    return f
def through(*pts):
    """smooth curve through (y, value) pairs in any order: through((2.3, .5), (0, .8), (-2, .9))(y)"""
    pts = sorted(pts); return cs([p[0] for p in pts], [p[1] for p in pts])
def smooth(x, a, b):
    """0 below a, 1 above b, soft in between"""
    q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def unit(v):
    """vectors made 1 long"""
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def vec(*a):
    """three numbers as a vector"""
    return np.array(a, float)
def wire(pts, n):
    """n points on a smooth curve through pts: the middle line of a pipe"""
    p = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([cs(d, p[:, i])(t) for i in range(3)], -1)
def dots(P, h):
    """a line of straight pieces with a point at least every h"""
    P = np.array(P, float); return np.concatenate([P[:1]] + [a + (b - a) * np.linspace(0, 1, max(1, math.ceil(np.linalg.norm(b - a) / h)) + 1)[1:, None] for a, b in zip(P, P[1:])])
def thin(P, tol=.0008):
    """leaves out the points of a line that say nothing"""
    keep = [0, len(P) - 1]; todo = [(0, len(P) - 1)]
    if np.abs(P[0] - P[-1]).max() < 1e-6: h = len(P) // 2; keep.append(h); todo = [(0, h), (h, len(P) - 1)]
    while todo:
        i, j = todo.pop()
        if j - i < 2: continue
        e = unit(P[j] - P[i]); d = P[i + 1:j] - P[i]; d = np.linalg.norm(d - e * (d @ e)[:, None], axis=1); k = int(d.argmax())
        if d[k] > tol: keep.append(i + 1 + k); todo += [(i, i + 1 + k), (i + 1 + k, j)]
    return np.array(sorted(keep))
def along_line(P):
    """direction of a line at each of its points; closed if first = last"""
    T = np.gradient(P, axis=0)
    if np.abs(P[0] - P[-1]).max() < 1e-7 and len(P) > 3: T[0] = T[-1] = P[1] - P[-2]
    return unit(T)

# ================================================================== sheets
class M:
    """points V, normals N, two numbers per point A (where on the surface), polygons F"""
    def __init__(s, V, N, F, A=None): s.V, s.N, s.F = np.asarray(V, float).reshape(-1, 3), np.asarray(N, float).reshape(-1, 3), F; s.A = np.zeros((len(s.V), 2)) if A is None else np.asarray(A, float).reshape(-1, 2)
    def moved(s, d): return M(s.V + s.N * d, s.N, s.F, s.A)
def join(ms):
    """several sheets as one"""
    ms = [m for m in ms if m is not None and len(m.F)]; o, F = 0, []
    for m in ms: F += [tuple(i + o for i in f) for f in m.F]; o += len(m.V)
    return M(np.concatenate([m.V for m in ms]), np.concatenate([m.N for m in ms]), F, np.concatenate([m.A for m in ms]))
def grid(P, N=None, A=None, side=None):
    """a sheet from a net of points (m, n, 3). side: a direction the outside looks to, if N is not given"""
    m, n = P.shape[:2]
    if N is None:
        N = unit(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)))
        if side is not None and (N * np.asarray(side, float)).sum(-1).mean() < 0: N = -N
    F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + j + 1, i * n + j + 1) for i in range(m - 1) for j in range(n - 1)]; o = M(P, N, F, A); return turn(o)
def turn(o):
    """turns every polygon so that it looks the way its normals do"""
    out = []
    for f in o.F:
        f = [v for k, v in enumerate(f) if np.abs(o.V[v] - o.V[f[k - 1]]).max() > 1e-6]
        if len(f) < 3: continue
        q = o.V[f]; g = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1)); out.append(tuple(f) if g @ o.N[f].sum(0) >= 0 else tuple(f[::-1]))
    o.F = out; return o
def cut(m, f, tol=2e-5):
    """splits a sheet along f(V, A) = 0. A strip or island that lies between the points of the net is missed: use take(), or two cuts. gives (f < 0 part, f > 0 part, lines of the cut as (points, normals, A, direction to the f < 0 side))"""
    g = lambda V, A: np.asarray(f(V, A), float); d = g(m.V, m.A) * np.ones(len(m.V)); d[np.abs(d) < tol] = 0; V, N, A = list(m.V), list(m.N), list(m.A); cache, lo, hi, seg, W = {}, [], [], [], {}
    ed = {tuple(sorted((q[k - 1], q[k]))) for q in m.F for k in range(len(q)) if d[q[k - 1]] * d[q[k]] < 0}
    if ed:
        E = np.array(sorted(ed)); a, b = E[:, 0], E[:, 1]; t0, t1, d0, d1 = np.zeros(len(E)), np.ones(len(E)), d[a].copy(), d[b].copy()
        for _ in range(12):
            t = np.clip((t0 * d1 - t1 * d0) / (d1 - d0), t0 + .02 * (t1 - t0), t1 - .02 * (t1 - t0)); e = g(m.V[a] + (m.V[b] - m.V[a]) * t[:, None], m.A[a] + (m.A[b] - m.A[a]) * t[:, None]); s = e * d0 > 0
            t0, d0, t1, d1 = np.where(s, t, t0), np.where(s, e, d0), np.where(s, t1, t), np.where(s, d1, e); d1 = np.where(d1 == d0, d1 + 1e-9, d1)
        for k in range(len(E)): cache[tuple(E[k])] = len(V); V.append(m.V[a[k]] + (m.V[b[k]] - m.V[a[k]]) * t[k]); N.append(unit(m.N[a[k]] + (m.N[b[k]] - m.N[a[k]]) * t[k])); A.append(m.A[a[k]] + (m.A[b[k]] - m.A[a[k]]) * t[k])
    def edge(i, j, poly): seg.append((i, j)); w = np.mean([V[k] for k in poly], 0) - (V[i] + V[j]) / 2; [W.__setitem__(k, W.get(k, 0) + w) for k in (i, j)]
    for q in m.F:
        s = [d[i] for i in q]
        if min(s) >= 0: hi.append(q); continue
        if max(s) <= 0: lo.append(q); [edge(q[k - 1], q[k], q) for k in range(len(q)) if s[k - 1] == 0 and s[k] == 0]; continue
        P, L = [], []
        for k in range(len(q)):
            i, j = q[k - 1], q[k]
            if d[i] * d[j] < 0: c = cache[tuple(sorted((i, j)))]; P.append(c); L.append(c)
            if d[j] >= 0: P.append(j)
            if d[j] <= 0: L.append(j)
        z = [i for i in P if i >= len(m.V) or d[i] == 0]
        if len(P) > 2: hi.append(tuple(P))
        if len(L) > 2: lo.append(tuple(L))
        if len(z) == 2: edge(z[0], z[1], L)
    V, N, A = np.array(V).reshape(-1, 3), np.array(N).reshape(-1, 3), np.array(A).reshape(-1, 2); ch = {}
    for a, b in set(tuple(sorted(s)) for s in seg): ch.setdefault(a, []).append(b); ch.setdefault(b, []).append(a)
    loops, seen = [], set()
    for st in sorted(ch, key=lambda i: len(ch[i])):
        if st in seen: continue
        L = [st]; seen.add(st)
        while True:
            nx = [i for i in ch[L[-1]] if i not in seen]
            if not nx: break
            L.append(nx[0]); seen.add(nx[0])
        if len(L) > 1:
            if len(L) > 2 and L[0] in ch[L[-1]] and len(ch[L[0]]) == 2: L.append(L[0])
            loops.append((V[L], N[L], A[L], np.array([W[i] for i in L])))
    return tidy(M(V, N, lo, A)), tidy(M(V, N, hi, A)), loops
def tidy(m):
    """drops points nobody uses"""
    use = sorted({i for f in m.F for i in f}); k = {i: n for n, i in enumerate(use)}; return M(m.V[use], m.N[use], [tuple(k[i] for i in f) for f in m.F], m.A[use]) if use else M(np.zeros((0, 3)), np.zeros((0, 3)), [])
def rim(loop, inward=None, r=.005, depth=.03, seg=3, along=None, back=False):
    """turns the edge of an opening into a rounded edge with a wall. The opening is on the f < 0 side of the cut (back: on the other side), or where inward(points) says. along: direction of the wall, default straight into the body"""
    P, N = loop[0], loop[1]; C = np.cross(N, along_line(P)); W = (-loop[3] if back else loop[3]) if inward is None else inward(P); C = unit(C * np.sign((C * W).sum(-1, keepdims=True))); D = -N if along is None else np.broadcast_to(np.asarray(along, float), N.shape)
    rows = [(P + C * r * math.sin(a) - N * r * (1 - math.cos(a)), N * math.cos(a) + C * math.sin(a)) for a in np.linspace(0, math.pi / 2, seg + 1)]; e = rows[-1][0]; rows.append((e + D * depth, rows[-1][1])); return grid(np.stack([a for a, _ in rows], 1), np.stack([b for _, b in rows], 1), np.repeat(loop[2][:, None], len(rows), 1)), rows[-1][0]

# ================================================================== outlines: distance, inset
def path(x, y, P):
    """distance to an open line, with a sign: which side of it"""
    P = np.array(P, float); d = np.full(np.shape(x), 1e9); s = np.ones(np.shape(x))
    for i, (a, b) in enumerate(zip(P, P[1:])):
        e = b - a; q = ((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e); q = np.clip(q, -9 if i == 0 else 0, 9 if i == len(P) - 2 else 1); h = np.hypot(x - a[0] - e[0] * q, y - a[1] - e[1] * q); c = e[0] * (y - a[1]) - e[1] * (x - a[0]); n = h < d - 1e-9; d = np.where(n, h, d); s = np.where(n, np.where(c < 0, -1., 1.), s)
    return d * s
def polydist(x, y, P, r=0):
    """distance to a closed outline, negative inside; r rounds the corners"""
    P = np.array(P, float); o = 1 if ((P[:, 0] * np.roll(P[:, 1], -1)) - (P[:, 1] * np.roll(P[:, 0], -1))).sum() > 0 else -1
    if r: # pull every side in by r, then grow the result
        Q = []
        for i in range(len(P)):
            a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; u, v = unit(b - a), unit(c - b); n1, n2 = o * np.array([-u[1], u[0]]), o * np.array([-v[1], v[0]]); Q.append(b + (n1 + n2) * r / (1 + n1 @ n2))
        P = np.array(Q)
    d = np.full(np.shape(x), 1e9); ins = np.zeros(np.shape(x), bool)
    for i in range(len(P)):
        a, b = P[i - 1], P[i]; e = b - a; q = np.clip(((x - a[0]) * e[0] + (y - a[1]) * e[1]) / (e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - e[0] * q, y - a[1] - e[1] * q)); c = (a[1] > y) != (b[1] > y); ins ^= c & (x < (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1] + (0 if b[1] != a[1] else 1e-12)) + a[0])
    return np.where(ins, -d, d) - r
def inset(P, r):
    """a closed outline pulled in by r on every side"""
    P = np.array(P, float); o = 1 if ((P[:, 0] * np.roll(P[:, 1], -1)) - (P[:, 1] * np.roll(P[:, 0], -1))).sum() > 0 else -1; Q = []
    for i in range(len(P)):
        u, v = unit(P[i] - P[i - 1]), unit(P[(i + 1) % len(P)] - P[i]); n1, n2 = o * vec(-u[1], u[0]), o * vec(-v[1], v[0]); Q.append(P[i] + (n1 + n2) * r / max(1 + n1 @ n2, .3))
    return np.array(Q)

# ================================================================== openings and shut lines
def seam(m, f, w=.0025, depth=.012, r=.0018, within=None, mat=0, split=False):
    """a shut line: a gap 2w wide along f(V, A) = 0, both edges rounded, dark at the bottom. f must be a signed distance, e.g. path(V[:, 1], V[:, 2], points). within: only where within(V, A) < 0; keep it at least two cells of the net wide. split: gives the two sides apart (paint | black)"""
    rest = None
    if within is not None: m, rest, _ = cut(m, within)
    lo, hi, la = cut(m, lambda V, A: f(V, A) - w); lo, st, lb = cut(lo, lambda V, A: f(V, A) + w)
    add(mat, [rim(l, None, r, depth, 1)[0] for l in la], [rim(l, None, r, depth, 1, back=True)[0] for l in lb]); add(2, st.moved(-depth)); return (lo, hi) if split else join([lo, hi, rest])
def outline(m):
    """the open edges of a sheet as lines, with the direction into the sheet. A long edge that lies along two short ones is not open: without that, two openings close together leave a wall standing in the second one"""
    key = {}; at = [key.setdefault(tuple(v), i) for i, v in enumerate(m.V.round(6).tolist())]; E, W = {}, {}
    for q in m.F:
        c = m.V[list(q)].mean(0)
        for k in range(len(q)):
            e = tuple(sorted((at[q[k - 1]], at[q[k]])))
            if e[0] != e[1]: E.setdefault(e, []).append(c)
    open_ = [e for e, c in E.items() if len(c) == 1]; ends = np.array(sorted({i for e in open_ for i in e}), int)
    for a, b in open_:
        p, d = m.V[a], m.V[b] - m.V[a]; t = (m.V[ends] - p) @ d / (d @ d); on = (t > 1e-6) & (t < 1 - 1e-6) & (np.linalg.norm(m.V[ends] - p - d * t[:, None], axis=1) < 3e-6)
        if on.any():
            c = E.pop((a, b)); o = [a, *ends[on][np.argsort(t[on])], b]
            for i, j in zip(o, o[1:]): E.setdefault(tuple(sorted((int(i), int(j)))), []).extend(c)
    ch = {}
    for (a, b), c in E.items():
        if len(c) == 1:
            ch.setdefault(a, []).append(b); ch.setdefault(b, []).append(a)
            for i in (a, b): W[i] = W.get(i, 0) + unit(c[0] - (m.V[a] + m.V[b]) / 2)
    L, seen = [], set()
    for st in ch:
        if st in seen: continue
        l = [st]; seen.add(st)
        while True:
            nx = [i for i in ch[l[-1]] if i not in seen]
            if not nx: break
            l.append(nx[0]); seen.add(nx[0])
        l.append(l[0]); L.append((m.V[l], m.N[l], m.A[l], np.array([W[i] for i in l])))
    return L
def lower(l, d):
    """a line of a cut, d deeper"""
    return (l[0] - l[1] * d, *l[1:])
def sink(m, depth, r=.005):
    """lets a cut-out piece m of the flank drop inwards (-x) by depth(points), which may run out to nothing at one end. gives the floor and the walls"""
    f = grid_normals(M(m.V - X_ * depth(m.V)[:, None], m.N, m.F, m.A)); w = []
    for l in outline(m): a, e = rim(l, None, r, .0005, 2); n = a.N.reshape(len(e), -1, 3)[:, -1:]; w += [a, grid(np.stack([e, e - X_ * np.maximum(depth(e) - r, 0)[:, None]], 1), np.repeat(n, 2, 1))]
    return f, w

# ================================================================== solid parts
def plate(poly, o, ux, uy, th, b=.0015):
    """a flat part with thickness and broken edges: outline poly in the directions ux, uy, middle at o"""
    P = np.array(poly, float); P = P if ((P[:, 0] * np.roll(P[:, 1], -1)) - (P[:, 1] * np.roll(P[:, 0], -1))).sum() > 0 else P[::-1]; ux, uy, o = unit(vec(*ux)), unit(vec(*uy)), vec(*o); n = np.cross(ux, uy); Q = inset(P, b); k = len(P); at3 = lambda A, h: o + A[:, :1] * ux + A[:, 1:] * uy + n * h; h = th / 2
    V, N, Fa = [at3(Q, h), at3(Q, -h)], [np.tile(n, (k, 1)), np.tile(-n, (k, 1))], [tuple(range(k)), tuple(range(k, 2 * k))[::-1]]
    for i in range(k):
        j = (i + 1) % k; e = P[j] - P[i]; m = unit(vec(e[1], -e[0])); m = ux * m[0] + uy * m[1]; s = 2 * k + 4 * i; V.append(np.concatenate([at3(P[[i, j]], h - b), at3(P[[i, j]], b - h)])); N.append(np.tile(m, (4, 1))); Fa += [(s, s + 1, s + 3, s + 2), (i, j, s + 1, s), (k + i, k + j, s + 3, s + 2)]
    return turn(M(np.concatenate(V), np.concatenate(N), Fa))
def box(c, s, b=.0015, ax=(X_, Y_)):
    """block of size s around c, ax: its first two directions"""
    return plate([(-s[0] / 2, -s[1] / 2), (s[0] / 2, -s[1] / 2), (s[0] / 2, s[1] / 2), (-s[0] / 2, s[1] / 2)], c, ax[0], ax[1], s[2], b)
def frames(P, up=None):
    """two directions across a line that do not twist, and the direction along it"""
    T = along_line(P); u = np.cross(T[0], X_ if abs(T[0][0]) < .8 else Z_) if up is None else vec(*up); U = []
    for t in T: u = unit(u - t * (u @ t)); U.append(u)
    U = np.array(U); return U, np.cross(T, U), T
def net(R, out=None):
    """closed rings (m, n, 3), smooth all over"""
    N = unit(np.cross(np.gradient(R, axis=0), np.roll(R, -1, 1) - np.roll(R, 1, 1))); N = -N if (N * (R - R.mean(1, keepdims=True))).sum() < 0 else N; return grid(np.concatenate([R, R[:, :1]], 1), np.concatenate([N, N[:, :1]], 1) * (1 if out is None else out))
def lid(R, n):
    """one flat face through the points R, looking to n"""
    return turn(M(R, np.tile(unit(vec(*n)), (len(R), 1)), [tuple(range(len(R)))]))
def tube(P, r, n=10, caps=True):
    """round bar along P, r may change along it"""
    P = np.asarray(P, float); U, W, T = frames(P); a = np.linspace(0, 2 * math.pi, n, endpoint=False); r = np.broadcast_to(r, (len(P),)); R = P[:, None] + (U[:, None] * np.cos(a)[None, :, None] + W[:, None] * np.sin(a)[None, :, None]) * r[:, None, None]; m = net(R); return join([m, lid(R[0], -T[0]), lid(R[-1], T[-1])]) if caps else m
def turned(o, d, prof, n=16, up=None):
    """a lathe part: prof = (radius, height) along d from o; every corner of prof is a hard edge"""
    d = unit(vec(*d)); u = unit(np.cross(d, X_ if abs(d[0]) < .8 else Z_)); v = np.cross(d, u); a = np.linspace(0, 2 * math.pi, n + 1); c = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]; ms = []
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]): q = unit(vec(h1 - h0, r0 - r1)); ms.append(grid(np.stack([vec(*o) + c * r0 + d * h0, vec(*o) + c * r1 + d * h1], 1), np.repeat((c * q[0] + d * q[1])[:, None], 2, 1)))
    return join(ms)
def bolt(o, d, r=.006):
    """six-sided bolt head with a washer at o, looking to d"""
    return turned(o, d, [(r * 1.5, 0), (r * 1.5, r * .25), (r, r * .25), (r, r * .9), (0, r * .9)], 6)
def sweep(P, U, W, prof, caps=True, closed=True):
    """draws the outline prof = [(u, w), ...] along the line P, u along the directions U, w along W (usually: U out of the skin, W across). The work horse: slats, trims, light lines, seals, lips"""
    P, U, W = [np.asarray(a, float) for a in (P, np.broadcast_to(U, np.shape(P)), np.broadcast_to(W, np.shape(P)))]; f = np.array(prof, float); o = 1 if ((f[:, 0] * np.roll(f[:, 1], -1)) - (f[:, 1] * np.roll(f[:, 0], -1))).sum() > 0 else -1; ms = []; T = along_line(P)
    for i in range(len(f) if closed else len(f) - 1): a, b = f[i], f[(i + 1) % len(f)]; e = unit(b - a) * o; N = U * e[1] - W * e[0]; ms.append(grid(np.stack([P + U * a[0] + W * a[1], P + U * b[0] + W * b[1]], 1), np.repeat(N[:, None], 2, 1)))
    if caps: ms += [lid(P[k] + U[k] * f[:, :1] + W[k] * f[:, 1:], T[k] * s) for k, s in ((0, -1), (-1, 1))]
    return join(ms)
def torus(o, ax, R0, r, n=18, k=8):
    """ring round the axis ax"""
    ax = unit(vec(*ax)); u = unit(np.cross(ax, X_ if abs(ax[0]) < .8 else Z_)); v = np.cross(ax, u); a = np.linspace(0, 2 * math.pi, n + 1); b = np.linspace(0, 2 * math.pi, k + 1); c = u * np.cos(a)[:, None] + v * np.sin(a)[:, None]; N = c[:, None] * np.cos(b)[None, :, None] + ax * np.sin(b)[None, :, None]; return grid(vec(*o) + c[:, None] * R0 + N * r, N)
def roundrect(w, h, r, k=3):
    """outline of a box with round corners"""
    return np.array([(sx * (w / 2 - r) + r * math.cos(q + a), sy * (h / 2 - r) + r * math.sin(q + a)) for sx, sy, q in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, 1.5 * math.pi)) for a in np.linspace(0, math.pi / 2, k + 1)])
def gauze(poly, o, ux, uy, step=.016, w=.0022):
    """crossing flat wires inside a convex outline"""
    P = np.array(poly, float); ux, uy, o = unit(vec(*ux)), unit(vec(*uy)), vec(*o); n = np.cross(ux, uy); ms = []
    for s, h in ((1, 0), (-1, .0015)):
        d, q = unit(vec(1, s * 1.0)), unit(vec(-s * 1.0, 1)); c = P @ q
        for a in np.arange(c.min() + step / 2, c.max(), step):
            hit = []
            for i in range(len(P)):
                e0, e1 = c[i - 1] - a, c[i] - a
                if e0 * e1 < 0: hit.append((P[i - 1] + (P[i] - P[i - 1]) * e0 / (e0 - e1)) @ d)
            if len(hit) == 2 and abs(hit[1] - hit[0]) > .01: z = np.array([d * hit[0] + q * (a - w / 2), d * hit[1] + q * (a - w / 2), d * hit[1] + q * (a + w / 2), d * hit[0] + q * (a + w / 2)]); ms.append(lid(o + z[:, :1] * ux + z[:, 1:] * uy + n * h, n))
    return join(ms)
def grid_normals(m):
    """new normals for a sheet whose points were moved, from its own polygons"""
    N = np.zeros_like(m.V)
    for f in m.F: q = m.V[list(f)]; g = sum(np.cross(q[k] - q[0], q[k + 1] - q[0]) for k in range(1, len(f) - 1)); N[list(f)] += g
    m.N = unit(N); return m


# ================================================================== things laid on the skin
def rivets(P, N, C, step=.072, off=.02, r=.004):
    """a row of flush rivets beside the line P (normals N), moved off in the direction C, one every step"""
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.arange(step * .7, s[-1] - step * .5, step); g = lambda a: np.stack([np.interp(q, s, a[:, j]) for j in range(3)], -1); return join([turned(p + c * off, n, [(r * 1.3, -.0003), (r, .0008), (0, .0008)], 8) for p, n, c in zip(g(P), unit(g(N)), unit(g(C)))])
def slat(P, N, deep=.040, th=.006, tilt=.012, proud=-.002, W=Z_):
    """one blade of a grille or louvre: runs along P, its front edge `proud` over the skin, reaches deep inwards and climbs by tilt in the direction W on the way"""
    return sweep(P, N, W, [(proud, -th / 2), (proud + .0015, th / 2), (-deep, tilt + th / 2), (-deep, tilt - th / 2)])
def lightline(P, N, W=Z_, h=.0076, proud=-.004):
    """a thin light bar along P, h high, its face `proud` over the skin. Lay it on a shelf (slat with tilt 0) and keep the dark gap to the next one wider than the line"""
    a, b = h / 2, h / 2 - .0013; return sweep(P, N, W, [(proud - .010, -a), (proud - .0015, -a), (proud, -b), (proud, b), (proud - .0015, a), (proud - .010, a)])
def mark(P, N, up_, shapes, k=1.):
    """small flat signs in ink just over the skin at P. shapes: outlines in metres, k scales them. No words, no badges"""
    U = unit(up_ - N * (up_ @ N)); S = np.cross(U, N); o = P + N * .0007; return join([lid(np.array([o + S * a * k + U * b * k for a, b in q]), N) for q in shapes])
def pipe(pts, r=.024, n=27, clamp=.75, flange=True):
    """a bent bright pipe through pts, with a bolted flange where it starts and a clamp with its screw at the part clamp of its length: adds itself. Start and end it inside something, a pipe that comes from nowhere looks wrong"""
    w = wire(pts, n); add(METAL, tube(w, r, 10, caps=False))
    if flange: d = unit(w[1] - w[0]); u = unit(np.cross(d, X_ if abs(d[0]) < .8 else Z_)); v = np.cross(d, u); add(METAL, turned(w[1] - d * .002, d, [(r, 0), (r * 1.5, 0), (r * 1.5, .008), (r, .008)], 16), [bolt(w[1] + d * .006 + (u * math.cos(a) + v * math.sin(a)) * r * 1.33, d, .0045) for a in (.5, 2.6, 4.7)])
    if clamp: j = int(clamp * n); d = unit(w[j + 1] - w[j]); u = unit(np.cross(d, X_ if abs(d[0]) < .8 else Z_)); add(FAN, turned(w[j] - d * .009, d, [(r, 0), (r * 1.17, 0), (r * 1.17, .018), (r, .018)], 16)); add(METAL, box(w[j] + u * r * 1.5, (.014, .016, .014)), bolt(w[j] + u * r * 1.5 + X_ * .007, X_, .004))
def tip(o, w, h, length=.19, pr=.026, wall=.0055):
    """a flat hollow exhaust of blued steel, mouth at o looking backwards, w x h, round (radius pr) where the pipe enters `length` before the mouth; the glow sits 9 cm inside: adds itself"""
    o = vec(*o); a = roundrect(w, h, min(w, h) * .26); th = np.arctan2(a[:, 1] / h, a[:, 0] / w); c = np.stack([np.cos(th), np.sin(th)], -1) * pr; R = lambda q, y: o + np.stack([q[:, 0], 0 * q[:, 0] + y, q[:, 1]], -1); L = [R(c, length)] + [R(c * (1 - k) + a * k, length * (.94 - .24 * k)) for k in (.25, .6, .9)] + [R(a, length * .64), R(a, .004), R(inset(a, .0015), 0)]; inn = [R(inset(a, wall), y) for y in (0, .05, .10)]
    m = net(np.array(inn)); m.N = -m.N; f = np.stack([L[-1], inn[0]], 1); add(BLUED, net(np.array(L)), turn(m), grid(np.concatenate([f, f[:1]]), np.broadcast_to(-Y_, (len(f) + 1, 2, 3)))); add(DARK, lid(inn[-1], -Y_)); add(JET, lid(R(roundrect(w * .62, h * .30, h * .11), .092), -Y_))

# ================================================================== wheels: they lie flat, outer face up (+z), middle at the origin
def polar(r, a, z):
    """points at radius r, angle a, height z"""
    return np.stack([r * np.cos(a), r * np.sin(a), 0 * a + z], -1)
def spun(prof, n=60, soft=()):
    """turned part from (radius, height) points; edges are hard except at the points whose number is in soft"""
    P = np.array(prof, float); e = unit(np.diff(P, axis=0)); m = np.stack([e[:, 1], -e[:, 0]], -1); a = np.linspace(0, 2 * math.pi, n + 1); c = np.stack([np.cos(a), np.sin(a), 0 * a], -1); ms = []
    for i in range(len(P) - 1):
        n0 = unit(m[i] + m[i - 1]) if i in soft and i else m[i]; n1 = unit(m[i] + m[i + 1]) if i + 1 in soft and i + 2 < len(P) else m[i]; ms.append(grid(np.stack([c * P[i][0] + Z_ * P[i][1], c * P[i + 1][0] + Z_ * P[i + 1][1]], 1), np.stack([c * n0[0] + Z_ * n0[1], c * n1[0] + Z_ * n1[1]], 1)))
    return join(ms)
def tyre(R=.36, half=.1275, bead=.256, blocks=36, n=52):
    """a tyre: smooth walls, three ribs with grooves, a shoulder of slanted blocks. R radius, half its half width, bead the inner radius"""
    h = half / .1275; f = lambda r: np.interp(r, [.256, .339, .36], [bead, R - .021, R]); Q = lambda L: [(f(r), z * h) for r, z in L]; wall = Q([(.256, .090), (.262, .104), (.270, .106), (.283, .121), (.300, .1275), (.322, .1265), (.339, .117)]); crown = Q([(.3575, .084), (.3575, .076), (.3515, .076), (.3515, .069), (.3592, .069), (.3600, .030), (.3535, .030), (.3535, .022), (.3600, .022)]); neg = lambda L: [(r, -z) for r, z in L]
    T = [spun(wall[::-1], n, (1, 2, 3)), spun(neg(wall), n, (3, 4, 5)), spun(crown[::-1], n), spun(neg(crown), n), spun([(R, -.022 * h), (R, .022 * h)], n)]; da = 2 * math.pi / blocks; (r0, z0), (r1, z1) = wall[-1], crown[0]; nm = unit(vec(z0 - z1, r1 - r0)); q = lambda a, r, z, d, s: polar(r - d * nm[0], np.array([a]), s * (z - d * nm[1]))[0]; quad = lambda A, N: turn(M(np.array(A), np.array(N), [(0, 1, 2, 3)]))
    for s in (1, -1):
        for k in range(blocks):
            a, b, c = np.array([0, .8, 1]) * da + k * da; sl = .3 * da * s; d = .006; N = lambda a: vec(math.cos(a) * nm[0], math.sin(a) * nm[0], s * nm[1]); T += [quad([q(a, r0, z0, 0, s), q(b, r0, z0, 0, s), q(b + sl, r1, z1, 0, s), q(a + sl, r1, z1, 0, s)], [N(a), N(b), N(b), N(a)]), quad([q(b, r0, z0, d, s), q(c, r0, z0, d, s), q(c + sl, r1, z1, d, s), q(b + sl, r1, z1, d, s)], [N(b)] * 4)]
            for e, g in ((b, 1), (c, -1)): T.append(quad([q(e, r0, z0, 0, s), q(e + sl, r1, z1, 0, s), q(e + sl, r1, z1, d, s), q(e, r0, z0, d, s)], [vec(-math.sin(e), math.cos(e), 0) * g] * 4))
    return join(T)
def fan(n=11, r0=.056, r1=.2255, chord=(.040, .086), twist=(1.02, .50), back=.30, z=.034, steps=7):
    """turbine blades from r0 to r1: chord and twist (radians) at root and tip, back: how far the tip lies behind, z: height of their middle"""
    ms = []
    for k in range(n):
        S = []
        for r in np.linspace(r0, r1, steps): f = (r - r0) / (r1 - r0); c, w = chord[0] + (chord[1] - chord[0]) * f, twist[0] + (twist[1] - twist[0]) * f; q = np.array([(-.5, 0), (-.2, .055), (.2, .050), (.5, 0), (.2, .012), (-.2, .015)]) * c; S.append(polar(r, k * 2 * math.pi / n - back * f * f + (q[:, 0] * math.cos(w) - q[:, 1] * math.sin(w)) / r, z + q[:, 0] * math.sin(w) + q[:, 1] * math.cos(w)))
        S = np.array(S)
        for Q, up in ((S[:, [0, 1, 2, 3]], 1), (S[:, [3, 4, 5, 0]], -1)): N = unit(np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1))); ms.append(grid(Q, N * (up if N[..., 2].mean() > 0 else -up)))
    return join(ms)
def rise(ms, d):
    """parts moved up by d"""
    m = join(ms if isinstance(ms, (list, tuple)) else [ms]); return M(m.V + Z_ * d, m.N, m.F, m.A)

# ================================================================== openings with curved sides, lines with corners, finding the skin 
def some(ms):
    """join, which may also be of nothing"""
    ms = [m for m in ms if len(m.F)]; return join(ms) if ms else M(np.zeros((0, 3)), np.zeros((0, 3)), [])
def take(m, fs, near=None):
    """takes out the piece where all functions are negative, one side after the other, so its corners stay sharp. gives the piece and the rest"""
    rest = []
    if near is not None: m, r, _ = cut(m, near); rest.append(r)
    for f in fs: m, r, _ = cut(m, f); rest.append(r)
    return m, some(rest)
def edges(m, drop=None):
    """the open edges of a piece, without the stretch on the middle line of the car (it is not an edge), without what drop(points) names and without slits of no width where two cuts met"""
    out = []
    for l in outline(m):
        if np.linalg.norm(np.cross(l[0] - l[0][0], np.roll(l[0], -1, 0) - l[0][0]).sum(0)) < 2e-5: continue
        q = np.abs(l[0][:, 0]) < 1e-5; q = q if drop is None else q | drop(l[0]); b = q[:-1] & q[1:]
        if not b.any(): out.append(l); continue
        k = int(np.nonzero(b)[0][0]) + 1; n = len(b); o = [(k + i) % n for i in range(n)]; run = [o[0]]
        for a in o:
            if b[a]:
                if len(run) > 1: out.append(tuple(v[run] for v in l))
                run = [(a + 1) % n]
            else: run.append((a + 1) % n)
        if len(run) > 1: out.append(tuple(v[run] for v in l))
    return out
def opening(m, fs, near=None, deep=.05, b=.009, gap=.003, r=.003, bez=GLASS, along=None, drop=None, lip=PAINTED):
    """an opening the way a real car has it: painted edge, hairline gap, black frame b wide, wall. fs: distances, negative inside. gives the sheet and the bottom, still at the height of the skin"""
    w = lambda d: [(lambda V, A, f=f: f(V, A) + d) for f in fs]; hole, m = take(m, fs, near); add(lip, [rim(l, None, r, .010, 2)[0] for l in edges(hole, drop)]); inn, g = take(hole, w(gap)); add(DARK, g.moved(-.013)); core, ring = take(inn, w(gap + b))
    add(bez, ring.moved(-.0015), [rim(lower(l, .0015), None, .0015, .011, 1, back=True)[0] for l in edges(inn, drop)], [rim(lower(l, .0015), None, .002, deep, 1, along=along)[0] for l in edges(core, drop)]); return m, core
def slant(a, b, xy=lambda V: (V[:, 0], V[:, 2])):
    """distance to the straight line from a to b, negative on its left"""
    a, b = vec(*a), vec(*b); e = unit(b - a); return lambda V, A: (lambda x, y: (x - a[0]) * e[1] - (y - a[1]) * e[0])(*xy(V))
SEEN = {'side': lambda V: (V[:, 1], V[:, 2]), 'top': lambda V: (V[:, 0], V[:, 1]), 'back': lambda V: (V[:, 0], V[:, 2])}
def sides_of(P, seen='side'):
    """the sides of an outline as cutting functions for take() and opening(). seen: 'side' (y, z), 'top' (x, y), 'back' (x, z). The outline must be convex: a hollow corner silently cuts the opening down to a triangle, so that is refused"""
    P = [vec(*q) for q in P]; a = sum(p[0] * q[1] - p[1] * q[0] for p, q in zip(P, P[1:] + P[:1])); P = P if a > 0 else P[::-1]
    for i in range(len(P)):
        u, v = P[i - 1] - P[i - 2], P[i] - P[i - 1]
        if u[0] * v[1] - u[1] * v[0] < -1e-9: raise ValueError(f'this outline is hollow at {P[i - 1]}')
    return [slant(P[i - 1], P[i], SEEN[seen]) for i in range(len(P))]
def bar(P, U, prof, mat):
    """draws an outline along a line with corners: at each corner the parts meet on the bisector. U: out of the skin"""
    P = np.array(P, float); U = unit(np.broadcast_to(np.asarray(U, float), P.shape)); e = unit(np.diff(P, axis=0)); a, b = np.r_[e[:1], e], np.r_[e, e[-1:]]; W = np.cross(U, unit(a + b)); W = unit(W) / np.maximum(.4, np.abs((unit(np.cross(U, a)) * unit(W)).sum(-1, keepdims=True))); add(mat, sweep(P, U, W, prof))
def loftm(rows, hard=(), closed=True, caps=True):
    """a body through cross-sections with the same number of points; hard: numbers of the points where the surface has a real edge"""
    G = np.array(rows, float); n = G.shape[1]; hard = sorted(hard) or [0]; ms = []; T = np.gradient(G, axis=0)
    for a, b in zip(hard, hard[1:] + [hard[0] + n]):
        if not closed and b >= n: continue
        q = G[:, [k % n for k in range(a, b + 1)]]; N = unit(np.cross(T[:, [k % n for k in range(a, b + 1)]], np.gradient(q, axis=1))); mid = G.mean(1, keepdims=True); N = -N if (N * (q - mid)).sum() < 0 else N; ms.append(grid(q, N))
    if caps: ms += [lid(G[0], G[0].mean(0) - G[1].mean(0)), lid(G[-1], G[-1].mean(0) - G[-2].mean(0))]
    return join(ms)
class Finder:
    """where is the skin above (x, y), beside (y, z) or before (x, z)? For everything that is laid on it"""
    def __init__(s, P, N): s.V, s.N = P.reshape(-1, 3), N.reshape(-1, 3); m, n = P.shape[:2]; q = np.arange(m * n).reshape(m, n); a, b, c, d = [q[i:m - 1 + i, j:n - 1 + j].ravel() for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))]; s.T = np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
    def hit(s, axis, U, sign=1):
        U = np.asarray(U, float).reshape(-1, 2); i, j = [k for k in range(3) if k != axis]; A, B, C = [s.V[s.T[:, k]] for k in range(3)]; P, N = np.full((len(U), 3), np.nan), np.zeros((len(U), 3)); x = lambda a, b: a[:, i] * b[:, j] - a[:, j] * b[:, i]; D = x(B - A, C - A); ok = np.abs(D) > 1e-10; D = np.where(ok, D, 1)
        for k, (u, v) in enumerate(U):
            Q = np.zeros_like(A); Q[:, i], Q[:, j] = u, v; b, c = x(Q - A, C - A) / D, x(B - A, Q - A) / D; h = np.nonzero(ok & (b > -1e-6) & (c > -1e-6) & (b + c < 1 + 1e-6))[0]
            if len(h): z = sign * (A[h, axis] + (B - A)[h, axis] * b[h] + (C - A)[h, axis] * c[h]); m = z.argmax(); h = h[m]; P[k, i], P[k, j], P[k, axis] = u, v, sign * z[m]; w = s.N[s.T[h]]; N[k] = unit(w[0] * (1 - b[h] - c[h]) + w[1] * b[h] + w[2] * c[h])
        return P, N
    def z(s, x, y): return np.nan_to_num(s.hit(2, np.stack([np.ravel(x), np.ravel(y)], -1))[0][:, 2], nan=.3)
