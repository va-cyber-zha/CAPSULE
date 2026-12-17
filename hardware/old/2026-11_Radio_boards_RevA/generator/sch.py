"""Tiny KiCad schematic writer with its own connectivity model for self-checking."""
import copy, math, os, uuid as _uuid
from sexpr import Sym as S, dump, parse, find, findall

STOCK = '/usr/share/kicad/symbols'
HERE = os.path.dirname(os.path.abspath(__file__))
PRJLIB = os.path.abspath(os.path.join(HERE, '..', 'Capsule_Comms_Breakouts', 'lib', 'Capsule_RF.kicad_sym'))

_libcache = {}


def uid():
    return str(_uuid.uuid4())


def _load_lib(lib):
    if lib not in _libcache:
        path = PRJLIB if lib == 'Capsule_RF' else os.path.join(STOCK, lib + '.kicad_sym')
        _libcache[lib] = parse(open(path).read())
    return _libcache[lib]


def get_symbol(lib_id):
    lib, name = lib_id.split(':')
    root = _load_lib(lib)
    syms = {s[1]: s for s in findall(root, 'symbol')}
    node = copy.deepcopy(syms[name])
    ext = find(node, 'extends')
    if ext:
        parent = copy.deepcopy(syms[ext[1]])
        pname = parent[1]
        parent[1] = name
        for sub in findall(parent, 'symbol'):
            sub[1] = sub[1].replace(pname + '_', name + '_', 1)
        cprops = {p[1]: p for p in findall(node, 'property')}
        for i, c in enumerate(parent):
            if isinstance(c, list) and c and c[0] == 'property' and c[1] in cprops:
                parent[i] = cprops.pop(c[1])
        for p in cprops.values():
            parent.insert(5, p)
        node = parent
    node[1] = lib_id
    return node


def sym_pins(node):
    pins = []
    for sub in findall(node, 'symbol'):
        parts = sub[1].rsplit('_', 2)
        unit = int(parts[-2]) if len(parts) >= 3 and parts[-2].isdigit() else 0
        if unit not in (0, 1):
            continue
        for p in findall(sub, 'pin'):
            at = find(p, 'at')
            pins.append(dict(type=str(p[1]), x=float(at[1]), y=float(at[2]), ang=float(at[3]),
                             name=find(p, 'name')[1], num=find(p, 'number')[1]))
    return pins


def rot(x, y, r):
    a = math.radians(r)
    return (round(x * math.cos(a) + y * math.sin(a), 4), round(-x * math.sin(a) + y * math.cos(a), 4))


def g(v):
    return round(round(v / 1.27) * 1.27, 4)


class Part:
    def __init__(self, sch, lib_id, ref, value, x, y, r, fp, dnp, fields, mirror=None):
        self.sch, self.lib_id, self.ref, self.value = sch, lib_id, ref, value
        self.x, self.y, self.r, self.fp, self.dnp, self.fields = x, y, r, fp, dnp, fields
        self.node = sch.libsym(lib_id)
        self.pins = sym_pins(self.node)
        self.uuid = uid()

    def pin(self, key):
        key = str(key)
        cands = [p for p in self.pins if p['num'] == key] or [p for p in self.pins if p['name'] == key]
        if not cands:
            raise KeyError(f'{self.ref}: no pin {key}')
        p = cands[0]
        dx, dy = rot(p['x'], -p['y'], self.r)
        px, py = round(self.x + dx, 4), round(self.y + dy, 4)
        a = math.radians(p['ang'])
        ox, oy = rot(-math.cos(a), math.sin(a), self.r)  # outward, screen coords
        return px, py, (round(ox), round(oy)), p


