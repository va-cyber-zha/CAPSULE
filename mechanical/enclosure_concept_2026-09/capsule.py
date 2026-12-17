"""EarDrop capsule - parametric concept model (mm, Z up). Master build."""
import math, random, os
import cadquery as cq

OUT = '/home/claude/cad/out'
os.makedirs(OUT, exist_ok=True)

S = 160.0          # base triangle side
H = 100.0          # apex height above shell base
LID = 4.0          # lid thickness
WALL = 3.0
Z0 = LID           # shell base z
R_IN = S / (2 * math.sqrt(3))     # base inradius 46.19
R_CIRC = S / math.sqrt(3)         # base circumradius 92.4
H_TRUNC = 86.0     # shell truncated here (apex cap covers the rest)
TAPER = math.degrees(math.atan(R_IN / H))

def tri(side):
    r = side / math.sqrt(3)
    return [(r * math.cos(math.radians(a)), r * math.sin(math.radians(a))) for a in (90, 210, 330)]

def inradius_at(z):          # outer inradius at absolute z
    return R_IN * (1 - (z - Z0) / H)

# face outward normals (horizontal part) : faces over base edges, opposite each vertex
FACE_DIRS = {'A': 270, 'B': 30, 'C': 150}      # A south, B north-east, C north-west
def face_normal(name):
    a = math.radians(FACE_DIRS[name])
    nh, nz = H, R_IN
    L = math.hypot(nh, nz)
    return (math.cos(a) * nh / L, math.sin(a) * nh / L, nz / L)

def face_point(name, z, lateral=0.0):
    a = math.radians(FACE_DIRS[name])
    r = inradius_at(z)
    t = (-math.sin(a), math.cos(a))
    return (math.cos(a) * r + t[0] * lateral, math.sin(a) * r + t[1] * lateral, z)

def along(p, n, d):
    return (p[0] + n[0] * d, p[1] + n[1] * d, p[2] + n[2] * d)

def nplane(origin, n):
    n = cq.Vector(*n) if not isinstance(n, cq.Vector) else n
    n = n.normalized()
    ref = cq.Vector(0, 0, 1) if abs(n.z) < 0.9 else cq.Vector(1, 0, 0)
    x = ref.cross(n).normalized()
    return cq.Plane(origin=origin, xDir=x, normal=n)

def cyl_at(p, n, radius, length, center=True):
    """cylinder with axis n through point p"""
    d = cq.Vector(*n)
    base = cq.Vector(*p) - d * (length / 2 if center else 0)
    return cq.Workplane(nplane(base, d)).circle(radius).extrude(length)

parts = {}   # name -> (workplane, color rgba)

# ------------------------------------------------------------------ shell
outer = (cq.Workplane('XY').workplane(offset=Z0).polyline(tri(S)).close()
         .extrude(H_TRUNC, taper=TAPER))
try:
    outer = outer.edges('not(|Z or >Z or <Z)').fillet(5.0)
except Exception:
    pass
try:
    outer = outer.edges('>Z').fillet(2.0)
except Exception:
    pass
shell = outer.faces('<Z').shell(-WALL)

# mic ports (faces A, B), buzzer port (C), status window (A), vent (C)
Z_PCB = 32.0
ports = []
for f in ('A', 'B'):
    n = face_normal(f)
    p = face_point(f, Z_PCB + 4)
    ports.append(('mic_' + f, p, n))
    shell = shell.cut(cyl_at(p, n, 1.5, 20))                      # 3 mm acoustic hole
    shell = shell.cut(cyl_at(along(p, n, 0.0), n, 6.0, 1.2))    # membrane pocket, 12 mm dia, 0.6 deep
nC = face_normal('C')
pz = face_point('C', 20)
shell = shell.cut(cyl_at(pz, nC, 3.0, 20))          # piezo port
pv = face_point('C', 14, lateral=-30)
shell = shell.cut(cyl_at(pv, nC, 4.0, 20))          # pressure vent M8
pw = face_point('A', 58)
shell = shell.cut(cyl_at(pw, face_normal('A'), 2.0, 20))   # LED light-pipe window
# arming magnet target: shallow circular recess on face B, upper area
pm = face_point('B', 60)
shell = shell.cut(cyl_at(pm, face_normal('B'), 8.0, 1.6))
parts['shell'] = (shell, (0.85, 0.40, 0.17, 1))

# ------------------------------------------------------------------ lid (base plate) with O-ring groove
lid = (cq.Workplane('XY').polyline(tri(S)).close().extrude(LID)
       .edges('|Z').fillet(6.0))
lid = lid.cut(cq.Workplane('XY').workplane(offset=LID - 1.2)
              .polyline(tri(S - 2 * math.sqrt(3) * 4.0)).close()
              .polyline(tri(S - 2 * math.sqrt(3) * 6.0)).close().extrude(1.2))
