"""The tape measure. Needs only python3 and numpy, takes a few seconds. Three uses:

    python3 scripts/measure.py cars/one                 checks a car.py: size against SIZE, gaps round the tyres, symmetry, triangles, broken points
    python3 scripts/measure.py cars/one/car.glb         measures a finished file, exactly as somebody else will get it
    python3 scripts/measure.py photo refs/side.jpg 2.65 412,610 1490,604 700,395m ...
        reads a side photo: the wheelbase in metres, the pixel of the front hub, of the rear hub, then any points. Gives each as (y, z) in metres, ready for the lines of a body.
        An m behind a point says: it lies in the middle of the car (roof, bonnet, tip of nose and tail), not on the near side. The middle is further away and looks smaller; without the m
        the overhangs come out up to 20 cm too short. far=12: metres from the camera to the car (a phone about 6, a press photo 12 to 20), eye=1.0: height of the camera, hub=.34: of the hubs, width=1.9"""
import sys, os, json, math, struct, types, signal
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))

def picture_size(f):
    """width and height of a .jpg or .png"""
    b = open(f, 'rb').read()
    if b[:4] == b'\x89PNG': return struct.unpack('>II', b[16:24])
    i = 2
    while b[:2] == b'\xff\xd8' and i < len(b) - 9:
        if b[i] != 255: i += 1; continue
        if 0xC0 <= b[i + 1] <= 0xCF and b[i + 1] not in (0xC4, 0xC8, 0xCC): h, w = struct.unpack('>HH', b[i + 5:i + 9]); return w, h
        i += 2 + (struct.unpack('>H', b[i + 2:i + 4])[0] if b[i + 1] not in (0xFF, 0xD8, 0x01) else 0)
    raise SystemExit(f'Error: {f} is neither .jpg nor .png')

def photo(args):
    opt = dict(a.split('=') for a in args if '=' in a); args = [a for a in args if '=' not in a]; w, h = picture_size(args[0]); base = float(args[1]); raw = args[2:]; mid = [a.endswith('m') for a in raw]; P = np.array([[float(v) for v in a.rstrip('m').split(',')] for a in raw]); hub, far, half = float(opt.get('hub', .34)), float(opt.get('far', 12)), float(opt.get('width', 1.9)) / 2; eye_z = float(opt.get('eye', 1.))
    f, r = P[0], P[1]; d = f - r; px = np.linalg.norm(d); e = d / px; up = np.array([e[1], -e[0]]) * (1 if e[0] > 0 else -1); m = (f + r) / 2; cy = (np.array([w, h]) / 2 - m) * base / px @ e
    print(f'{px / base:.1f} pixels are one metre at the near wheels, one pixel is {1000 * base / px:.1f} mm. y = 0 is halfway between the hubs, z = 0 the ground. Camera taken to be {far:g} m away')
    for p, k in zip(P, mid): q = (p - m) * base / px; y, z, g = q @ e, q @ up + hub, (far + half) / far if k else 1; y, z = cy + (y - cy) * g, eye_z + (z - eye_z) * g; print(f'  pixel {p[0]:.0f},{p[1]:.0f}   y {y:+.3f}   z {z:.3f}' + ('   (in the middle of the car)' if k else ''))