class Sch:
    def __init__(self, project, title, rev='A', date='2026-11-03', comments=()):
        self.project, self.title, self.rev, self.date, self.comments = project, title, rev, date, comments
        self.root = uid()
        self.parts, self.items, self.libs = [], [], {}
        self.pwr_n = 0
        self.points = {}  # point -> set of tags for connectivity
        self.parent = {}
        self.expect = []  # (ref, pin, net)
        self.netnames = {}

    # ---------------- connectivity model
    def _f(self, a):
        self.parent.setdefault(a, a)
        while self.parent[a] != a:
            self.parent[a] = self.parent[self.parent[a]]
            a = self.parent[a]
        return a

    def _u(self, a, b):
        self.parent[self._f(a)] = self._f(b)

    def libsym(self, lib_id):
        if lib_id not in self.libs:
            self.libs[lib_id] = get_symbol(lib_id)
        return self.libs[lib_id]

    # ---------------- primitives
    def add(self, lib_id, ref, value, x, y, r=0, fp=None, dnp=False, **fields):
        p = Part(self, lib_id, ref, value, g(x), g(y), r, fp, dnp, fields)
        self.parts.append(p)
        for pin in p.pins:
            px, py, _, pd = p.pin(pin['num'])
            self._f(('pt', px, py))
            self._u(('pin', p.ref, pd['num']), ('pt', px, py))
        return p

    def wire(self, a, b):
        a = (round(a[0], 4), round(a[1], 4)); b = (round(b[0], 4), round(b[1], 4))
        if a == b:
            return
        self.items.append([S('wire'), [S('pts'), [S('xy'), a[0], a[1]], [S('xy'), b[0], b[1]]],
                           [S('stroke'), [S('width'), 0], [S('type'), S('default')]], [S('uuid'), uid()]])
        self._u(('pt',) + a, ('pt',) + b)

    def path(self, *pts):
        for a, b in zip(pts, pts[1:]):
            self.wire(a, b)

    def junction(self, x, y):
        self.items.append([S('junction'), [S('at'), x, y], [S('diameter'), 0], [S('color'), 0, 0, 0, 0], [S('uuid'), uid()]])

    def label(self, net, x, y, d):
        ang = {(1, 0): 0, (-1, 0): 180, (0, -1): 90, (0, 1): 270}[d]
        just = [S('justify'), S('right' if ang in (180, 270) else 'left'), S('bottom')]
        self.items.append([S('label'), net, [S('at'), x, y, ang], [S('fields_autoplaced'), S('yes')],
                           [S('effects'), [S('font'), [S('size'), 1.27, 1.27]], just], [S('uuid'), uid()]])
        self._u(('pt', round(x, 4), round(y, 4)), ('net', net))

    def power(self, lib_id, net, x, y, r=0):
        self.pwr_n += 1
        p = Part(self, lib_id, f'#PWR0{self.pwr_n:02d}' if 'FLAG' not in lib_id else f'#FLG0{self.pwr_n:02d}',
                 net, x, y, r, None, False, {})
        p.power = True
        self.parts.append(p)
        if 'FLAG' not in lib_id:
            self._u(('pt', round(x, 4), round(y, 4)), ('net', net))
        else:
            self._f(('pt', round(x, 4), round(y, 4)))
        return p

    def gnd(self, x, y, d=(0, 1)):
        r = {(0, 1): 0, (1, 0): 90, (-1, 0): 270, (0, -1): 180}[d]
        return self.power('power:GND', 'GND', x, y, r)

    def flag(self, net, x, y):
        """PWR_FLAG on a short stub + label (for rails fed from the connector or a passive)."""
        self.wire((x, y), (x, y - 2.54))
        self.power('power:PWR_FLAG', 'PWR_FLAG', x, y - 2.54)
        self.label(net, x, y, (1, 0))

    def nc(self, part, pin):
        px, py, _, _ = part.pin(pin)
        self.items.append([S('no_connect'), [S('at'), px, py], [S('uuid'), uid()]])

    def rect(self, x1, y1, x2, y2, title, note=None):
        self.items.append([S('rectangle'), [S('start'), x1, y1], [S('end'), x2, y2],
                           [S('stroke'), [S('width'), 0.254], [S('type'), S('dash')]], [S('fill'), [S('type'), S('none')]],
                           [S('uuid'), uid()]])
        self.text(title, x1 + 1.27, y1 + 3.0, 2.0, bold=True)
        if note:
            self.text(note, x1 + 1.27, y2 - 1.5, 1.27, italic=True, valign='bottom')

    def text(self, s, x, y, size=1.27, bold=False, italic=False, valign='bottom'):
        f = [S('font'), [S('size'), size, size]]
        if bold:
            f.append([S('bold'), S('yes')])
        if italic:
            f.append([S('italic'), S('yes')])
        self.items.append([S('text'), s, [S('exclude_from_sim'), S('no')], [S('at'), x, y, 0],
                           [S('effects'), f, [S('justify'), S('left'), S(valign)]], [S('uuid'), uid()]])

    # ---------------- helpers
    def stub(self, part, pin, net, length=2.54):
        """Short wire out of the pin plus a label, or a GND symbol."""
        px, py, d, pd = part.pin(pin)
        self.expect.append((part.ref, pd['num'], net))
        if net == 'GND':
            ex, ey = round(px + d[0] * length, 4), round(py + d[1] * length, 4)
            self.wire((px, py), (ex, ey))
            self.gnd(ex, ey, d)
            return
        ex, ey = round(px + d[0] * length, 4), round(py + d[1] * length, 4)
        self.wire((px, py), (ex, ey))
        self.label(net, ex, ey, d)

    def pins(self, part, mapping, length=2.54):
        for pin, net in mapping.items():
            if net is None:
                self.nc(part, pin)
            else:
                self.stub(part, pin, net, 2.54 if net == 'GND' else length)

    def two(self, lib_id, ref, value, x, y, horiz=False, fp=None, dnp=False, **f):
        return self.add(lib_id, ref, value, x, y, 90 if horiz else 0, fp, dnp, **f)

    def shunt(self, lib_id, ref, value, x, y_node, fp=None, dnp=False, net_top=None, r=0, **f):
        """Vertical 2-pin part hanging below a node at (x, y_node), bottom to GND."""
        p = self.add(lib_id, ref, value, x, y_node + 3.81 + 2.54, r, fp, dnp, **f)
        t = p.pin('1'); b = p.pin('2')
        self.wire((x, y_node), (t[0], t[1]))
        self.gnd(b[0], b[1])
        self.expect.append((p.ref, '2', 'GND'))
        if net_top:
            self.expect.append((p.ref, '1', net_top))
        return p

    def decap(self, net, x, y, caps, fp='Capacitor_SMD:C_0603_1608Metric', pitch=7.62, refs=None):
        """Row of decoupling caps: a label at (x,y) on a horizontal rail, caps hanging down."""
        self.label(net, x, y, (-1, 0))
        xs = [g(x + (i + 1) * pitch) for i in range(len(caps))]
        out = []
        prev = x
        for i, (cx, c) in enumerate(zip(xs, caps)):
            if isinstance(c, tuple):
                val, cfp = c
            else:
                val, cfp = c, fp
            ref = refs.pop(0)
            self.wire((prev, y), (cx, y))  # rail split at every cap: endpoint-to-endpoint only
            p = self.add('Device:C', ref, val, cx, y + 6.35, 0, cfp)
            t, b = p.pin('1'), p.pin('2')
            self.wire((cx, y), (t[0], t[1]))
            self.gnd(b[0], b[1])
            self.expect += [(ref, '1', net), (ref, '2', 'GND')]
            if i < len(xs) - 1:
                self.junction(cx, y)
            prev = cx
            out.append(p)
        return out

    def chain(self, start, items, y=None):
        """Horizontal RF/series chain from point `start` going right.
        items: ('s', lib, ref, val, fp, dnp) series part; ('g', lib, ref, val, fp, dnp) shunt to GND at the
        current node; ('w', length) plain wire. Returns the end point."""
        cx, cy = start
        for it in items:
            kind = it[0]
            if kind == 'w':
                self.wire((cx, cy), (cx + it[1], cy)); cx += it[1]
            elif kind == 's':
                _, lib, ref, val, fp, dnp = it
                p = self.add(lib, ref, val, cx + 2.54 + 3.81, cy, 90, fp, dnp)
                a, b = p.pin('1'), p.pin('2')
                self.wire((cx, cy), (a[0], a[1]))
                cx, cy = b[0], b[1]
            elif kind == 'g':
                _, lib, ref, val, fp, dnp = it[:6]
                r = it[6] if len(it) > 6 else 0
                self.wire((cx, cy), (cx + 2.54, cy)); cx += 2.54
                self.shunt(lib, ref, val, cx, cy, fp, dnp, r=r)
                self.junction(cx, cy)
            elif kind == 'p':
                (l1, r1, v1, f1, d1), (l2, r2, v2, f2, d2) = it[1], it[2]
                ax = cx + 2.54
                self.wire((cx, cy), (ax, cy))
                p1 = self.add(l1, r1, v1, ax + 3.81 + 2.54, cy, 90, f1, d1)
                a, b = p1.pin('1'), p1.pin('2')
                self.wire((ax, cy), (a[0], a[1]))
                bx = b[0] + 2.54
                self.wire((b[0], b[1]), (bx, cy))
                p2 = self.add(l2, r2, v2, ax + 3.81 + 2.54, cy - 5.08, 90, f2, d2)
                a2, b2 = p2.pin('1'), p2.pin('2')
                self.path((ax, cy), (ax, cy - 5.08), (a2[0], a2[1]))
                self.path((b2[0], b2[1]), (bx, cy - 5.08), (bx, cy))
                self.junction(ax, cy); self.junction(bx, cy)
                cx = bx
        return (cx, cy)

    def v2(self, lib, ref, val, x, y, n1, n2, fp=None, dnp=False, r=0):
        """Vertical two-terminal part with a label/GND on each end."""
        p = self.add(lib, ref, val, x, y, r, fp, dnp)
        self.stub(p, '1', n1)
        self.stub(p, '2', n2)
        return p

    def h2(self, lib, ref, val, x, y, n1, n2, fp=None, dnp=False):
        p = self.add(lib, ref, val, x, y, 90, fp, dnp)
        self.stub(p, '1', n1)
        self.stub(p, '2', n2)
        return p

    def gndflag(self, x, y):
        self.power('power:PWR_FLAG', 'PWR_FLAG', x, y)
        self.wire((x, y), (x, y + 2.54))
        self.gnd(x, y + 2.54)

    # ---------------- output
    def _inst(self, p):
        node = p.node
        props = {pr[1]: pr for pr in findall(node, 'property')}
        out = [S('symbol'), [S('lib_id'), p.lib_id], [S('at'), p.x, p.y, p.r], [S('unit'), 1],
               [S('exclude_from_sim'), S('no')], [S('in_bom'), S('no' if getattr(p, 'power', False) or p.lib_id in ('Mechanical:MountingHole', 'Connector:TestPoint') else 'yes')],
               [S('on_board'), S('no' if getattr(p, 'power', False) else 'yes')],
               [S('dnp'), S('yes' if p.dnp else 'no')], [S('uuid'), p.uuid]]
        two = len([q for q in p.pins]) == 2 and not getattr(p, 'power', False)
        def place(name, default):
            if two:
                if p.r in (90, 270):
                    return (p.x, p.y - 2.54 if name == 'Reference' else p.y + 2.54, 0, 'center')
                return (p.x + 2.54, p.y - 1.27 if name == 'Reference' else p.y + 1.27, 0, 'left')
            if name in props:
                at = find(props[name], 'at')
                dx, dy = rot(float(at[1]), -float(at[2]), p.r)
                j = find(find(props[name], 'effects') or [], 'justify')
                return (round(p.x + dx, 4), round(p.y + dy, 4), 0, str(j[1]) if j else 'center')
            return (p.x, p.y, 0, 'center')
        vals = {'Reference': p.ref, 'Value': p.value, 'Footprint': p.fp or (props.get('Footprint') or [0, 0, ''])[2],
                'Datasheet': (props.get('Datasheet') or [0, 0, ''])[2], 'Description': (props.get('Description') or [0, 0, ''])[2]}
        vals.update(p.fields)
        for k, v in vals.items():
            x, y, a, j = place(k, None)
            hide = k not in ('Reference', 'Value') or (getattr(p, 'power', False) and k == 'Reference') \
                or (getattr(p, 'power', False) and 'FLAG' in p.lib_id and k == 'Value')
            e = [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]]
            if j != 'center':
                e.append([S('justify'), S(j)])
            if hide:
                e.append([S('hide'), S('yes')])
            out.append([S('property'), k, str(v), [S('at'), x, y, a], e])
        seen = set()
        for pin in p.pins:
            if pin['num'] in seen:
                continue
            seen.add(pin['num'])
            out.append([S('pin'), pin['num'], [S('uuid'), uid()]])
        out.append([S('instances'), [S('project'), self.project,
                                     [S('path'), '/' + self.root, [S('reference'), p.ref], [S('unit'), 1]]]])
        return out

    def write(self, path):
        tb = [S('title_block'), [S('title'), self.title], [S('date'), self.date], [S('rev'), self.rev],
              [S('company'), 'Capsule - Ilia State University, EE490']]
        for i, c in enumerate(self.comments, 1):
            tb.append([S('comment'), i, c])
        doc = [S('kicad_sch'), [S('version'), 20250114], [S('generator'), 'eeschema'], [S('generator_version'), '9.0'],
               [S('uuid'), self.root], [S('paper'), 'A3'], tb,
               [S('lib_symbols')] + list(self.libs.values())]
        doc += self.items
        doc += [self._inst(p) for p in self.parts]
        doc += [[S('sheet_instances'), [S('path'), '/', [S('page'), '1']]], [S('embedded_fonts'), S('no')]]
        with open(path, 'w') as f:
            f.write(dump(doc) + '\n')

    def expected_nets(self):
        """net name -> set of (ref, pin) from the geometric model."""
        groups = {}
        for k in list(self.parent):
            groups.setdefault(self._f(k), set()).add(k)
        nets = {}
        for members in groups.values():
            names = sorted(m[1] for m in members if m[0] == 'net')
            pins = {(m[1], m[2]) for m in members if m[0] == 'pin'}
            if not pins:
                continue
            nets[' / '.join(names) if names else f'?{sorted(pins)[0]}'] = pins
        return nets