screw_pos = [(0.72 * R_CIRC * math.cos(math.radians(a)), 0.72 * R_CIRC * math.sin(math.radians(a))) for a in (90, 210, 330)]
for x, y in screw_pos:
    lid = lid.cut(cq.Workplane('XY').center(x, y).circle(1.7).extrude(LID))
    lid = lid.cut(cq.Workplane('XY').center(x, y).circle(3.2).extrude(1.8))
parts['lid'] = (lid, (0.17, 0.19, 0.21, 1))

oring = (cq.Workplane('XY').workplane(offset=LID - 1.1)
         .polyline(tri(S - 2 * math.sqrt(3) * 4.3)).close()
         .polyline(tri(S - 2 * math.sqrt(3) * 5.7)).close().extrude(1.6))
parts['o_ring'] = (oring, (0.05, 0.05, 0.05, 1))

screws = None
for x, y in screw_pos:
    s = (cq.Workplane('XY').workplane(offset=0.2).center(x, y).circle(2.8).extrude(1.6)
         .faces('<Z').workplane().hole(1.6, 1.0))
    shaft = cq.Workplane('XY').workplane(offset=1.8).center(x, y).circle(1.4).extrude(10)
    s = s.union(shaft)
    screws = s if screws is None else screws.union(s)
parts['screws_M3_A2'] = (screws, (0.72, 0.74, 0.76, 1))

# screw bosses inside the shell corners
boss = None
for x, y in screw_pos:
    b = cq.Workplane('XY').workplane(offset=Z0).center(x, y).circle(4.2).extrude(12).faces('>Z').workplane().hole(2.6, 12)
    boss = b if boss is None else boss.union(b)
parts['shell'] = (parts['shell'][0].union(boss), parts['shell'][1])

# ------------------------------------------------------------------ TPU bumpers
bumpers = None
for (vx, vy) in tri(S):
    k = 0.93
    c = (vx * k, vy * k, Z0 + 7)
    sph = cq.Workplane('XY').sphere(15).translate(c)
    sph = sph.intersect(cq.Workplane('XY').box(400, 400, 60, centered=(True, True, False)))
    bumpers = sph if bumpers is None else bumpers.union(sph)
apex = cq.Workplane('XY').sphere(13).translate((0, 0, Z0 + H_TRUNC - 2))
parts['tpu_corner_bumpers'] = (bumpers, (0.15, 0.16, 0.17, 1))
parts['tpu_apex_cap'] = (apex, (0.15, 0.16, 0.17, 1))

# ------------------------------------------------------------------ acoustic membranes (outside, in pockets)
mem = None
for name, p, n in ports:
    m = cyl_at(along(p, n, -0.3), n, 5.8, 0.5)
    mem = m if mem is None else mem.union(m)
parts['ePTFE_membranes'] = (mem, (0.96, 0.96, 0.94, 1))
vent = cyl_at(along(pv, nC, 1.0), nC, 6.5, 3.0).union(cyl_at(along(pv, nC, -3), nC, 3.8, 8))
parts['pressure_vent_M8'] = (vent, (0.20, 0.21, 0.22, 1))
lightpipe = cyl_at(pw, face_normal('A'), 1.9, 6)
parts['led_light_pipe'] = (lightpipe, (0.85, 0.95, 0.9, 0.6))
magnet_mark = cyl_at(along(pm, face_normal('B'), -0.6), face_normal('B'), 7.8, 0.4)
parts['arm_marker'] = (magnet_mark, (0.95, 0.95, 0.9, 1))

# ------------------------------------------------------------------ battery pack 1S2P IFR18650 + cradle
CELL_D, CELL_L = 18.4, 65.0
pack_y = -8.0
cells = None; caps = None
for dy in (-CELL_D / 2 - 0.3, CELL_D / 2 + 0.3):
    zc = Z0 + 3.0 + CELL_D / 2
    c = cq.Workplane('YZ').workplane(offset=-CELL_L / 2 + 1).center(pack_y + dy, zc).circle(CELL_D / 2).extrude(CELL_L - 2)
    cells = c if cells is None else cells.union(c)
    for sx in (-CELL_L / 2, CELL_L / 2 - 1):
        e = cq.Workplane('YZ').workplane(offset=sx).center(pack_y + dy, zc).circle(CELL_D / 2 - 0.8).extrude(1)
        caps = e if caps is None else caps.union(e)
parts['battery_IFR18650_x2'] = (cells, (0.18, 0.42, 0.72, 1))
parts['battery_terminals'] = (caps, (0.78, 0.8, 0.82, 1))
strap = cq.Workplane('XY').box(8, 2 * CELL_D + 3, 0.6).translate((0, pack_y, Z0 + 3 + CELL_D + 0.3))
parts['pack_strap_BMS'] = (strap.union(cq.Workplane('XY').box(30, 12, 1.2).translate((0, pack_y + CELL_D + 8, Z0 + 3.6))), (0.1, 0.35, 0.2, 1))
cradle = (cq.Workplane('XY').box(CELL_L + 8, 2 * CELL_D + 6, 3 + CELL_D * 0.45, centered=(True, True, False))
          .translate((0, pack_y, Z0)))
