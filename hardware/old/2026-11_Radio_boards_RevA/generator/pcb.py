"""Footprint placement (no tracks) for the four breakouts, from the KiCad netlist."""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(__file__))
import pcbnew
from sexpr import parse, find, findall

OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'Capsule_Comms_Breakouts'))
STOCK = '/usr/share/kicad/footprints'
X0, Y0 = 100.0, 100.0
MM = pcbnew.FromMM


def P(x, y):
    return pcbnew.VECTOR2I(MM(X0 + x), MM(Y0 + y))


def read_netlist(path):
    r = parse(open(path).read())
    comps = []
    for c in findall(find(r, 'components'), 'comp'):
        fpn = find(c, 'footprint')
        props = {find(p, 'name')[1]: (find(p, 'value') or [0, ''])[1] for p in findall(c, 'property') if find(p, 'name')}
        flds = {}
        for f in findall(find(c, 'fields') or [], 'field'):
            nm = find(f, 'name')[1]
            flds[nm] = f[2] if len(f) > 2 and not isinstance(f[2], list) else ''
        comps.append(dict(ref=find(c, 'ref')[1], value=find(c, 'value')[1], fp=fpn[1] if fpn else '',
                          uuid=find(c, 'tstamps')[1], dnp='dnp' in props, fields=flds))
    nets = {}
    for n in findall(find(r, 'nets'), 'net'):
        nm = find(n, 'name')[1]
        for nd in findall(n, 'node'):
            nets[(find(nd, 'ref')[1], find(nd, 'pin')[1])] = nm
    return comps, nets


def load_fp(fpid):
    lib, name = fpid.split(':')
    path = os.path.join(OUT, 'lib', 'Capsule_RF.pretty') if lib == 'Capsule_RF' else os.path.join(STOCK, lib + '.pretty')
    fp = pcbnew.FootprintLoad(path, name)
    if fp is None:
        raise SystemExit('missing footprint ' + fpid)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    return fp


def bbox(fp, margin=0.0):
    """Courtyard bounding box (board coordinates, mm), both sides for THT parts."""
    xs, ys = [], []
    for it in fp.GraphicalItems():
        if it.GetLayer() in (pcbnew.F_CrtYd, pcbnew.B_CrtYd):
            b = it.GetBoundingBox()
            xs += [b.GetLeft(), b.GetRight()]; ys += [b.GetTop(), b.GetBottom()]
    if not xs:
        b = fp.GetBoundingBox(False)
        xs += [b.GetLeft(), b.GetRight()]; ys += [b.GetTop(), b.GetBottom()]
    t = pcbnew.ToMM
    return (t(min(xs)) - X0 - margin, t(min(ys)) - Y0 - margin, t(max(xs)) - X0 + margin, t(max(ys)) - Y0 + margin)


def overlap(a, b):
    return not (a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1])


def is_tht(fp):
    return any(p.GetAttribute() in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH) for p in fp.Pads())


class Placer:
    def __init__(self, board, W, H, inset=0.5):
        self.b, self.W, self.H, self.inset = board, W, H, inset
        self.placed = []  # (bbox, side, tht)

    def put(self, fp, x, y, rot=0, side='F', margin=0.15, keep=0.0):
        fp.SetPosition(P(x, y))
        fp.SetOrientationDegrees(rot)
        if side == 'B' and not fp.IsFlipped():
            fp.Flip(P(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
        bb = bbox(fp, margin + keep)
        self.placed.append((bb, side, is_tht(fp)))
        return bb

    def fits(self, bb, side, tht):
        if bb[0] < self.inset or bb[1] < self.inset or bb[2] > self.W - self.inset or bb[3] > self.H - self.inset:
            return False
        for ob, os_, ot in self.placed:
            if (os_ == side or ot or tht) and overlap(bb, ob):
                return False
        return True

    def auto(self, fp, ax, ay, side='F', margin=0.15, rots=(0, 90), rmax=25.0):
        tht = is_tht(fp)
        step = 0.25
        best = None
        r = 0.0
        while r <= rmax:
            n = max(1, int(2 * math.pi * r / step))
            for k in range(n):
                a = 2 * math.pi * k / n
                x, y = round((ax + r * math.cos(a)) / 0.05) * 0.05, round((ay + r * math.sin(a)) / 0.05) * 0.05
                for rot in rots:
                    fp.SetPosition(P(x, y)); fp.SetOrientationDegrees(rot)
                    if side == 'B' and not fp.IsFlipped():
                        fp.Flip(P(x, y), pcbnew.FLIP_DIRECTION_LEFT_RIGHT)
                    bb = bbox(fp, margin)
                    if self.fits(bb, side, tht):
                        self.placed.append((bb, side, tht))
                        return True
            r += step
        return False


def pad_xy(fp, num):
    for p in fp.Pads():
        if p.GetNumber() == str(num):
            v = p.GetPosition()
            return pcbnew.ToMM(v.x) - X0, pcbnew.ToMM(v.y) - Y0
    raise KeyError((fp.GetReference(), num))


def outline(board, W, H, r=1.0):
    def seg(a, b):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*a)); s.SetEnd(P(*b)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)

    def arc(c, st, mid, en):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*st), P(*mid), P(*en)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(MM(0.1)); board.Add(s)
    k = r * (1 - 1 / math.sqrt(2))
    seg((r, 0), (W - r, 0)); seg((W, r), (W, H - r)); seg((W - r, H), (r, H)); seg((0, H - r), (0, r))
    arc(None, (W - r, 0), (W - k, k), (W, r)); arc(None, (W, H - r), (W - k, H - k), (W - r, H))
    arc(None, (r, H), (k, H - k), (0, H - r)); arc(None, (0, r), (k, k), (r, 0))


