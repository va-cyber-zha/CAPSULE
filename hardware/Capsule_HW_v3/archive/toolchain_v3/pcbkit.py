# Capsule HW v3 layout toolkit: pcbnew placement helpers + own grid router (router.c) + DRC summary.
import pcbnew, numpy as np, cv2, ctypes, json, subprocess, math, os, sys, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import parse, find_block
mm = pcbnew.FromMM; MM = pcbnew.ToMM
G = 0.05
F, B, IN1, IN2 = pcbnew.F_Cu, pcbnew.B_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu
LIBD = '/usr/share/kicad/footprints'; CAPS = '/home/claude/work/out/Capsule_HW_v3/lib/Capsule.pretty'
NONET = 1 << 20
_r = ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'router.so'))
_r.route.restype = ctypes.c_int
_r.route.argtypes = [ctypes.c_void_p] * 7 + [ctypes.c_int] * 4 + [ctypes.c_void_p] + [ctypes.c_int] * 4 + [ctypes.c_void_p, ctypes.c_int]

def q(s): return s[1:-1] if isinstance(s, str) and s.startswith('"') else s
def get(l, k): return [x for x in l if isinstance(x, list) and x and x[0] == k]

def netlist(sch):
    out = '/tmp/_pk_%d.net' % os.getpid()
    subprocess.run(['kicad-cli', 'sch', 'export', 'netlist', '--format', 'kicadsexpr', '-o', out, sch], capture_output=True)
    d = parse(open(out).read()); comps = {}
    for c in get(get(d, 'components')[0], 'comp'):
        ref = q(get(c, 'ref')[0][1]); ts = get(c, 'tstamps'); sp = get(c, 'sheetpath'); fp = get(c, 'footprint')
        props = {q(p[1][1]) for p in get(c, 'property')}
        fields = {q(get(f, 'name')[0][1]): (q(f[2]) if len(f) > 2 else "") for f in get(get(c, 'fields')[0], 'field')} if get(c, 'fields') else {}
        comps[ref] = dict(value=q(get(c, 'value')[0][1]), fp=q(fp[0][1]) if fp else "", tstamp=q(ts[0][1]),
                          sheetpath=q(get(sp[0], 'tstamps')[0][1]) if sp else "/", fields=fields, dnp=('dnp' in props))
    nets = {q(get(n, 'name')[0][1]): [(q(get(x, 'ref')[0][1]), q(get(x, 'pin')[0][1])) for x in get(get(d, 'nets')[0], 'net')[0:0] or get(n, 'node')] for n in get(get(d, 'nets')[0], 'net')}
    return comps, nets

def strip_base(src, dst):
    t = open(src).read(); out = ['(kicad_pcb']; pos = len('(kicad_pcb')
    while True:
        j = t.find('(', pos)
        if j < 0: break
        blk = find_block(t, j); name = re.match(r'\((\w+)', blk).group(1)
        if name in ('version', 'generator', 'generator_version', 'general', 'paper', 'layers', 'setup', 'embedded_fonts'): out.append(blk)
        pos = j + len(blk)
    open(dst, 'w').write("\n".join(out) + "\n)\n")

_disks = {}
def disk(r):
    n = max(0, int(math.ceil(r / G - 1e-6)))
    if n not in _disks:
        yy, xx = np.mgrid[-n:n + 1, -n:n + 1]; _disks[n] = ((xx * xx + yy * yy) <= (n + 0.5) ** 2).astype(np.uint8)   # exact disk: no diagonal leaks
    return _disks[n]

