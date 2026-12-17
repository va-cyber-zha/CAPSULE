# Grid autorouter for capsule_main_v2 (2 signal layers + plane fan-out), with rip-up and re-route.
import pcbnew, numpy as np, cv2, ctypes, sys, json, math, os, time
SRC, OUT = sys.argv[1], sys.argv[2]
G = 0.05; OX, OY = 100.0, 100.0; BW, BH = 100.0, 80.0
NX, NY = int(round(BW / G)) + 1, int(round(BH / G)) + 1
MARG = 0.04
ISLAND = (55.5, 63.5, 72.0, 79.5)        # VBAT_LTE island on In2, board-relative mm
MCUBOX = (37.0, 27.0, 66.0, 54.0)        # power trunks stay out of the MCU area
lib = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), "libastar.so"))
lib.rt_route.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_int, ctypes.c_long]
assert lib.rt_init(NX, NY) == 0
board = pcbnew.LoadBoard(SRC)
def cell(xmm, ymm): return int(round((xmm - OX) / G)), int(round((ymm - OY) / G))
LAYERS = [pcbnew.F_Cu, pcbnew.B_Cu]
base = np.zeros((2, NY, NX), np.int16)      # fixed copper: pads, stubs, plane fan-out, holes, edge
soft = np.zeros((2, NY, NX), np.int16)      # rippable routed copper
padany = np.zeros((NY, NX), np.uint8)
keepmask = np.zeros((2, NY, NX), np.uint8)
viabase = np.zeros((NY, NX), np.uint8); viasoft = np.zeros((NY, NX), np.uint8)
OBST = 32000
codes = {}; names = {}
def code(name):
    if name not in codes: codes[name] = len(codes) + 1; names[codes[name]] = name
    return codes[name]
def fill(arr, pts, val): cv2.fillPoly(arr, [np.round(pts * 16).astype(np.int32)], int(val), shift=4)
def outline_pts(o): return np.array([[(o.CPoint(i).x / 1e6 - OX) / G, (o.CPoint(i).y / 1e6 - OY) / G] for i in range(o.PointCount())])
def poly_pts(pad, layer):
    ps = pcbnew.SHAPE_POLY_SET(); pad.TransformShapeToPolygon(ps, layer, 0, 2000, pcbnew.ERROR_OUTSIDE); return outline_pts(ps.Outline(0))
for fp in board.GetFootprints():
    for z in fp.Zones():
        if z.GetIsRuleArea() and (z.GetDoNotAllowTracks() or z.GetDoNotAllowVias()):
            pts = outline_pts(z.Outline().Outline(0))
            for l, L in enumerate(LAYERS):
                if z.IsOnLayer(L): fill(keepmask[l], pts, 1)
class Pad: pass
pads = []; bynet = {}
for fp in board.GetFootprints():
    for p in fp.Pads():
        q = Pad(); q.ref = fp.GetReference(); q.num = p.GetNumber(); q.net = p.GetNetname(); q.tht = p.HasHole()
        q.x, q.y = p.GetPosition().x / 1e6, p.GetPosition().y / 1e6; q.cx, q.cy = cell(q.x, q.y)
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            r = int(math.ceil((p.GetDrillSize().x / 2e6 + 0.1) / G))
            for l in (0, 1): cv2.circle(base[l], (q.cx, q.cy), r, OBST, -1)
            cv2.circle(padany, (q.cx, q.cy), r, 1, -1); continue
        q.layers = [i for i, L in enumerate(LAYERS) if p.IsOnLayer(L)]
        bb = p.GetBoundingBox(); q.sx, q.sy = bb.GetWidth() / 1e6, bb.GetHeight() / 1e6; q.stub = None; q.npads = fp.GetPadCount()
        q.poly = {l: poly_pts(p, LAYERS[l]) for l in q.layers}
        q.code = code(q.net) if q.net else OBST
        for l in q.layers: fill(base[l], q.poly[l], q.code); fill(padany, q.poly[l], 1)
        pads.append(q); bynet.setdefault(q.net, []).append(q)