def glb(path):
    """the points of every object in a .glb: [(name, points (x, y, z) in the car's axes, triangles)]"""
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]; out = []
    def acc(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(D, '<f4', a['count'] * 3, o).reshape(-1, 3).astype(float)
    def tri(i): a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]; return np.frombuffer(D, {5121: 'u1', 5123: '<u2', 5125: '<u4'}[a['componentType']], a['count'], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, 3).astype(int)
    def walk(i, M):
        o = J['nodes'][i]; T = np.eye(4)
        if 'matrix' in o: T = np.array(o['matrix'], float).reshape(4, 4).T
        else:
            x, y, z, w = o.get('rotation', (0, 0, 0, 1)); R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]); T[:3, :3] = R * np.array(o.get('scale', (1, 1, 1)), float); T[:3, 3] = o.get('translation', (0, 0, 0))
        M = M @ T
        if 'mesh' in o:
            for p in J['meshes'][o['mesh']]['primitives']: v = acc(p['attributes']['POSITION']); v = v @ M[:3, :3].T + M[:3, 3]; out.append((o.get('name', '?'), np.stack([v[:, 0], -v[:, 2], v[:, 1]], -1), J['accessors'][p['indices']]['count'] // 3, tri(p['indices']))) 
        for c in o.get('children', []): walk(c, M)
    for i in J['scenes'][J.get('scene', 0)]['nodes']: walk(i, np.eye(4))
    return out

def along(V, E, step=.012):
    """points along the edges E near the wheels: a straight arch has points only at its corners"""
    E = np.unique(np.sort(np.asarray(E, int), 1), axis=0); a, b = V[E[:, 0]], V[E[:, 1]]; n = np.linalg.norm(b - a, axis=1); k = (n > step) & (np.maximum(a[:, 0], b[:, 0]) > .3); a, b, n = a[k], b[k], np.ceil(n[k] / step).astype(int); return np.concatenate([V] + [a[n == c][:, None] + (b[n == c] - a[n == c])[:, None] * np.linspace(0, 1, c + 1)[None, 1:-1, None] for c in np.unique(n)], axis=None).reshape(-1, 3) if len(n) else V

def report(parts, wheels, size, limits={}, clear=True, outer={}, lift=0):
    """parts: [(name, points, triangles, broken)], wheels: [(name, points)]"""
    body = np.concatenate([p[1] for p in parts if '_extra_' not in p[0] and '_brake_' not in p[0]]); every = np.concatenate([p[1] for p in parts] + [w[1] for w in wheels]); lo, hi = body.min(0), body.max(0); L, H = every.min(0), every.max(0); hubs = np.array([(w[1].min(0) + w[1].max(0)) / 2 for w in wheels]) if wheels else np.zeros((0, 3)); got = {'length': hi[1] - lo[1], 'width': hi[0] - lo[0], 'height': hi[2], 'clearance': lo[2]}
    if len(hubs) == 4: F, Rr = hubs[hubs[:, 1] > 0], hubs[hubs[:, 1] < 0]; got |= {'wheelbase': F[:, 1].mean() - Rr[:, 1].mean(), 'track front': np.ptp(F[:, 0]), 'track rear': np.ptp(Rr[:, 0]), 'wheel': np.ptp(wheels[0][1][:, 2])}
    print(f"{'':14}{'wanted':>10}{'built':>10}{'off by':>10}   mm"); bad = 0
    for k, v in got.items():
        w = size.get(k); off = '' if w is None else f'{(v - w) * 1000:+.1f}'; bad += w is not None and abs(v - w) > .001; print(f"{k:14}{'' if w is None else f'{w * 1000:.0f}':>10}{v * 1000:10.1f}{off:>10}")
    if abs(lift) > .012: print(f'WARNING: the clearance in SIZE moves the body {abs(lift) * 1000:.0f} mm {"up from" if lift > 0 else "down onto"} its wheels, against the drawing. See "lowest" for the part that decides it, or set clearance to {(got["clearance"] - lift):.3f}')
    if outer: print('what reaches furthest: ' + ', '.join(f'{k} {v}' for k, v in outer.items()))
    ex = [f'{a} {b * 1000:.0f}' for a, b, c in (('length', H[1] - L[1], got['length']), ('width', H[0] - L[0], got['width']), ('height', H[2], got['height'])) if abs(b - c) > .002]; print('with wing, mirrors and aerials: ' + ', '.join(ex)) if ex else None
    # both halves alike: every point needs its mirror image (parts on one side only are listed as extras or stand in the middle)
    q = np.concatenate([p[1] for p in parts if '_middle_' not in p[0]]); a = {tuple(v) for v in np.round(q * [1, 1, 1], 4).tolist()}; miss = [v for v in a if (round(-v[0], 4) + 0., v[1], v[2]) not in a]; print(f'left and right: ' + ('the same to a tenth of a millimetre' if len(miss) < 1e-3 * len(a) else f'{len(miss)} of {len(a)} points have no mirror image'))
    for w, h in zip(wheels, hubs):
        if h[0] < 0 or not clear: continue
        r = np.hypot(w[1][:, 1] - h[1], w[1][:, 2] - h[2]); R = r.max(); face = w[1][r > R * .8][:, 0].max(); inner = w[1][:, 0].min(); skin = np.concatenate([q for p in parts if 'extra' not in p[0] for _, q in p[4]]); who = np.concatenate([np.full(len(q), w_) for p in parts if 'extra' not in p[0] for w_, q in p[4]]); pick = (np.hypot(skin[:, 1] - h[1], skin[:, 2] - h[2]) < R + .25) & (skin[:, 0] > .3); near, who = skin[pick], who[pick]; d = np.hypot(near[:, 1] - h[1], near[:, 2] - h[2]); ang = np.degrees(np.arctan2(near[:, 2] - h[2], near[:, 1] - h[1])); edge = near[:, 0] > face - .03
        g = lambda a, b: (d[edge & (ang > a) & (ang < b)].min() - R) * 1000 if (edge & (ang > a) & (ang < b)).any() else float('nan'); top = near[edge & (np.abs(ang - 90) < 25)]; inside = (d < R - .002) & (d > R * .82) & (near[:, 0] < face) & (near[:, 0] > inner); hit = int(inside.sum()); print(f"{'front' if h[1] > 0 else 'rear'} tyre: air above {g(60, 120):.0f}, before {g(0, 40):.0f}, behind {g(140, 180):.0f} mm; its face lies {(top[:, 0].max() - face) * 1000 if len(top) else float('nan'):.0f} mm inside the wing" + (f'   PROBLEM: {", ".join(sorted(set(who[inside])))} stands in the tyre, up to {(R - d[inside].min()) * 1000:.0f} mm, at x {near[inside][:, 0].min():.2f} to {near[inside][:, 0].max():.2f}' if hit else '')); bad += hit > 0; a = g(60, 120)
        if a < 5: print(f'PROBLEM: the {"front" if h[1] > 0 else "rear"} tyre touches the arch. Is the lowest part of the car higher than the clearance in SIZE? Then the body was lowered onto its wheels: raise clearance'); bad += 1
    if len(hubs) == 4: # angles a kerb or a ramp may have
        R = got['wheel'] / 2; yf = F[:, 1].mean(); v = body[body[:, 1] > yf + R * .5]; k = v[:, 1] > yf + .02; ap = math.degrees(np.arctan2(v[k][:, 2], v[k][:, 1] - yf).min()); print(f'ramp the nose clears: {ap:.1f} degrees')
    total = {}
    for n, p, t, b, _ in parts: k = n.replace('body_', '').replace('extra_', '').replace('middle_', '').replace('brake_', ''); r = total.setdefault(k, [0, 0]); r[0] += t; r[1] += b
    T = sum(v[0] for v in total.values()); W = sum(w[2] for w in wheels) / max(1, len(wheels)); print(f'triangles: body {T}, one wheel {W:.0f}, whole car {T + 4 * W:.0f}'); print('  ' + ', '.join(f'{k} {v[0]}' for k, v in sorted(total.items(), key=lambda q: -q[1][0]))); br = {k: v[1] for k, v in total.items() if v[1]}; bad += len(br)
    if br: print('PROBLEM: broken points in', br)
    for k, v in {**{'triangles': 1e9, 'wheel': 1e9}, **limits}.items():
        n = {'triangles': T, 'wheel': W}.get(k, got.get(k)); over = n < v if k == 'clearance' else n > v
        if over: print(f'WARNING: {k} is {n:.5g}, the limit is {v:g}'); bad += 1
    print('ALL GOOD' if not bad else f'{bad} THINGS TO FIX'); return bad

def script(folder):
    """runs body() and wheel() of a car.py without Blender"""
    if hasattr(signal, 'alarm'): signal.alarm(90) # an endless loop ends here, not in Blender
    sys.path[:0] = [HERE, folder]; sys.modules['bpy'] = types.ModuleType('bpy'); sys.modules['mathutils'] = types.ModuleType('mathutils'); import kit; got = []
    def emit(name, mat, ms, mirror=True): m = kit.join(ms if isinstance(ms, (list, tuple)) else [ms]); V = np.concatenate([m.V, m.V * [-1, 1, 1]]) if mirror else m.V; got.append((name, V, sum(len(f) - 2 for f in m.F) * (2 if mirror else 1), int((~np.isfinite(np.c_[m.V, m.N])).any(1).sum()), [(getattr(q, 'who', name), along(q.V, [(f[i - 1], f[i]) for f in q.F for i in range(len(f))])) for q in (ms if isinstance(ms, (list, tuple)) else [ms]) if len(q.F)]))
    kit.emit = emit; import car; car.body(); body = got[:]; got.clear(); wheels = []
    if hasattr(car, 'wheel'):
        car.wheel(); V = np.concatenate([g[1] for g in got]); t = sum(g[2] for g in got)
        for x, y, z, *w in kit.wheels_at(car.WHEELS):
            for s in (1, -1): v = V * [1, 1, w[0] if w else 1]; wheels.append(('wheel', np.stack([s * v[:, 2] + s * x, v[:, 1] + y, -s * v[:, 0] + z], -1), t))
    return report(body, wheels, getattr(car, 'SIZE', {}), getattr(car, 'LIMITS', {}), outer={k: 'the body' if v == 'done' else v for k, v in kit.OUTERMOST.items()}, lift=float(np.interp(0, kit.FIT[2].t, kit.FIT[2].v)) if kit.FIT else 0)

if __name__ == '__main__':
    if len(sys.argv) < 2: raise SystemExit(__doc__)
    if sys.argv[1] == 'photo': photo(sys.argv[2:])
    elif sys.argv[1].endswith('.glb'):
        P = glb(sys.argv[1]); W = {}
        for n, v, t, _ in P:
            if n.startswith('wheel'): W.setdefault((np.sign(v[:, 0].mean()), np.sign(v[:, 1].mean())), []).append((v, t))
        size = {}; f = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), 'car.py')
        if os.path.exists(f): # the wanted size stands in the car.py beside it
            import ast
            for n in ast.parse(open(f).read()).body:
                if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'SIZE': size = eval(compile(ast.Expression(n.value), f, 'eval'), {'dict': dict})
        sys.exit(1 if report([(n, v, t, 0, [(n, along(v, np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])))]) for n, v, t, f in P if not n.startswith('wheel')], [('wheel', np.concatenate([a for a, _ in q]), sum(b for _, b in q)) for q in W.values()], size) else 0)
    else: sys.exit(1 if script(os.path.abspath(sys.argv[1])) else 0)