for dy in (-CELL_D / 2 - 0.3, CELL_D / 2 + 0.3):
    cradle = cradle.cut(cq.Workplane('YZ').workplane(offset=-(CELL_L + 10) / 2).center(pack_y + dy, Z0 + 3 + CELL_D / 2)
                        .circle(CELL_D / 2 + 0.4).extrude(CELL_L + 10))
parts['battery_cradle_TPU'] = (cradle, (0.3, 0.32, 0.34, 1))

# ------------------------------------------------------------------ standoffs + PCB
standoff_pos = [(48 * math.cos(math.radians(a)), 48 * math.sin(math.radians(a))) for a in (90, 210, 330)]
so = None
for x, y in standoff_pos:
    s = cq.Workplane('XY').workplane(offset=Z0).center(x, y).polygon(6, 5.5).extrude(Z_PCB - Z0)
    so = s if so is None else so.union(s)
parts['standoffs_M2.5'] = (so, (0.78, 0.66, 0.35, 1))

PCB_T = 1.6
pcb_tri = cq.Workplane('XY').workplane(offset=Z_PCB).polyline(tri(2 * math.sqrt(3) * 28.0)).close().extrude(PCB_T)
pcb = pcb_tri.intersect(cq.Workplane('XY').workplane(offset=Z_PCB).circle(51).extrude(PCB_T))
pcb = pcb.edges('|Z').fillet(1.5)
for x, y in standoff_pos:
    pcb = pcb.cut(cq.Workplane('XY').workplane(offset=Z_PCB).center(x, y).circle(1.4).extrude(PCB_T))
parts['pcb_4L_ENIG'] = (pcb, (0.08, 0.30, 0.20, 1))

ZT = Z_PCB + PCB_T
KEEP = []
def chip(name, w, l, h, x, y, rot=0, color=(0.08, 0.08, 0.09, 1), z=ZT):
    KEEP.append((x, y, max(w, l) / 2 + 1.0, max(w, l) / 2 + 1.0))
    b = cq.Workplane('XY').box(w, l, h, centered=(True, True, False)).rotate((0, 0, 0), (0, 0, 1), rot).translate((x, y, z))
    parts[name] = (b, color)
    return b

SILVER = (0.80, 0.81, 0.83, 1)
chip('U_STM32U575_LQFP48', 7, 7, 1.4, 0, 2)
chip('U_STM32_leads', 9, 9, 0.3, 0, 2, color=SILVER)
chip('U_E22_900M22S_LoRa', 14, 20, 2.6, -14, -13, rot=0, color=SILVER)
chip('U_MAX-M10S_GNSS', 9.7, 10.1, 2.4, 14, -14, color=SILVER)
chip('U_W25Q128_flash', 5.3, 5.3, 1.8, 11, 6)
chip('U_TPS63900_boost', 2.5, 2.5, 0.8, -10, 12)
chip('L_2u2_inductor', 4, 4, 2.0, -10, 19, color=(0.25, 0.25, 0.27, 1))
chip('U_BQ25170_charger', 2, 2, 0.8, -18, 5)
chip('U_TXU0204', 4.4, 5, 1.1, 6, -6)
chip('U_H3LIS331DL', 3, 3, 1.0, 4, 13)
chip('U_SHT40', 1.5, 1.5, 0.6, 0, -23, color=(0.9, 0.85, 0.7, 1))
chip('J_USB-C', 8.9, 7.3, 3.2, 0, 22.5, color=SILVER)
chip('J_SWD_2x5', 6.4, 6.0, 3.0, 18, 3, color=(0.12, 0.12, 0.12, 1))
chip('J_battery_JST-GH', 6, 4.5, 3.5, -22, -3, color=(0.93, 0.93, 0.9, 1))
chip('J_UFL_lora', 3, 3, 1.3, -14, -25, color=(0.83, 0.7, 0.4, 1))
chip('J_UFL_gnss', 3, 3, 1.3, 14, -22, color=(0.83, 0.7, 0.4, 1))
chip('D_status_LED', 1.6, 0.8, 0.5, 0, -27, color=(0.3, 0.9, 0.4, 1))
# microphones near faces A and B, at the PCB edge under the ports
for f in ('A', 'B'):
    a = math.radians(FACE_DIRS[f]); r = 24.0
    chip(f'MK_T5838_{f}', 3.5, 2.65, 1.0, r * math.cos(a), r * math.sin(a), rot=FACE_DIRS[f] + 90, color=SILVER)