e = int(round(0.3 / G))
for l in (0, 1):
    base[l][:e, :] = OBST; base[l][-e:, :] = OBST; base[l][:, :e] = OBST; base[l][:, -e:] = OBST
def disk(rmm):
    r = rmm / G; n = int(math.ceil(r)); y, x = np.ogrid[-n:n + 1, -n:n + 1]; return (x * x + y * y <= r * r).astype(np.uint8)
def dil(mask, rmm): return cv2.dilate(mask, disk(rmm))
LOCKED = {}
NETKEEP = {n: [MCUBOX] for n in ("+12V", "+5V", "VBUS", "/+5V_BUCK")}
def blocked(c, w, clr, net=None, hard=False):
    out = np.empty((2, NY, NX), np.uint8)
    for l in (0, 1):
        f = (base[l] != 0) & (base[l] != c)
        if not hard: f |= (soft[l] != 0) & (soft[l] != c)
        else:
            for ln in LOCKED:
                if codes[ln] != c: f |= (soft[l] == codes[ln])
        out[l] = dil(f.astype(np.uint8), w / 2 + clr + MARG) | dil(keepmask[l], w / 2 + MARG)
        for (x0, y0, x1, y1) in NETKEEP.get(net, []):
            out[l][int(y0 / G):int(y1 / G) + 1, int(x0 / G):int(x1 / G) + 1] = 1
    return out
def rect(r): return slice(int(r[1] / G), int(r[3] / G) + 1), slice(int(r[0] / G), int(r[2] / G) + 1)
def viamask(c, vd, clr, region=None, forbid=None, hard=False, net=None):
    f = ((base[0] != 0) & (base[0] != c)) | ((base[1] != 0) & (base[1] != c))
    vc = viabase.copy()
    if not hard: f |= ((soft[0] != 0) & (soft[0] != c)) | ((soft[1] != 0) & (soft[1] != c)); vc |= viasoft
    else:
        for ln in LOCKED:
            if codes[ln] != c: f |= (soft[0] == codes[ln]) | (soft[1] == codes[ln])
    bad = dil(f.astype(np.uint8), vd / 2 + clr + MARG) | dil(padany, vd / 2 + 0.12) | dil(vc, vd / 2 + 0.45) | dil(keepmask[0] | keepmask[1], vd / 2 + MARG)
    ok = (bad == 0).astype(np.uint8)
    if region is not None:
        m = np.zeros_like(ok); m[rect(region)] = 1; ok &= m
    if forbid is not None: ok[rect(forbid)] = 0
    for r in NETKEEP.get(net, []): ok[rect(r)] = 0
    return ok
GEO = {}            # net -> list of items: ("seg", layer, w, cellpts) / ("via", x, y, d, drill) ; fixed flag
def geo(net): return GEO.setdefault(net, [])
lcost = (ctypes.c_int * 2)(100, 100)
outbuf = (ctypes.c_int * (3 * 200000))()
def astar(blk, vok, tgt, srcs, viacost=500, maxexp=30_000_000):
    if not (tgt[0] | tgt[1]).any(): return None
    src = (ctypes.c_int * (3 * len(srcs)))(*[v for s in srcs for v in s])
    blk = np.ascontiguousarray(blk); vok = np.ascontiguousarray(vok); tgt = np.ascontiguousarray(tgt)
    hm = np.ascontiguousarray((cv2.distanceTransform(1 - (tgt[0] | tgt[1]), cv2.DIST_L2, 5) * 9.7).astype(np.int32))
    n = lib.rt_route(blk.ctypes.data, vok.ctypes.data, tgt.ctypes.data, len(srcs), src, hm.ctypes.data, viacost, lcost, outbuf, 200000, maxexp)
    if n <= 0: return None
    return [(outbuf[3 * i], outbuf[3 * i + 1], outbuf[3 * i + 2]) for i in range(n)][::-1]