def zone(board, layer, net, W, H, inset=0.3, prio=0):
    z = pcbnew.ZONE(board)
    z.SetLayer(layer)
    z.SetNet(net)
    z.SetIsFilled(False)
    z.SetAssignedPriority(prio)
    z.SetLocalClearance(MM(0.25))
    z.SetMinThickness(MM(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((inset, inset), (W - inset, inset), (W - inset, H - inset), (inset, H - inset)):
        ol.Append(MM(X0 + x), MM(Y0 + y))
    board.Add(z)
    return z


def text(board, s, x, y, size=1.0, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(s); t.SetPosition(P(x, y)); t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(MM(size), MM(size))); t.SetTextThickness(MM(size * 0.15))
    board.Add(t)
    return t


def build(name, cfg):
    d = os.path.join(OUT, name)
    prj = f'Capsule_{name}'
    comps, padnet = read_netlist(os.path.join(d, prj + '.net'))
    board = pcbnew.BOARD()
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.m_MinClearance = MM(0.127); ds.m_TrackMinWidth = MM(0.127); ds.m_CopperEdgeClearance = MM(0.3)
    ds.m_HoleClearance = MM(0.25)
    nets = {}
    for nm in sorted(set(padnet.values())):
        ni = pcbnew.NETINFO_ITEM(board, nm)
        board.Add(ni)
        nets[nm] = ni
    fps = {}
    for c in comps:
        fp = load_fp(c['fp'])
        fp.SetReference(c['ref']); fp.SetValue(c['value'])
        fp.SetPath(pcbnew.KIID_PATH('/' + c['uuid']))
        if c['dnp']:
            fp.SetDNP(True)
        fp.GetField(pcbnew.FIELD_T_DATASHEET).SetText(c['fields'].get('Datasheet', ''))
        fp.GetField(pcbnew.FIELD_T_DESCRIPTION).SetText(c['fields'].get('Description', ''))
        for fld, fab in ((fp.Reference(), pcbnew.F_Fab), (fp.Value(), pcbnew.F_Fab)):
            fld.SetLayer(fab)
            fld.SetTextSize(pcbnew.VECTOR2I(MM(0.5), MM(0.5))); fld.SetTextThickness(MM(0.08))
            fld.SetPosition(fp.GetPosition())
        fp.Value().SetVisible(False)
        for p in fp.Pads():
            key = (c['ref'], p.GetNumber())
            if key in padnet:
                p.SetNet(nets[padnet[key]])
        board.Add(fp)
        fps[c['ref']] = fp
    W, H = cfg['W'], cfg['H']
    pl = Placer(board, W, H)
    for ref, (x, y, rot, side, *rest) in cfg['fixed'].items():
        pl.put(fps[ref], x, y, rot, side, keep=rest[0] if rest else 0.0)
    for spec in cfg.get('chains', []):
        place_chain(pl, fps, *spec)
    # passives near the part they connect to
    todo = [r for r in fps if not any(r == f for f in cfg['fixed']) and r not in pl_done(cfg)]
    anchors = [r for r in cfg['fixed']]
    order = sorted(todo, key=lambda r: (r[0] not in 'CRLFD', r))
    failed = []
    for ref in order:
        fp = fps[ref]
        mynets = [n.GetNetname() for n in fp.Pads() if n.GetNetname() and n.GetNetname() != 'GND']
        best = None
        for a in cfg.get('prefer', {}).get(ref, []) + anchors:
            if a not in fps:
                continue
            for p in fps[a].Pads():
                if p.GetNetname() in mynets:
                    v = p.GetPosition(); best = (pcbnew.ToMM(v.x) - X0, pcbnew.ToMM(v.y) - Y0); break
            if best:
                break
        if best is None:
            best = (W / 2, H / 2)
        if not pl.auto(fp, best[0], best[1], cfg.get('side', {}).get(ref, 'F')):
            failed.append(ref)
        anchors.append(ref)
    for fp in fps.values():
        fp.Reference().SetPosition(fp.GetPosition())
        fp.Reference().SetTextAngleDegrees(0)
        fp.Value().SetPosition(fp.GetPosition())
    outline(board, W, H)
    gnd = nets.get('GND')
    if gnd:
        zone(board, pcbnew.In1_Cu, gnd, W, H)
        zone(board, pcbnew.B_Cu, gnd, W, H)
    text(board, cfg['silk'], cfg.get('silk_xy', (W / 2, H - 1.6))[0], cfg.get('silk_xy', (W / 2, H - 1.6))[1], 0.9)
    text(board, 'rev A', W - 3.0, 1.6, 0.8)
    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    path = os.path.join(d, prj + '.kicad_pcb')
    board.Save(path)
    return path, failed


_chain_refs = set()


def pl_done(cfg):
    return _chain_refs


def place_chain(pl, fps, a_ref, a_pad, b_ref, b_pad, items, side_off=1.1):
    """Place RF parts on the straight line pad A -> pad B. items: (ref, 'ser'|'sh+'|'sh-', t in 0..1)."""
    ax, ay = pad_xy(fps[a_ref], a_pad); bx, by = pad_xy(fps[b_ref], b_pad)
    ang = math.degrees(math.atan2(-(by - ay), bx - ax))
    nx, ny = -(by - ay), (bx - ax)
    L = math.hypot(nx, ny) or 1; nx, ny = nx / L, ny / L
    for ref, kind, t in items:
        x, y = ax + (bx - ax) * t, ay + (by - ay) * t
        if kind == 'ser':
            pl.put(fps[ref], x, y, ang, 'F', margin=0.05)
        elif kind == 'par':
            pl.put(fps[ref], x + nx * 0.95, y + ny * 0.95, ang, 'F', margin=0.05)
        else:
            s = side_off if kind == 'sh+' else -side_off
            pl.put(fps[ref], x + nx * s, y + ny * s, ang + 90, 'F', margin=0.05)
        _chain_refs.add(ref)


def patch_project(name, rf_nets, pwr_nets):
    pro = os.path.join(OUT, name, f'Capsule_{name}.kicad_pro')
    j = json.load(open(pro))
    j.setdefault('board', {}).setdefault('design_settings', {})
    j['board']['design_settings'].setdefault('rules', {}).update({
        'min_clearance': 0.127, 'min_track_width': 0.127, 'min_via_diameter': 0.45, 'min_via_annular_width': 0.1,
        'min_through_hole_diameter': 0.2, 'min_copper_edge_clearance': 0.3, 'min_hole_clearance': 0.25,
        'min_hole_to_hole': 0.25, 'min_microvia_diameter': 0.2, 'min_microvia_drill': 0.1})
    j['board']['design_settings']['track_widths'] = [0.0, 0.15, 0.25, 0.35, 0.5, 1.0]
    j['board']['design_settings']['via_dimensions'] = [{'diameter': 0.0, 'drill': 0.0}, {'diameter': 0.6, 'drill': 0.3}]
    base = dict(bus_width=12, diff_pair_gap=0.25, diff_pair_via_gap=0.25, diff_pair_width=0.2, line_style=0,
                microvia_diameter=0.3, microvia_drill=0.1, pcb_color='rgba(0, 0, 0, 0.000)',
                schematic_color='rgba(0, 0, 0, 0.000)', via_diameter=0.6, via_drill=0.3, wire_width=6, priority=2147483647)
    classes = [dict(base, name='Default', clearance=0.15, track_width=0.15),
               dict(base, name='RF', clearance=0.2, track_width=0.35, priority=0),
               dict(base, name='PWR', clearance=0.2, track_width=0.8, priority=1)]
    pats = [{'netclass': 'RF', 'pattern': n} for n in rf_nets] + [{'netclass': 'PWR', 'pattern': n} for n in pwr_nets]
    j['net_settings'] = {'classes': classes, 'meta': {'version': 4}, 'net_colors': None, 'netclass_assignments': None,
                         'netclass_patterns': pats}
    json.dump(j, open(pro, 'w'), indent=2)


def drc(name):
    d = os.path.join(OUT, name)
    prj = f'Capsule_{name}'
    rpt = os.path.join(d, prj + '-drc.json')
    subprocess.run(['kicad-cli', 'pcb', 'drc', '--schematic-parity', '--severity-all', '--format', 'json',
                    '-o', rpt, os.path.join(d, prj + '.kicad_pcb')], capture_output=True, text=True)
    j = json.load(open(rpt))
    from collections import Counter
    v = Counter(x['type'] + ':' + x['severity'] for x in j.get('violations', []))
    par = Counter(x['type'] for x in j.get('schematic_parity', []))
    return dict(violations=dict(v), unconnected=len(j.get('unconnected_items', [])), parity=dict(par)), j