class PCB:
    def __init__(s, board, W, H, ox=100.0, oy=100.0, comps=None, nets=None):
        s.b = board; s.W = W; s.H = H; s.ox = ox; s.oy = oy; s.comps = comps or {}; s.nets = nets or {}
        s.fp = {f.GetReference(): f for f in board.GetFootprints()}; s.NET = {}
        s.gw = int(round(W / G)) + 1; s.gh = int(round(H / G)) + 1; s.outline_pts = None; s.fail = []; s.log = []
        s.refresh_nets()
    @classmethod
    def new(cls, sch, base, W, H, ox=100.0, oy=100.0):
        import shutil
        comps, nets = netlist(sch); stem = os.path.basename(sch)[:-10]; tmp = f'/tmp/{stem}_base'
        shutil.copy(base, tmp + '.kicad_pcb'); shutil.copy(sch[:-10] + '.kicad_pro', tmp + '.kicad_pro'); b = pcbnew.LoadBoard(tmp + '.kicad_pcb')
        for name in nets: b.Add(pcbnew.NETINFO_ITEM(b, name))
        s = cls(b, W, H, ox, oy, comps, nets); s.PIN = {(r, p): n for n, nodes in nets.items() for r, p in nodes}; return s
    def refresh_nets(s):
        s.NET = {str(k): v for k, v in s.b.GetNetsByName().items() if str(k)}
        s.nid = {n: i + 1 for i, n in enumerate(sorted(s.NET))}
    def net(s, name):
        if name in s.NET: return name
        if "/" + name in s.NET: return "/" + name
        raise KeyError(name)
    def V(s, x, y): return pcbnew.VECTOR2I(mm(s.ox + x), mm(s.oy + y))
    # ---------- footprints
    def load(s, ref):
        c = s.comps[ref]; lib, name = c['fp'].split(':'); path = CAPS if lib == 'Capsule' else f'{LIBD}/{lib}.pretty'
        fp = pcbnew.FootprintLoad(path, name); assert fp, (ref, c['fp'])
        fp.SetFPID(pcbnew.LIB_ID(lib, name)); fp.SetReference(ref); fp.SetValue(c['value'])
        fp.SetPath(pcbnew.KIID_PATH(f"{c['sheetpath']}{c['tstamp']}"))
        for k, v in c['fields'].items():
            if k in ('Footprint', 'Datasheet', 'Description') or not v: continue
            f = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k); f.SetText(v); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab); fp.Add(f)
        if c['dnp']: fp.SetAttributes(fp.GetAttributes() | pcbnew.FP_DNP | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        s.b.Add(fp)
        for pad in fp.Pads():
            n = s.PIN.get((ref, pad.GetNumber()))
            if n: pad.SetNet(s.NET[n])
        return fp
    def put(s, ref, x, y, rot=0, side='F'):
        fp = s.fp.get(ref) or s.load(ref); s.fp[ref] = fp; fp.SetPosition(s.V(x, y))
        if side == 'B' and not fp.IsFlipped(): fp.Flip(fp.GetPosition(), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        fp.SetOrientationDegrees(rot); return fp
    def pad(s, ref, num):
        for p in s.fp[ref].Pads():
            if p.GetNumber() == str(num):
                v = p.GetPosition(); return round(MM(v.x) - s.ox, 4), round(MM(v.y) - s.oy, 4)
        raise KeyError((ref, num))
    def hole(s, ref, x, y, kind="MountingHole_2.2mm_M2", val="M2"):
        fp = pcbnew.FootprintLoad(f'{LIBD}/MountingHole.pretty', kind); fp.SetFPID(pcbnew.LIB_ID("MountingHole", kind))
        fp.SetReference(ref); fp.SetValue(val); fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
        fp.Reference().SetVisible(False); s.b.Add(fp); fp.SetPosition(s.V(x, y)); s.fp[ref] = fp; return fp
    def fiducial(s, ref, x, y):
        k = "Fiducial_1mm_Mask2mm"; fp = pcbnew.FootprintLoad(f'{LIBD}/Fiducial.pretty', k); fp.SetFPID(pcbnew.LIB_ID("Fiducial", k))
        fp.SetReference(ref); fp.SetValue("FID"); fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM); fp.Reference().SetVisible(False)
        s.b.Add(fp); fp.SetPosition(s.V(x, y)); s.fp[ref] = fp
    # ---------- graphics
    def _seg(s, a, b, layer, w=0.1):
        g = pcbnew.PCB_SHAPE(s.b); g.SetShape(pcbnew.SHAPE_T_SEGMENT); g.SetStart(s.V(*a)); g.SetEnd(s.V(*b)); g.SetLayer(layer); g.SetWidth(mm(w)); s.b.Add(g); return g
    def outline(s, pts=None, r=1.0):
        W, H = s.W, s.H
        if pts is None:
            s.outline_pts = [(0, 0), (W, 0), (W, H), (0, H)]
            for a, b in [((r, 0), (W - r, 0)), ((W, r), (W, H - r)), ((W - r, H), (r, H)), ((0, H - r), (0, r))]: s._seg(a, b, pcbnew.Edge_Cuts)
            for c, st in [((r, r), (0, r)), ((W - r, r), (W - r, 0)), ((W - r, H - r), (W, H - r)), ((r, H - r), (r, H))]:
                g = pcbnew.PCB_SHAPE(s.b); g.SetShape(pcbnew.SHAPE_T_ARC); g.SetCenter(s.V(*c)); g.SetStart(s.V(*st)); g.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(90, pcbnew.DEGREES_T)); g.SetLayer(pcbnew.Edge_Cuts); g.SetWidth(mm(0.1)); s.b.Add(g)
        else:
            s.outline_pts = pts
            for a, b in zip(pts, pts[1:] + pts[:1]): s._seg(a, b, pcbnew.Edge_Cuts)
    def slot(s, pts):
        for a, b in zip(pts, pts[1:] + pts[:1]): s._seg(a, b, pcbnew.Edge_Cuts)
        s.slots = getattr(s, 'slots', []) + [pts]
    def text(s, txt, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0, thick=None, just=None):
        t = pcbnew.PCB_TEXT(s.b); t.SetText(txt); t.SetPosition(s.V(x, y)); t.SetLayer(layer); t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
        t.SetTextThickness(mm(thick or max(0.15, size * 0.15))); t.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T))
        if layer in (pcbnew.B_SilkS, pcbnew.B_Fab, B): t.SetMirrored(True)
        if just == 'L': t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
        s.b.Add(t); s._txt = getattr(s, '_txt', []) + [(layer, x, y, size * 0.9 * len(txt) + 0.3, size + 0.3, rot, just)]; return t
    def rect(s, x0, y0, x1, y1, layer=pcbnew.Dwgs_User, w=0.15):
        for a, b in [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]: s._seg(a, b, layer, w)
    # ---------- copper primitives
    def track(s, name, pts, w=0.25, layer=F):
        name = s.net(name)
        if getattr(s, 'defer', False):
            li = 0 if layer == F else 1; s.rt.setdefault(name, []).append(('t', li, [tuple(q_) for q_ in pts], w)); s._rtrack(s.nid[name], li, pts, w); return
        for a, b in zip(pts, pts[1:]):
            if abs(a[0] - b[0]) < 1e-6 and abs(a[1] - b[1]) < 1e-6: continue
            t = pcbnew.PCB_TRACK(s.b); t.SetStart(s.V(*a)); t.SetEnd(s.V(*b)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(s.NET[name]); s.b.Add(t)
        if hasattr(s, 'own'):
            s._rtrack(s.nid[name], 0 if layer == F else 1, pts, w)
    def _rtrack(s, nid, li, pts, w):
        p = np.array([[[x / G, y / G]] for x, y in pts]).round().astype(np.int32)
        cv2.polylines(s.own[li], [p], False, int(nid), max(1, int(round(w / G))))
        for x, y in (pts[0], pts[-1]): cv2.circle(s.own[li], (int(round(x / G)), int(round(y / G))), max(1, int(w / G / 2)), int(nid), -1)
    dirc = (100, 110, 110, 100); viacost = 400; hinc = 12
    def setfat(s, names):
        s.fat = {s.nid[s.net(n)] for n in names if n in s.NET or '/' + n in s.NET}; s.fatv = np.array(sorted(s.fat), np.int32)
    def begin(s, halo=0.45):
        s.rt = {}; s.defer = True; s.base = (s.own.copy(), s.hole.copy(), s.link.copy()); s.rips = collections.Counter()
        pads = np.zeros((2, s.gh, s.gw), np.uint8)
        for fp in s.b.GetFootprints():
            for pad in fp.Pads():
                for li, layer in ((0, F), (1, B)):
                    if pad.IsOnLayer(layer) and pad.GetNetname(): cv2.fillPoly(pads[li], s._cells(pad.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE)), 1)
        s.hist = np.zeros((2, s.gh, s.gw), np.uint16)
        s.halo = np.stack([(cv2.dilate(pads[li], disk(halo)) & (1 - pads[li])).astype(np.uint16) * 25 for li in (0, 1)])
    def rip(s, names):
        names = [n for n in names if n in s.rt]
        if not names: return
        for n in names: s.rt.pop(n); s.rips[n] += 1
        s.own[:] = s.base[0]; s.hole[:] = s.base[1]; s.link[:] = s.base[2]
        for n, items in s.rt.items():
            nid = s.nid[n]
            for it in items:
                if it[0] == 't': s._rtrack(nid, it[1], it[2], it[3])
                else: s._rvia(nid, it[1], it[2], it[3], it[4])
    def commit(s):
        s.defer = False; rt = s.rt; s.rt = {}
        for n, items in rt.items():
            for it in items:
                if it[0] == 't': s.track(n, it[2], it[3], F if it[1] == 0 else B)
                else: s.via(n, it[1], it[2], it[3], it[4])
    def _victims(s, name, w, c, vd, pads=None):
        """Cheapest way through for a blocked net when routed (rippable) copper only costs a penalty: returns the nets in the way."""
        nid = s.nid[name]; pads = pads or [p for fp in s.b.GetFootprints() for p in fp.Pads() if p.GetNetname() == name]
        win = s._win(pads, 30.0); y0, y1, x0, x1 = win; cur = (s.own, s.hole)
        s.own, s.hole = s.base[0], s.base[1]; blk = s._obst(nid, c + w / 2, win); viaok = s._viaok(nid, max(c, 0.15), vd, win); s.own, s.hole = cur
        o = s.own[:, y0:y1, x0:x1]; soft = (o != s.base[0][:, y0:y1, x0:x1]) & (o != nid) & (o != 0)
        lut = np.zeros(max(s.nid.values()) + 2, np.uint16); inv = {v: k for k, v in s.nid.items()}
        for n in s.rt: lut[s.nid[n]] = min(60000, 150 * (1 + max(0, s.rips[n])) ** 2)
        pen = np.stack([cv2.dilate((lut[np.clip(o[li], 0, len(lut) - 1)] * soft[li]).astype(np.uint16), disk(c + w / 2)) for li in (0, 1)])
        pen = np.minimum(pen.astype(np.uint32) + s.hist[:, y0:y1, x0:x1] + s.halo[:, y0:y1, x0:x1], 65000).astype(np.uint16)
        ownf = (o == nid).astype(np.uint8); link = (s.link[y0:y1, x0:x1] == nid).astype(np.uint8)
        pm = [s._padmask(p, win) for p in pads]; tree = pm[0].copy(); rem = set(range(1, len(pads))); vic = set(); k = disk(c + w / 2); kv = disk(vd / 2 + max(c, 0.15) + 0.1)
        while rem:
            dst = np.zeros_like(tree)
            for i in rem: dst |= pm[i]
            cells = s._dijk(blk, viaok, tree, dst, ownf, link, s.viacost, s.dirc, pen)
            if cells is None:
                free = [((blk[li] == 0) | (ownf[li] > 0)).astype(np.uint8) for li in (0, 1)]; info = []
                for p_, m_ in zip(pads, pm):
                    r_ = []
                    for li in (0, 1):
                        if not m_[li].any(): r_.append('-'); continue
                        nlab, lab = cv2.connectedComponents(free[li], connectivity=8); ys, xs = np.where(m_[li] > 0); r_.append(int((lab == lab[ys[0], xs[0]]).sum()))
                    info.append((p_.GetParentFootprint().GetReference() + '.' + p_.GetNumber(), r_))
                s.hardinfo = info; return None
            m = np.zeros(tree.shape, np.uint8); mv = np.zeros(tree.shape[1:], np.uint8)
            for a, b in zip(cells, cells[1:]):
                if a[0] != b[0]: mv[a[1], a[2]] = 1
            for cc in cells: tree[cc] = 1; m[cc] = 1
            for i in [i for i in rem if pm[i][cells[-1]]]: tree |= pm[i]; rem.discard(i)
            mv = cv2.dilate(mv, kv)
            for li in (0, 1):
                hit = (cv2.dilate(m[li], k) | mv).astype(bool) & soft[li]; vic |= {inv[v] for v in np.unique(o[li][hit]).tolist() if v in inv}
                hh = cv2.dilate(hit.astype(np.uint8), disk(0.3)).astype(bool); hv = s.hist[li, y0:y1, x0:x1]; hv[hh] = np.minimum(hv[hh].astype(np.uint32) + s.hinc, 20000).astype(np.uint16)
        return vic
    def encl(s, name, r=0.2):
        nid = s.nid[name]; win = (0, s.gh, 0, s.gw); blk = s._obst(nid, r, win); own = (s.own == nid); out = []
        labs = [cv2.connectedComponents(((blk[li] == 0) | own[li]).astype(np.uint8), connectivity=8)[1] for li in (0, 1)]; ys, xs = np.where(s.link == nid)
        for fp in s.b.GetFootprints():
            for q in fp.Pads():
                if q.GetNetname() != name: continue
                v = q.GetPosition(); cx, cy = int(round((MM(v.x) - s.ox) / G)), int(round((MM(v.y) - s.oy) / G)); r_ = []
                for li, L_ in ((0, F), (1, B)):
                    if q.IsOnLayer(L_):
                        lab = labs[li][cy, cx]; r_.append(int((labs[li] == lab).sum()))
                        for y, x in zip(ys, xs):
                            if labs[li][y, x] == lab: r_.append('via->' + str(int((labs[1 - li] == labs[1 - li][y, x]).sum()))); break
                out.append((fp.GetReference() + '.' + q.GetNumber(), r_))
        return out
    def rrr(s, nets, widths=None, default=((0.15, 0.125),), maxtry=20, vd=0.6, verbose=True, maxit=1500):
        """Rip-up and re-route: a blocked net finds the cheapest way through already-routed copper, those nets are ripped and queued again."""
        widths = widths or {}; q = collections.deque(nets); tries = collections.Counter(); bad = []; it = 0
        def attempt(n):
            for w, c in widths.get(n.lstrip('/'), default):
                if s.route(n, w, c, quiet=True, margins=(10, 45), dirc=s.dirc, viacost=s.viacost): return True
                s.fail = [f for f in s.fail if f != n]
                if n in s.rt: s.rip([n]); s.rips[n] -= 1
            return False
        while q and it < maxit:
            n = q.popleft(); it += 1
            if attempt(n): continue
            tries[n] += 1
            if tries[n] == 1 and getattr(s, 'show', False): print('FAIL', n, s.encl(n), flush=True)
            if tries[n] > maxtry: bad.append(n); continue
            w, c = widths.get(n.lstrip('/'), default)[-1]; vic = s._victims(n, w, c, vd)
            if vic is None: bad.append(n); print('  HARD-BLOCKED', n, s.hardinfo); continue
            if verbose: print('  rip', it, len(q), n, '<-', sorted(vic), flush=True)
            else: print(f'{it}:{len(q)}', end=' ', flush=True)
            s.rip(vic)
            if attempt(n): q.extend(sorted(vic))
            else: q.extend(sorted(vic)); q.append(n)
        s.tries = tries
        return bad + list(q)
    def via(s, name, x, y, d=0.6, drill=0.3):
        name = s.net(name)
        if getattr(s, 'defer', False):
            s.rt.setdefault(name, []).append(('v', x, y, d, drill)); s._rvia(s.nid[name], x, y, d, drill); return
        v = pcbnew.PCB_VIA(s.b); v.SetPosition(s.V(x, y)); v.SetViaType(pcbnew.VIATYPE_THROUGH); v.SetLayerPair(F, B); v.SetDrill(mm(drill))
        try: v.SetWidth(F, mm(d))
        except TypeError: v.SetWidth(mm(d))
        v.SetNet(s.NET[name]); s.b.Add(v)
        if hasattr(s, 'own'): s._rvia(s.nid[name], x, y, d, drill)
    def _rvia(s, nid, x, y, d, drill):
        c = (int(round(x / G)), int(round(y / G)))
        for li in (0, 1): cv2.circle(s.own[li], c, int(round(d / 2 / G)), int(nid), -1)
        cv2.circle(s.hole, c, int(math.ceil((drill / 2 + 0.25 + 0.15) / G)), 1, -1); cv2.circle(s.link, c, max(1, int(drill / 2 / G)), int(nid), -1)
    def zone(s, name, layer, pts=None, prio=0, zname="", solid=False, cl=0.25, minw=0.25, inset=0.0):
        z = pcbnew.ZONE(s.b); z.SetLayer(layer); z.SetNet(s.NET[s.net(name)]); z.SetAssignedPriority(prio); o = z.Outline(); o.NewOutline()
        pts = pts or [(inset, inset), (s.W - inset, inset), (s.W - inset, s.H - inset), (inset, s.H - inset)]
        for x, y in pts: o.Append(mm(s.ox + x), mm(s.oy + y))
        z.SetMinThickness(mm(minw)); z.SetLocalClearance(mm(cl)); z.SetZoneName(zname)
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.4))
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); s.b.Add(z); z._pts = pts
        if hasattr(s, 'own') and layer in (F, B) and not zname.startswith('pour'):
            tmp = np.zeros((s.gh, s.gw), np.uint8); cv2.fillPoly(tmp, [np.array([[x / G, y / G] for x, y in pts]).round().astype(np.int32)], 1); o = s.own[0 if layer == F else 1]; o[(tmp == 1) & (o == 0)] = int(s.nid[s.net(name)])
        return z
    def keepout(s, layers, pts, name="keepout", tracks=True, vias=True, pour=True):
        z = pcbnew.ZONE(s.b); z.SetIsRuleArea(True); ls = pcbnew.LSET()
        for l in layers: ls.AddLayer(l)
        z.SetLayerSet(ls); o = z.Outline(); o.NewOutline()
        for x, y in pts: o.Append(mm(s.ox + x), mm(s.oy + y))
        z.SetDoNotAllowTracks(tracks); z.SetDoNotAllowVias(vias); z.SetDoNotAllowZoneFills(pour); z.SetDoNotAllowPads(False); z.SetDoNotAllowFootprints(False); z.SetZoneName(name); s.b.Add(z)
        s.kos = getattr(s, 'kos', []) + [(layers, pts, tracks, vias)]
    def block(s, layers, pts): s.rblocks = getattr(s, 'rblocks', []) + [(layers, pts)]
    def padsof(s, net, refs):
        net = s.net(net); return [q for r in refs for q in s.fp[r].Pads() if q.GetNetname() == net]
    def fill(s): pcbnew.ZONE_FILLER(s.b).Fill(s.b.Zones())
    def save(s): pcbnew.SaveBoard(s.out, s.b)
    # ---------- raster model
    def _cells(s, poly):
        out = []
        for k in range(poly.OutlineCount()):
            o = poly.Outline(k); out.append(np.array([[(MM(o.CPoint(i).x) - s.ox) / G, (MM(o.CPoint(i).y) - s.oy) / G] for i in range(o.PointCount())]).round().astype(np.int32))
        return out
    def rasterize(s):
        s.refresh_nets(); gh, gw = s.gh, s.gw
        s.own = np.zeros((2, gh, gw), np.int32); s.hole = np.zeros((gh, gw), np.uint8); s.smd = np.zeros((gh, gw), np.uint8); s.link = np.zeros((gh, gw), np.int32)
        hard = np.ones((gh, gw), np.uint8); cv2.fillPoly(hard, [np.array([[x / G, y / G] for x, y in s.outline_pts]).round().astype(np.int32)], 0)
        for pts in getattr(s, 'slots', []): cv2.fillPoly(hard, [np.array([[x / G, y / G] for x, y in pts]).round().astype(np.int32)], 1)
        hard[0, :] = hard[-1, :] = 1; hard[:, 0] = hard[:, -1] = 1; hard = cv2.dilate(hard, disk(0.3)); s.hard = [hard.copy(), hard.copy()]; s.novia = np.zeros((gh, gw), np.uint8)
        for layers, pts in getattr(s, 'rblocks', []):
            for l in layers: cv2.fillPoly(s.hard[0 if l == F else 1], [np.array([[x / G, y / G] for x, y in pts]).round().astype(np.int32)], 1)
        for layers, pts, tr, vi in getattr(s, 'kos', []):
            p = [np.array([[x / G, y / G] for x, y in pts]).round().astype(np.int32)]
            for l in layers:
                if l in (F, B) and tr: cv2.fillPoly(s.hard[0 if l == F else 1], p, 1)
            if vi: cv2.fillPoly(s.novia, p, 1)
        for d in s.b.GetDrawings():
            if d.GetLayer() in (F, B) and isinstance(d, pcbnew.PCB_SHAPE):
                try: cv2.fillPoly(s.own[0 if d.GetLayer() == F else 1], s._cells(d.GetPolyShape()), int(s.nid.get(d.GetNetname(), NONET)))
                except Exception: pass
        for z in s.b.Zones():
            if z.GetIsRuleArea() or z.GetFirstLayer() not in (F, B) or getattr(z, '_pour', False) or z.GetZoneName().startswith('pour'): continue
            cv2.fillPoly(s.own[0 if z.GetFirstLayer() == F else 1], s._cells(z.Outline()), int(s.nid.get(z.GetNetname(), NONET)))
        for fp in s.b.GetFootprints():
            s._rfp(fp)
            for z in fp.Zones():
                if not z.GetIsRuleArea(): continue
                cells = s._cells(z.Outline())
                for li, l in ((0, F), (1, B)):
                    if z.IsOnLayer(l) and z.GetDoNotAllowTracks(): cv2.fillPoly(s.hard[li], cells, 1)
                if z.GetDoNotAllowVias(): cv2.fillPoly(s.novia, cells, 1)
        for t in s.b.GetTracks():
            nid = s.nid.get(t.GetNetname(), NONET)
            if t.Type() == pcbnew.PCB_VIA_T:
                v = t.GetPosition(); s._rvia(nid, MM(v.x) - s.ox, MM(v.y) - s.oy, MM(t.GetWidth(F)), MM(t.GetDrill()))
            else:
                li = 0 if t.GetLayer() == F else 1; a, b = t.GetStart(), t.GetEnd()
                cv2.line(s.own[li], (int(round((MM(a.x) - s.ox) / G)), int(round((MM(a.y) - s.oy) / G))), (int(round((MM(b.x) - s.ox) / G)), int(round((MM(b.y) - s.oy) / G))), int(nid), max(1, int(round(MM(t.GetWidth()) / G))))
    def _rfp(s, fp):
        for pad in fp.Pads():
            nid = s.nid.get(pad.GetNetname(), NONET); v = pad.GetPosition(); c = (int(round((MM(v.x) - s.ox) / G)), int(round((MM(v.y) - s.oy) / G)))
            dr = MM(max(pad.GetDrillSize().x, pad.GetDrillSize().y))
            for li, layer in ((0, F), (1, B)):
                if pad.IsOnLayer(layer):
                    try: cv2.fillPoly(s.own[li], s._cells(pad.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE)), int(nid))
                    except Exception: pass
                    if dr == 0: cv2.fillPoly(s.smd, s._cells(pad.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE)), 1)
            if dr > 0:
                cv2.circle(s.hole, c, int(math.ceil((dr / 2 + 0.25 + 0.15) / G)), 1, -1)
                if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                    for li in (0, 1): cv2.circle(s.hard[li], c, int(math.ceil((dr / 2 + 0.1) / G)), 1, -1)
                elif nid != NONET: cv2.circle(s.link, c, max(1, int(dr / 2 / G)), int(nid), -1)

    PADC = 16      # cells of context around a routing window, so copper just outside it still keeps its clearance inside
    def _obst(s, nid, r, win):
        y0, y1, x0, x1 = win; P = s.PADC; Y0, Y1, X0, X1 = max(0, y0 - P), min(s.gh, y1 + P), max(0, x0 - P), min(s.gw, x1 + P)
        k = disk(r); out = np.empty((2, y1 - y0, x1 - x0), np.uint8)
        for li in (0, 1):
            o = s.own[li][Y0:Y1, X0:X1]; oth = ((o != 0) & (o != nid)).astype(np.uint8) | s.hard[li][Y0:Y1, X0:X1]
            if getattr(s, 'fat', None): oth |= cv2.dilate((np.isin(o, s.fatv) & (o != nid)).astype(np.uint8), disk(0.1))
            out[li] = cv2.dilate(oth, k)[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
        return out
    def _viaok(s, nid, c, vd, win):
        y0, y1, x0, x1 = win; P = s.PADC; Y0, Y1, X0, X1 = max(0, y0 - P), min(s.gh, y1 + P), max(0, x0 - P), min(s.gw, x1 + P)
        o0 = s.own[0][Y0:Y1, X0:X1]; o1 = s.own[1][Y0:Y1, X0:X1]
        oth = (((o0 != 0) & (o0 != nid)) | ((o1 != 0) & (o1 != nid))).astype(np.uint8) | s.hard[0][Y0:Y1, X0:X1] | s.hard[1][Y0:Y1, X0:X1]
        if getattr(s, 'fat', None): oth |= cv2.dilate(((np.isin(o0, s.fatv) & (o0 != nid)) | (np.isin(o1, s.fatv) & (o1 != nid))).astype(np.uint8), disk(0.1))
        blk = cv2.dilate(oth, disk(vd / 2 + c)) | s.hole[Y0:Y1, X0:X1] | cv2.dilate(s.smd[Y0:Y1, X0:X1], disk(vd / 2 + 0.1)) | cv2.dilate(s.novia[Y0:Y1, X0:X1], disk(vd / 2 + 0.05))
        return (1 - np.minimum(blk, 1)).astype(np.uint8)[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0]
    def _padmask(s, pad, win):
        y0, y1, x0, x1 = win; m = np.zeros((2, y1 - y0, x1 - x0), np.uint8)
        for li, layer in ((0, F), (1, B)):
            if pad.IsOnLayer(layer):
                cv2.fillPoly(m[li], [c - np.array([x0, y0]) for c in s._cells(pad.GetEffectivePolygon(layer, pcbnew.ERROR_INSIDE))], 1)
                v = pad.GetPosition(); cx, cy = int(round((MM(v.x) - s.ox) / G)) - x0, int(round((MM(v.y) - s.oy) / G)) - y0
                if 0 <= cy < m.shape[1] and 0 <= cx < m.shape[2]: m[li, cy, cx] = 1
        return m
    def _win(s, pads, margin):
        xs = [(MM(p.GetPosition().x) - s.ox) for p in pads]; ys = [(MM(p.GetPosition().y) - s.oy) for p in pads]
        x0 = max(0, int((min(xs) - margin) / G)); x1 = min(s.gw, int((max(xs) + margin) / G) + 1); y0 = max(0, int((min(ys) - margin) / G)); y1 = min(s.gh, int((max(ys) + margin) / G) + 1)
        return (y0, y1, x0, x1)
    def _dijk(s, blk, viaok, src, dst, ownf, link, viacost, dirc, pen=None):
        L, h, w = blk.shape; maxp = 200000; path = np.zeros(maxp, np.int32); d = np.array(dirc, np.int32)
        arrs = [np.ascontiguousarray(a, np.uint8) for a in (blk, viaok, src, dst, ownf, link)]
        if pen is not None: pen = np.ascontiguousarray(pen, np.uint16)
        n = _r.route(*[a.ctypes.data for a in arrs], ctypes.c_void_p(pen.ctypes.data if pen is not None else None), L, h, w, int(viacost), d.ctypes.data, 0, 0, w - 1, h - 1, path.ctypes.data, maxp)
        if n <= 0: return None
        p = path[:n][::-1]; l = p // (h * w); r = p % (h * w); return list(zip(l.tolist(), (r // w).tolist(), (r % w).tolist()))
    def _emit(s, name, cells, ownf, link, win, w, vd, vdr, pads, padmasks, lmap=(0, 1)):
        y0, y1, x0, x1 = win; LY = (F, B)
        def P(c): return (round((c[2] + x0) * G, 3), round((c[1] + y0) * G, 3))
        def center(c):
            for p, m in zip(pads, padmasks):
                if m[c[0], c[1], c[2]]:
                    v = p.GetPosition(); return (round(MM(v.x) - s.ox, 4), round(MM(v.y) - s.oy, 4))
            return None
        run = []; runs = []
        for a, b in zip(cells, cells[1:]):
            if a[0] != b[0]:
                if run: runs.append(run); run = []
                if not link[a[1], a[2]]: s.via(name, *P(a), vd, vdr)
                continue
            need = not (ownf[a] and ownf[b])
            if need:
                if not run: run = [a]
                run.append(b)
            elif run: runs.append(run); run = []
        if run: runs.append(run)
        for run in runs:
            pts = [run[0]]
            for i in range(1, len(run) - 1):
                if (run[i][1] - run[i - 1][1], run[i][2] - run[i - 1][2]) != (run[i + 1][1] - run[i][1], run[i + 1][2] - run[i][2]): pts.append(run[i])
            pts.append(run[-1]); xy = [P(c) for c in pts]
            ca, cb = center(run[0]), center(run[-1])
            if ca: xy = [ca] + xy
            if cb: xy = xy + [cb]
            s.track(name, xy, w, LY[lmap[run[0][0]]])
    def route(s, name, w=0.2, c=0.17, via=True, vd=0.6, vdr=0.3, viacost=400, margin=8.0, layers=(0, 1), dirc=(100, 110, 110, 100), pads=None, quiet=False, margins=None):
        name = s.net(name); nid = s.nid[name]
        pads = pads or [p for fp in s.b.GetFootprints() for p in fp.Pads() if p.GetNetname() == name]
        if len(pads) < 2: return True
        for mg in (margins or (margin, 25.0, 500.0)):
            win = s._win(pads, mg); y0, y1, x0, x1 = win
            blk = s._obst(nid, c + w / 2, win); pen = (s.halo[:, y0:y1, x0:x1] + s.hist[:, y0:y1, x0:x1]) if getattr(s, 'halo', None) is not None else None
            for li in (0, 1):
                if li not in layers: blk[li][:] = 1
            ownf = (s.own[:, y0:y1, x0:x1] == nid).astype(np.uint8); link = (s.link[y0:y1, x0:x1] == nid).astype(np.uint8)
            viaok = s._viaok(nid, max(c, 0.15), vd, win) if via else np.zeros((y1 - y0, x1 - x0), np.uint8)
            pm = [s._padmask(p, win) for p in pads]; tree = pm[0].copy(); rem = set(range(1, len(pads))); ok = True; todo = []
            while rem:
                dst = np.zeros_like(tree)
                for i in rem: dst |= pm[i]
                cells = s._dijk(blk, viaok, tree, dst, ownf, link, viacost, dirc, pen)
                if cells is None: ok = False; break
                g = cells[-1]; hit = [i for i in rem if pm[i][g]]
                todo.append(cells)
                for cc in cells: tree[cc] = 1
                for i in hit: tree |= pm[i]; rem.discard(i)
                # emit immediately so later branches can reuse the copper
                s._emit(name, cells, ownf, link, win, w, vd, vdr, pads, pm)
                ownf = (s.own[:, y0:y1, x0:x1] == nid).astype(np.uint8); link = (s.link[y0:y1, x0:x1] == nid).astype(np.uint8)
                viaok = s._viaok(nid, max(c, 0.15), vd, win) if via else viaok
            if ok: return True
        s.fail.append(name)
        if not quiet: print("  ROUTE FAIL", name)
        return False
    def fanout(s, name, w=0.3, c=0.17, vd=0.6, vdr=0.3, maxlen=3.0, skip=(), refs=None):
        name = s.net(name); nid = s.nid[name]; nf = 0
        for fp in s.b.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() != name or pad.GetDrillSize().x > 0 or (fp.GetReference(), pad.GetNumber()) in skip or fp.GetReference() in skip or (refs and fp.GetReference() not in refs): continue
                li = 0 if pad.IsOnLayer(F) else 1; done = False
                for ml in (maxlen, maxlen * 2.5):
                    win = s._win([pad], ml); y0, y1, x0, x1 = win
                    blk = s._obst(nid, c + w / 2, win)[li:li + 1]; ownf = (s.own[li:li + 1, y0:y1, x0:x1] == nid).astype(np.uint8)
                    link = (s.link[y0:y1, x0:x1] == nid).astype(np.uint8); viaok = s._viaok(nid, max(c, 0.12), vd, win)
                    src = s._padmask(pad, win)[li:li + 1]; dst = (viaok | link)[None].copy()
                    if (src & link[None]).any(): done = True; break
                    cells = s._dijk(blk, np.zeros_like(viaok), src, dst, ownf, link, 0, (100, 100))
                    if cells is None: continue
                    g = cells[-1]; cells = [(0, a, b2) for _, a, b2 in cells]
                    s._emit(name, cells, ownf[0:1], link, win, w, vd, vdr, [pad], [src], lmap=(li,))
                    if not link[g[1], g[2]]: s.via(name, round((g[2] + x0) * G, 3), round((g[1] + y0) * G, 3), vd, vdr)
                    done = True; break
                if not done: nf += 1; s.fail.append(f"fanout {name} {fp.GetReference()}.{pad.GetNumber()}")
        return nf
    def retry(s, sets=((0.15, 0.15, 150), (0.15, 0.14, 60), (0.2, 0.17, 1200))):
        for w, c, vc in sets:
            todo = [n for n in s.fail if not n.startswith('fanout')]; s.fail = [n for n in s.fail if n.startswith('fanout')]
            for n in todo: s.route(n, w=w, c=c, viacost=vc, margin=15, quiet=True)
        return s.fail
    def stubs(s, ref, length=0.7, w=0.2, only=None, inward=()):
        """Reserve an escape for every connected pad of a perimeter-pin part: short straight track away from the body."""
        fp = s.fp[ref]; c = fp.GetPosition(); n = 0
        for pad in fp.Pads():
            name = pad.GetNetname()
            if not name or pad.GetDrillSize().x > 0 or (only and pad.GetNumber() not in only): continue
            if sum(1 for f2 in s.b.GetFootprints() for q2 in f2.Pads() if q2.GetNetname() == name) < 2: continue
            v = pad.GetPosition(); dx, dy = v.x - c.x, v.y - c.y; bb = pad.GetBoundingBox(); hw, hh = MM(bb.GetWidth()) / 2, MM(bb.GetHeight()) / 2
            if hw >= hh: d = (1 if dx > 0 else -1, 0); ext = hw
            else: d = (0, 1 if dy > 0 else -1); ext = hh
            if pad.GetNumber() in inward: d = (-d[0], -d[1])
            x, y = MM(v.x) - s.ox, MM(v.y) - s.oy; li = 1 if fp.IsFlipped() else 0; nid = s.nid[name]; win = s._win([pad], ext + length + 1.0); blk = s._obst(nid, 0.17 + w / 2, win)[li]; L = 0.0
            while L < length:
                cx = int(round((x + d[0] * (ext + L + G)) / G)) - win[2]; cy = int(round((y + d[1] * (ext + L + G)) / G)) - win[0]
                if not (0 <= cy < blk.shape[0] and 0 <= cx < blk.shape[1]) or blk[cy, cx]: break
                L += G
            if L < 0.15: continue
            s.track(name, [(x, y), (round(x + d[0] * (ext + L), 3), round(y + d[1] * (ext + L), 3))], w, B if fp.IsFlipped() else F); n += 1
        return n
    def dogbones(s, ref, skip=(), inward=(), lens=(0.8, 1.7), w=0.13, c=0.13, vd=0.6, vdr=0.3, allow_in=True, nets=None, phase=None, escape=True, vc=0.10):
        """Fan-out for fine-pitch parts: each pad gets a short neck-down track ending in its own via (two staggered rows, inside or outside the pad ring)."""
        fp = s.fp[ref]; ctr = fp.GetPosition(); n = 0; miss = []
        pads = sorted([p_ for p_ in fp.Pads() if p_.GetNetname() and p_.GetDrillSize().x == 0 and p_.GetNumber() not in skip and (nets is None or p_.GetNetname() in nets)], key=lambda q_: int(q_.GetNumber()) if q_.GetNumber().isdigit() else 0)
        for i, pad in enumerate(pads):
            name = pad.GetNetname(); nid = s.nid[name]; v = pad.GetPosition(); dx, dy = v.x - ctr.x, v.y - ctr.y; bb = pad.GetBoundingBox(); hw, hh = MM(bb.GetWidth()) / 2, MM(bb.GetHeight()) / 2
            if hw >= hh: d0 = (1 if dx > 0 else -1, 0); ext = hw
            else: d0 = (0, 1 if dy > 0 else -1); ext = hh
            x, y = MM(v.x) - s.ox, MM(v.y) - s.oy; li = 1 if fp.IsFlipped() else 0
            la, lb = (lens if i % 2 == 0 else lens[::-1]); opts = [(1, la), (1, lb)] + ([(-1, la), (-1, lb)] if allow_in else [])
            if phase:
                k4 = int(pad.GetNumber()) % len(phase); opts = [phase[(k4 + j_) % len(phase)] for j_ in range(len(phase))]
            if phase: opts = opts + [(1, 1.25), (-1, 1.25), (-1, 1.05), (-1, 1.45), (-1, 2.1), (1, 2.4), (-1, 2.4), (1, 3.0), (-1, 3.0), (-1, 3.5), (1, 1.05), (1, 1.45), (1, 2.1)]
            if pad.GetNumber() in inward: opts = [(-1, la), (-1, lb)] + [o_ for o_ in opts if o_[0] == -1]
            win = s._win([pad], ext + max([o_[1] for o_ in opts] + list(lens)) + 1.5); blk = s._obst(nid, c + w / 2 - 0.045, win)[li]; vok = s._viaok(nid, vc, vd, win); done = False
            for sg, L in opts:
                d = (d0[0] * sg, d0[1] * sg); ex, ey = x + d[0] * (ext + L), y + d[1] * (ext + L); ok = True; t = ext
                while t <= ext + L + 1e-6:
                    cx = int(round((x + d[0] * t) / G)) - win[2]; cy = int(round((y + d[1] * t) / G)) - win[0]
                    if not (0 <= cy < blk.shape[0] and 0 <= cx < blk.shape[1]) or blk[cy, cx]: ok = False; break
                    t += G
                cx = int(round(ex / G)) - win[2]; cy = int(round(ey / G)) - win[0]
                if pad.GetNumber() in getattr(s, 'dbg', ()): print('  dbg', ref, pad.GetNumber(), name, sg, L, 'track', ok, 'via', bool(vok[cy, cx]), 'hole', int(s.hole[cy + win[0], cx + win[2]]), 'novia', int(s.novia[cy + win[0], cx + win[2]]), 'smd', int(cv2.dilate(s.smd[win[0]:win[1], win[2]:win[3]], disk(vd / 2 + 0.1))[cy, cx]))
                if ok and 0 <= cy < vok.shape[0] and 0 <= cx < vok.shape[1] and vok[cy, cx]:
                    s.track(name, [(x, y), (round(ex, 3), round(ey, 3))], w, B if li else F); s.via(name, round(ex, 3), round(ey, 3), vd, vdr); n += 1; done = True
                    s.dog = getattr(s, 'dog', []) + [(ref, pad.GetNumber(), name, sg, L, (round(ex, 3), round(ey, 3)), d0, (x, y), ext)]
                    if escape and sg == 1 and L == min(lens) and name not in ('GND', '+3V3'):      # escape the short-row via on the other layer, between the long-row vias
                        fx, fy = x + d[0] * (ext + max(lens) + 0.95), y + d[1] * (ext + max(lens) + 0.95); bo = s._obst(nid, 0.15, win)[1 - li]; okb = True; t = ext + L + 0.35
                        while t <= ext + max(lens) + 0.95:
                            cx = int(round((x + d[0] * t) / G)) - win[2]; cy = int(round((y + d[1] * t) / G)) - win[0]
                            if not (0 <= cy < bo.shape[0] and 0 <= cx < bo.shape[1]) or bo[cy, cx]: okb = False; break
                            t += G
                        if okb: s.track(name, [(round(ex, 3), round(ey, 3)), (round(fx, 3), round(fy, 3))], w, F if li else B)
                    break
            if not done: miss.append(pad.GetNumber())
        return n, miss
    def escape(s, name, a, b, w=0.15, c=0.125, li=1, margin=2.5):
        """Single-layer track from point a to point b (used to pre-route fan-out lanes)."""
        name = s.net(name); nid = s.nid[name]; G_ = G
        x0 = max(0, int((min(a[0], b[0]) - margin) / G_)); x1 = min(s.gw, int((max(a[0], b[0]) + margin) / G_) + 1); y0 = max(0, int((min(a[1], b[1]) - margin) / G_)); y1 = min(s.gh, int((max(a[1], b[1]) + margin) / G_) + 1); win = (y0, y1, x0, x1)
        blk = s._obst(nid, c + w / 2, win)[li:li + 1]; ownf = (s.own[li:li + 1, y0:y1, x0:x1] == nid).astype(np.uint8); z = np.zeros(blk.shape[1:], np.uint8)
        src = np.zeros_like(blk); dst = np.zeros_like(blk); src[0, int(round(a[1] / G_)) - y0, int(round(a[0] / G_)) - x0] = 1
        by, bx = int(round(b[1] / G_)) - y0, int(round(b[0] / G_)) - x0
        if blk[0, by, bx]: return False
        dst[0, by, bx] = 1
        cells = s._dijk(blk, z, src, dst, ownf, z, 0, (100, 100))
        if cells is None: return False
        pts = [cells[0]]
        for i in range(1, len(cells) - 1):
            if (cells[i][1] - cells[i - 1][1], cells[i][2] - cells[i - 1][2]) != (cells[i + 1][1] - cells[i][1], cells[i + 1][2] - cells[i][2]): pts.append(cells[i])
        pts.append(cells[-1]); s.track(name, [(round((c_[2] + x0) * G_, 3), round((c_[1] + y0) * G_, 3)) for c_ in pts], w, B if li else F); return True
    def diag(s, name, w=0.2, c=0.17):
        name = s.net(name); nid = s.nid[name]; out = []
        for fp in s.b.GetFootprints():
            for pad in fp.Pads():
                if pad.GetNetname() != name: continue
                win = s._win([pad], 2.0); blk = s._obst(nid, c + w / 2, win); m = s._padmask(pad, win); res = []
                for li in (0, 1):
                    if not m[li].any(): res.append('-'); continue
                    ring = cv2.dilate(m[li], disk(0.15)) & (1 - m[li]); res.append(f"{int((ring & (1 - blk[li])).sum())}/{int(ring.sum())}")
                y0, y1, x0, x1 = win; o = s.own[0][y0:y1, x0:x1]; near = set(np.unique(o[cv2.dilate(m[0] | m[1], disk(c + w / 2 + 0.2)) > 0]).tolist()) - {0, nid}
                inv = {v: kk for kk, v in s.nid.items()}; out.append((fp.GetReference() + '.' + pad.GetNumber(), res, [inv.get(v, 'NONET') for v in near][:5]))
        return out
    def autoroute(s, skip=(), widths=None, default=(0.2, 0.17), **kw):
        widths = widths or {}; todo = []
        for name in s.NET:
            if name in skip or name.lstrip('/') in skip: continue
            pads = [p for fp in s.b.GetFootprints() for p in fp.Pads() if p.GetNetname() == name]
            if len(pads) < 2: continue
            xs = [p.GetPosition().x for p in pads]; ys = [p.GetPosition().y for p in pads]
            todo.append((MM(max(xs) - min(xs) + max(ys) - min(ys)), name))
        for _, name in sorted(todo):
            w, c = widths.get(name.lstrip('/'), default); s.route(name, w, c, **kw)
    def stitch(s, name="GND", pitch=8.0, c=0.2, vd=0.6, vdr=0.3, edge=1.2, extra=(), grid=True):
        s.rasterize(); name = s.net(name); nid = s.nid[name]; ok = s._viaok(nid, c, vd, (0, s.gh, 0, s.gw)); n = 0
        pts = ([(x, y) for x in np.arange(edge, s.W - edge + 1e-6, pitch) for y in np.arange(edge, s.H - edge + 1e-6, pitch)] if grid else []) + list(extra)
        for x, y in pts:
            x, y = float(x), float(y); cx, cy = int(round(x / G)), int(round(y / G))
            if 0 <= cy < s.gh and 0 <= cx < s.gw and ok[cy, cx]:
                s.via(name, round(x, 3), round(y, 3), vd, vdr); n += 1; ok = s._viaok(nid, c, vd, (0, s.gh, 0, s.gw)) if n % 25 == 0 else ok
                cv2.circle(ok, (cx, cy), int((vd + 0.6) / G), 0, -1)
        return n
    # ---------- checks
    def drc(s, show=5, parity=True):
        s.save(); out = s.out.replace('.kicad_pcb', '-drc.json')
        subprocess.run(['kicad-cli', 'pcb', 'drc', '--format', 'json', '--severity-all', '--units', 'mm'] + (['--schematic-parity'] if parity else []) + ['-o', out, s.out], capture_output=True, text=True)
        d = json.load(open(out)); v = d.get('violations', []); u = d.get('unconnected_items', []); p = d.get('schematic_parity', [])
        cnt = collections.Counter((x['severity'], x['type']) for x in v)
        print(f"DRC {os.path.basename(s.out)}: violations {len(v)} {dict(cnt)} | unconnected {len(u)} | parity {len(p)}")
        seen = collections.Counter()
        if p: print('    parity types', dict(collections.Counter(x['type'] for x in p)))
        for x in v + u + p:
            k = x['type']; seen[k] += 1
            if seen[k] <= show:
                it = x.get('items', []); pos = it[0].get('pos', {}) if it else {}
                print('   ', x['severity'][:4], k, '|', x.get('description', '')[:70], '|', ' ; '.join(i.get('description', '')[:46] for i in it[:2]), f"@({pos.get('x', 0) - s.ox:.2f},{pos.get('y', 0) - s.oy:.2f})" if pos else '')
        return d
    def stats(s):
        ln = collections.Counter(); vi = collections.Counter()
        for t in s.b.GetTracks():
            if t.Type() == pcbnew.PCB_VIA_T: vi[t.GetNetname()] += 1
            else: ln[t.GetNetname()] += MM(t.GetLength())
        return ln, vi

    def sync_fields(s):
        for ref, fp in s.fp.items():
            c = s.comps.get(ref)
            if not c: continue
            have = {f.GetName() for f in fp.GetFields()}
            for k, v in c['fields'].items():
                if k in ('Footprint', 'Datasheet', 'Description', 'Reference', 'Value') or not v or k in have: continue
                f = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k); f.SetText(v); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab); fp.Add(f)
    def cyard(s):
        s.cy = {F: np.zeros((s.gh, s.gw), np.uint8), B: np.zeros((s.gh, s.gw), np.uint8)}
        for fp in s.b.GetFootprints(): s._cymark(fp, 1)
    def _cybox(s, fp):
        side = B if fp.IsFlipped() else F; c = fp.GetCourtyard(side)
        bb = c.BBox() if c.OutlineCount() else fp.GetBoundingBox(False)
        return side, max(0, int((MM(bb.GetX()) - s.ox) / G)), max(0, int((MM(bb.GetY()) - s.oy) / G)), int((MM(bb.GetRight()) - s.ox) / G) + 1, int((MM(bb.GetBottom()) - s.oy) / G) + 1
    def _cymark(s, fp, v):
        side, x0, y0, x1, y1 = s._cybox(fp); s.cy[side][y0:y1, x0:x1] = v
    def place_free(s, ref, x, y, rot=0, side='F', rmax=6.0, step=0.2, clear=0.2):
        """Put a part at the legal spot nearest to (x, y): pads clear of other-net copper and holes, courtyard clear of other parts."""
        if not hasattr(s, 'cy'): s.cyard()
        offs = sorted(((dx * step, dy * step) for dx in range(-int(rmax / step), int(rmax / step) + 1) for dy in range(-int(rmax / step), int(rmax / step) + 1)), key=lambda o: o[0] ** 2 + o[1] ** 2)
        k = disk(clear)
        for dx, dy in offs:
            if dx * dx + dy * dy > rmax * rmax: break
            if not (0.8 <= x + dx <= s.W - 0.8 and 0.8 <= y + dy <= s.H - 0.8): continue
            fp = s.put(ref, round(x + dx, 3), round(y + dy, 3), rot, side); sd, x0, y0, x1, y1 = s._cybox(fp)
            if x1 >= s.gw or y1 >= s.gh or s.cy[sd][y0:y1, x0:x1].any(): continue
            ok = True
            for pad in fp.Pads():
                nid = s.nid.get(pad.GetNetname(), NONET); win = s._win([pad], 1.5); wy0, wy1, wx0, wx1 = win; m = s._padmask(pad, win)
                for li in (0, 1):
                    if not m[li].any(): continue
                    md = cv2.dilate(m[li], k); o = s.own[li][wy0:wy1, wx0:wx1]
                    if (md & (((o != 0) & (o != nid)) | s.hard[li][wy0:wy1, wx0:wx1])).any() or (m[li] & s.hole[wy0:wy1, wx0:wx1]).any(): ok = False; break
                if not ok: break
            if ok:
                s._cymark(fp, 1); s._rfp(fp); return (round(x + dx, 3), round(y + dy, 3))
        raise RuntimeError("no free spot for " + ref)
    def silk_refs(s, size=0.8, gap=0.35, hide=()):
        """Place reference designators on silk next to each part without touching pads, holes or each other; hide those that do not fit."""
        occ = {F: np.zeros((s.gh, s.gw), np.uint8), B: np.zeros((s.gh, s.gw), np.uint8)}
        def box(fp):
            bb = fp.GetCourtyard(F if not fp.IsFlipped() else B).BBox() if fp.GetCourtyard(F if not fp.IsFlipped() else B).OutlineCount() else fp.GetBoundingBox(False)
            return (MM(bb.GetX()) - s.ox, MM(bb.GetY()) - s.oy, MM(bb.GetRight()) - s.ox, MM(bb.GetBottom()) - s.oy)
        def mark(o, x0, y0, x1, y1): cv2.rectangle(o, (int(x0 / G), int(y0 / G)), (int(x1 / G), int(y1 / G)), 1, -1)
        boxes = {}
        for fp in s.b.GetFootprints():
            side = B if fp.IsFlipped() else F; boxes[fp.GetReference()] = box(fp); x0, y0, x1, y1 = boxes[fp.GetReference()]
            if not fp.GetReference().startswith('TP'): mark(occ[side], x0, y0, x1, y1)
            for pad in fp.Pads():
                bb = pad.GetBoundingBox(); a = (MM(bb.GetX()) - s.ox - 0.15, MM(bb.GetY()) - s.oy - 0.15, MM(bb.GetRight()) - s.ox + 0.15, MM(bb.GetBottom()) - s.oy + 0.15)
                for sd in (F, B):
                    if pad.IsOnLayer(sd) or pad.GetDrillSize().x > 0: mark(occ[sd], *a)
        for (layer, x, y, w, h, rot, just) in getattr(s, '_txt', []):
            sd = F if layer == pcbnew.F_SilkS else (B if layer == pcbnew.B_SilkS else None)
            if sd is None: continue
            bw, bh = (w, h) if rot % 180 == 0 else (h, w); x0 = x if just == 'L' else x - bw / 2
            mark(occ[sd], max(0, x0), max(0, y - bh / 2), x0 + bw, y + bh / 2)
        nplaced = nhid = 0
        for fp in sorted(s.b.GetFootprints(), key=lambda f: f.GetReference()):
            ref = fp.GetReference(); r = fp.Reference(); side = B if fp.IsFlipped() else F
            if ref[0] in 'H' or ref.startswith('FID') or ref in hide or (ref.startswith('TP') and 'TP' in hide): r.SetVisible(False); continue
            x0, y0, x1, y1 = boxes[ref]; w = size * 0.9 * len(ref) + 0.2; h = size + 0.2; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; done = False
            for (tx, ty, rot) in [(cx, y0 - gap - h / 2, 0), (cx, y1 + gap + h / 2, 0), (x1 + gap + w / 2, cy, 0), (x0 - gap - w / 2, cy, 0), (x1 + gap + h / 2, cy, 90), (x0 - gap - h / 2, cy, 90)]:
                bw, bh = (w, h) if rot == 0 else (h, w); a = (tx - bw / 2, ty - bh / 2, tx + bw / 2, ty + bh / 2)
                if a[0] < 0.4 or a[1] < 0.4 or a[2] > s.W - 0.4 or a[3] > s.H - 0.4: continue
                if occ[side][int(a[1] / G):int(a[3] / G) + 1, int(a[0] / G):int(a[2] / G) + 1].any(): continue
                r.SetPosition(s.V(tx, ty)); r.SetTextAngle(pcbnew.EDA_ANGLE(rot, pcbnew.DEGREES_T)); r.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); r.SetTextThickness(mm(0.15))
                r.SetLayer(pcbnew.B_SilkS if side == B else pcbnew.F_SilkS); r.SetVisible(True); r.SetKeepUpright(True); mark(occ[side], *a); done = True; nplaced += 1; break
            if not done: r.SetVisible(False); nhid += 1
        # value fields off the silkscreen
        for fp in s.b.GetFootprints():
            v = fp.Value(); v.SetLayer(pcbnew.B_Fab if fp.IsFlipped() else pcbnew.F_Fab)
        return nplaced, nhid
    def png(s, path, scale=2):
        s.rasterize(); img = np.full((s.gh, s.gw, 3), 255, np.uint8)
        img[s.own[1] > 0] = (255, 170, 120); img[s.own[0] > 0] = (60, 60, 230); both = (s.own[0] > 0) & (s.own[1] > 0); img[both] = (150, 60, 150)
        img[s.link > 0] = (0, 160, 0); img[s.hard[0] > 0] = (200, 200, 200)
        for fp in s.b.GetFootprints():
            v = fp.GetPosition(); cv2.putText(img, fp.GetReference(), (int((MM(v.x) - s.ox) / G) - 12, int((MM(v.y) - s.oy) / G) + 4), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 0, 0), 1)
        if scale != 1: img = cv2.resize(img, None, fx=1 / scale, fy=1 / scale, interpolation=cv2.INTER_AREA)
        cv2.imwrite(path, img)