def paint(item, c, grid, vgrid):
    if item[0] == "seg":
        _, l, w, pts = item; cv2.polylines(grid[l], [np.array(pts, np.int32)], False, int(c), int(math.ceil(w / G)) + 1)
    else:
        _, x, y, d, drill = item
        for l in (0, 1): cv2.circle(grid[l], (x, y), int(math.ceil(d / 2 / G)), int(c), -1)
        cv2.circle(vgrid, (x, y), 1, 1, -1)
def commit(net, path, w, vd, vdrill, tree=None, fixed=False):
    c = codes[net]; grid, vgrid = (base, viabase) if fixed else (soft, viasoft)
    runs = []; cur = [path[0]]
    for a, b in zip(path, path[1:]):
        if a[2] != b[2]:
            runs.append(cur); cur = [b]; it = ("via", a[0], a[1], vd, vdrill, fixed); geo(net).append(it); paint(it[:5], c, grid, vgrid)
            if tree is not None: tree[:, a[1], a[0]] = 1
        else: cur.append(b)
    runs.append(cur)
    for r in runs:
        if len(r) < 2: continue
        pts = [r[0]]
        for i in range(1, len(r) - 1):
            if (r[i][0] - r[i - 1][0], r[i][1] - r[i - 1][1]) != (r[i + 1][0] - r[i][0], r[i + 1][1] - r[i][1]): pts.append(r[i])
        pts.append(r[-1]); l = r[0][2]; cp = [[p[0], p[1]] for p in pts]
        it = ("seg", l, w, cp, None, fixed); geo(net).append(it); paint(it[:4], c, grid, vgrid)
        if tree is not None: cv2.polylines(tree[l], [np.array(cp, np.int32)], False, 1, 1)
def rip(net):
    GEO[net] = [it for it in GEO.get(net, []) if it[5]]
def repaint_soft():
    soft[:] = 0; viasoft[:] = 0
    for net, items in GEO.items():
        for it in items:
            if not it[5]: paint(it[:5] if it[0] == "via" else it[:4], codes[net], soft, viasoft)
def padtree(tree, p):
    if p.stub:
        cv2.line(tree[p.stub[2]], (p.stub[3], p.stub[4]), (p.stub[0], p.stub[1]), 1, 1)
        if p.stubonly: return
    for l in p.layers:
        tmp = np.zeros((NY, NX), np.uint8); fill(tmp, p.poly[l], 1); tmp = cv2.erode(tmp, np.ones((3, 3), np.uint8))
        tree[l] |= tmp; tree[l][p.cy, p.cx] = 1
def netclass(net): return board.FindNet(net).GetNetClassName()
OPTS = {
 "Default": ([(0.2, 0.2), (0.2, 0.15)], 0.6, 0.3), "USB_90R": ([(0.2, 0.2), (0.2, 0.15)], 0.6, 0.3),
 "GND": ([(0.3, 0.2), (0.25, 0.15), (0.2, 0.15)], 0.6, 0.3), "Power_3V3": ([(0.4, 0.2), (0.3, 0.2), (0.3, 0.15)], 0.6, 0.3),
 "Power": ([(0.8, 0.2), (0.5, 0.2), (0.4, 0.2)], 0.8, 0.4), "LTE_PWR": ([(1.0, 0.2), (0.8, 0.2), (0.5, 0.2), (0.4, 0.2)], 0.8, 0.4)}
THIN = [(0.3, 0.2), (0.25, 0.2)]
def opts_for(net, p):
    if netclass(net) in ("Power", "LTE_PWR") and p.ref[0] == "R": return THIN
    return OPTS[netclass(net)][0]