# piezo transducer near face C
a = math.radians(FACE_DIRS['C'])
parts['LS_piezo_12mm'] = (cq.Workplane('XY').workplane(offset=ZT).center(23 * math.cos(a), 23 * math.sin(a))
                          .circle(6).extrude(9.5), (0.1, 0.1, 0.1, 1))
# passives scattered (seeded) - small 0402/0603 blocks
random.seed(7)
pas = None
keepouts = KEEP + [(-14, -13, 9, 12), (-19.9, 11.5, 7.5, 7.5), (0, -6, 3.5, 3.5)]
count = 0
while count < 70:
    x, y = random.uniform(-26, 26), random.uniform(-26, 26)
    if any(abs(x - kx) < kw and abs(y - ky) < kh for kx, ky, kw, kh in keepouts):
        continue
    if y < -24 or math.hypot(x, y) > 27:
        continue
    big = random.random() < 0.3
    w, l = (1.6, 0.8) if big else (1.0, 0.5)
    b = cq.Workplane('XY').box(w, l, 0.5, centered=(True, True, False)).rotate((0, 0, 0), (0, 0, 1), random.choice([0, 90])).translate((x, y, ZT))
    pas = b if pas is None else pas.union(b)
    count += 1
parts['passives_0402_0603'] = (pas, (0.55, 0.45, 0.30, 1))

# acoustic channels (silicone) from each mic port to the PCB edge
for name, p, n in ports:
    a = math.radians(FACE_DIRS[name[-1]])
    inner = (27.5 * math.cos(a), 27.5 * math.sin(a), ZT + 0.5)
    tgt = along(p, n, -WALL - 0.2)
    v = cq.Vector(*tgt) - cq.Vector(*inner)
    tube = cq.Workplane(nplane(cq.Vector(*inner), v)).circle(3.2).circle(1.5).extrude(v.Length)
    parts[f'acoustic_gasket_{name[-1]}'] = (tube, (0.95, 0.55, 0.25, 1))

# ------------------------------------------------------------------ GNSS patch on a printed mast (master only)
Z_PATCH = 50.0
mast = cq.Workplane('XY').workplane(offset=ZT).center(0, -6).rect(4, 4).extrude(Z_PATCH - ZT - 1.5)
plate = cq.Workplane('XY').box(26, 26, 1.5, centered=(True, True, False)).translate((0, 0, Z_PATCH - 1.5))
parts['gnss_patch_bracket'] = (mast.union(plate), (0.3, 0.32, 0.34, 1))
parts['ANT_gnss_patch_25mm'] = (cq.Workplane('XY').box(25, 25, 4, centered=(True, True, False)).translate((0, 0, Z_PATCH)), (0.86, 0.80, 0.66, 1))
parts['ANT_gnss_patch_element'] = (cq.Workplane('XY').box(18, 18, 0.2, centered=(True, True, False)).translate((0, 0, Z_PATCH + 4)), SILVER)

# ------------------------------------------------------------------ LoRa FPC antenna stuck inside face C (upper)
nC = face_normal('C')
pa = along(face_point('C', 52), nC, -WALL - 0.3)
fpc_plane = cq.Plane(origin=cq.Vector(*pa), xDir=cq.Vector(-math.sin(math.radians(150)), math.cos(math.radians(150)), 0), normal=cq.Vector(*nC))
parts['ANT_lora_FPC_868'] = (cq.Workplane(fpc_plane).rect(40, 10).extrude(-0.3), (0.85, 0.58, 0.12, 1))

# ------------------------------------------------------------------ assembly + export
assy = cq.Assembly(name='EarDrop_capsule')
for name, (wp, rgba) in parts.items():
    assy.add(wp, name=name, color=cq.Color(*rgba))
assy.save(os.path.join(OUT, 'EarDrop_capsule.step'))
assy.save(os.path.join(OUT, 'EarDrop_capsule.glb'), tolerance=0.08, angularTolerance=0.2)
cq.exporters.export(parts['shell'][0], os.path.join(OUT, 'EarDrop_shell.stl'), tolerance=0.05)
cq.exporters.export(parts['lid'][0], os.path.join(OUT, 'EarDrop_lid.stl'), tolerance=0.05)
cq.exporters.export(parts['tpu_corner_bumpers'][0].union(parts['tpu_apex_cap'][0]), os.path.join(OUT, 'EarDrop_TPU_bumpers.stl'), tolerance=0.05)
cq.exporters.export(parts['battery_cradle_TPU'][0], os.path.join(OUT, 'EarDrop_battery_cradle.stl'), tolerance=0.05)
bb = parts['shell'][0].val().BoundingBox()
print('shell bbox', round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zlen, 1), 'parts', len(parts))
print('shell volume cm3', round(parts['shell'][0].val().Volume() / 1000, 1))