PLANENETS = ("GND", "+3V3")
PLANE = {"GND": {}, "+3V3": dict(forbid=(ISLAND[0] - 0.8, ISLAND[1] - 0.8, ISLAND[2] + 0.8, BH)), "VBAT_LTE": dict(region=(ISLAND[0] + 0.8, ISLAND[1] + 0.8, ISLAND[2] - 0.8, ISLAND[3] - 0.8))}
FAIL = []
t0 = time.time()
# ---------------- escape stubs (fixed)
cent = {}
for p in pads: cent.setdefault(p.ref, []).append((p.x, p.y))
cent = {r: (sum(x for x, y in v) / len(v), sum(y for x, y in v) / len(v)) for r, v in cent.items()}
nstub = 0
for p in pads:
    p.stubonly = False
    if p.tht or p.npads <= 2 or not p.net or p.net.startswith("unconnected") or len(bynet[p.net]) < 2 or abs(p.sx - p.sy) < 0.05: continue
    inkeep = bool(keepmask[p.layers[0], p.cy, p.cx])
    if p.net in PLANENETS and p.ref == "U1": continue
    cx, cy = cent[p.ref]
    if p.sx > p.sy: d = (1 if p.x > cx else -1, 0); half = p.sx / 2; short = p.sy
    else: d = (0, 1 if p.y > cy else -1); half = p.sy / 2; short = p.sx
    w = min(OPTS[netclass(p.net)][0][-1][0], max(0.2, round(short - 0.05, 2)))
    n0 = int(round((half - 0.05) / G)) if inkeep else 0
    n = int(round((half + (0.75 if inkeep else 0.6)) / G)); l = p.layers[0]
    if not inkeep:
        blk = blocked(codes[p.net], w, 0.15)
        if any(blk[l, p.cy + d[1] * i, p.cx + d[0] * i] for i in range(int(half / G) + 2, n + 1)): continue
    path = [(p.cx + d[0] * i, p.cy + d[1] * i, l) for i in range(n0, n + 1)]
    commit(p.net, path, w, 0.6, 0.3, fixed=True)
    p.stub = (path[-1][0], path[-1][1], l, path[0][0], path[0][1]); p.stubonly = inkeep; nstub += 1
print("stubs", nstub, flush=True)
def src_of(p): return [p.stub[:3]] if p.stub else [(p.cx, p.cy, l) for l in p.layers]
# ---------------- plane fan-out (fixed)
def fanout(net, only=None):
    c = codes[net]; opts, vd, vdrill = OPTS[netclass(net)]
    tree = np.zeros((2, NY, NX), np.uint8)
    todo = [p for p in bynet[net] if not p.tht and (only is None or (p.ref, p.num) in only)]
    todo.sort(key=lambda p: (p.ref == "U1", p.ref, p.num))
    for p in todo:
        ok = False
        for w, clr in opts:
            blk = blocked(c, w, clr, net); vok = viamask(c, vd, clr, **PLANE[net])
            tgt = np.zeros((2, NY, NX), np.uint8); l = p.layers[0]
            tgt[l] = vok & (blk[0] == 0) & (blk[1] == 0) | tree[l]
            path = astar(blk, np.zeros((NY, NX), np.uint8), tgt, src_of(p), maxexp=3_000_000)
            if path:
                ex, ey, el = path[-1]
                if not tree[el, ey, ex]: path = path + [(ex, ey, 1 - el)]
                commit(net, path, w, vd, vdrill, tree, fixed=True); ok = True; break
        if ok: padtree(tree, p)
        else: FAIL.append((net, p.ref, p.num, "fanout"))
fanout("GND"); fanout("+3V3"); fanout("VBAT_LTE", only={("L2", "2"), ("C10", "1"), ("C11", "1")})
print("fanout done, fails", len(FAIL), round(time.time() - t0), flush=True)
# ---------------- signal routing with rip-up
def route_net(net, hard=False):
    """returns list of failed pads"""
    c = codes[net]; _, vd, vdrill = OPTS[netclass(net)]
    ps = [p for p in bynet[net] if not (net == "VBAT_LTE" and p.tht)]
    if len(ps) < 2: return []
    tree = np.zeros((2, NY, NX), np.uint8); padtree(tree, ps[0]); done = [ps[0]]; rest = ps[1:]; bad = []
    while rest:
        rest.sort(key=lambda p: min(math.hypot(p.x - q.x, p.y - q.y) for q in done)); p = rest.pop(0)
        s = src_of(p)
        if any(tree[l, y, x] for x, y, l in s) or any(tree[l, p.cy, p.cx] for l in p.layers): padtree(tree, p); done.append(p); continue
        ok = False
        for w, clr in opts_for(net, p):
            blk = blocked(c, w, clr, net, hard); vok = viamask(c, vd, clr, hard=hard, net=net)
            path = astar(blk, vok, tree, s)
            if path: commit(net, path, w, vd, vdrill, tree); ok = True; break
        if not ok: bad.append(p)
        padtree(tree, p); done.append(p)
    return bad
def conflicts(net):
    c = codes[net]; hit = set()
    for l in (0, 1):
        m = dil((soft[l] == c).astype(np.uint8), 0.2 + MARG + 0.05)
        hit |= set(np.unique(soft[l][(m == 1) & (soft[l] != c) & (soft[l] != 0)]).tolist())
    vm = np.zeros((NY, NX), np.uint8)
    for it in GEO.get(net, []):
        if it[0] == "via" and not it[5]: cv2.circle(vm, (it[1], it[2]), int(math.ceil((it[3] / 2 + 0.2 + MARG + 0.05) / G)), 1, -1)
    for l in (0, 1): hit |= set(np.unique(soft[l][(vm == 1) & (soft[l] != c) & (soft[l] != 0)]).tolist())
    return [names[h] for h in hit]
def span(net):
    ps = bynet[net]; return max(p.x for p in ps) - min(p.x for p in ps) + max(p.y for p in ps) - min(p.y for p in ps)
ORDER_FIRST = ["/LSE_IN", "/LSE_OUT", "/VLXSMPS", "/VDD11", "/VDDA", "/SW_5V", "/SW_LTE", "Net-(U4-SW)", "/BST_5V", "/BST_LTE", "/FB_5V", "/FB_LTE", "/FB_3V3", "/USB_DP", "/USB_DM"]
normal = [n for n in bynet if n and n not in PLANENETS and len(bynet[n]) > 1]
rest = [n for n in normal if n not in ORDER_FIRST]
ismcu = lambda n: any(p.ref == "U1" for p in bynet[n])
prio = {"LTE_PWR": 1, "Power": 1, "Power_3V3": 1}
rest.sort(key=lambda n: (0 if (ismcu(n) and netclass(n) == "Default") else prio.get(netclass(n), 2), span(n)))
queue = [n for n in ORDER_FIRST if n in bynet] + rest
ripcount = {}; nrip = 0; LOCK = set(ORDER_FIRST[:13])
while queue:
    net = queue.pop(0)
    bad = route_net(net)
    if not bad: continue
    for ln in [k for k, v in LOCKED.items() if v <= nrip]: del LOCKED[ln]
    if ripcount.get(net, 0) >= 5 or nrip >= 45:
        for p in bad: FAIL.append((net, p.ref, p.num, "route"))
        continue
    ripcount[net] = ripcount.get(net, 0) + 1; nrip += 1
    rip(net); repaint_soft()
    bad = route_net(net, hard=True)
    if bad:
        for p in bad: FAIL.append((net, p.ref, p.num, "route-hard"))
    victims = [v for v in conflicts(net) if v not in LOCKED]
    LOCKED[net] = nrip + 8
    for v in victims: rip(v)
    repaint_soft()
    queue = victims + [q for q in queue if q not in victims]
    print(f"rip {nrip}: {net} -> {victims}  queue {len(queue)}  t={round(time.time() - t0)}", flush=True)
# ---------------- output
SEGS = []; VIAS = []
for net, items in GEO.items():
    for it in items:
        if it[0] == "seg": SEGS.append(dict(net=net, layer=it[1], w=it[2], pts=[[x * G + OX, y * G + OY] for x, y in it[3]]))
        else: VIAS.append(dict(net=net, x=it[1] * G + OX, y=it[2] * G + OY, d=it[3], drill=it[4]))
print("routed", len(SEGS), "tracks", len(VIAS), "vias", "fail", len(FAIL), "rips", nrip, round(time.time() - t0))
for f in FAIL: print("FAIL", f)
json.dump(dict(segs=SEGS, vias=VIAS, fail=FAIL, island=ISLAND), open(OUT, "w"))
