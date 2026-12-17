# Stage 1: populate capsule_main_v2.kicad_pcb from the schematic netlist, place parts, outline, planes.
import pcbnew, sys, math, shutil, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import netl
PROJ = sys.argv[1]; SRC = sys.argv[2]; OUT = sys.argv[3]
FPDIR = "/usr/share/kicad/footprints"
OX, OY = 100.0, 100.0          # board origin (matches aux/grid origin in the file)
W, H = 100.0, 80.0
mm = pcbnew.FromMM
def V(x, y): return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))
comps, nets = netl.load(sys.argv[4])
board = pcbnew.LoadBoard(SRC)
# ---- nets
NET = {}
for name in nets:
    ni = pcbnew.NETINFO_ITEM(board, name); board.Add(ni); NET[name] = ni
PIN = {(r, p): n for n, nodes in nets.items() for r, p in nodes}
# ---- placement table: ref -> (x, y, rot)
MX, MY = 50.0, 40.0
P = {
 "U1": (MX, MY, 90),
 # battery input
 "J1": (11, 5, 0), "F1": (20.5, 5.5, 0), "D1": (28.5, 5.5, 180), "D2": (34.8, 6.2, 90),
 "C2": (22, 10.6, 0), "C3": (27, 10.6, 0),
 # 12V -> 5V buck
 "U2": (10, 17, 0), "C1": (6.6, 17, 90), "L1": (18.2, 17.5, 0), "C6": (25.4, 15.4, 0), "C7": (25.4, 18.6, 0),
 "R3": (7, 21.2, 0), "C5": (10.4, 21.2, 0), "R4": (7, 23.0, 0), "R5": (10.4, 23.0, 0),
 "D5": (32.8, 17, 180), "D3": (33, 22, 0),
 # 5V -> 3V3 buck
 "U4": (9, 29.6, 0), "C12": (9, 26.4, 0), "L3": (18, 30.5, 0), "C13": (25.6, 29, 0), "C14": (25.6, 32, 0),
 "R9": (7, 33, 0), "R10": (10.4, 33, 0),
 # 1V8 LDO + mic translators + mic header
 "U5": (20, 40, 0), "C15": (16.2, 40, 90), "C16": (23.8, 40, 90),
 "U12": (12, 46, 0), "U13": (12, 51.5, 0), "C40": (17.2, 45.2, 0), "C41": (17.2, 46.9, 0),
 "C42": (17.2, 50.7, 0), "C43": (17.2, 52.4, 0), "J4": (5, 43.5, 0),
 # flash, sensor
 "U11": (34.5, 37.2, 0), "C39": (36, 32.6, 0), "R22": (31, 41.6, 0), "R23": (34.4, 41.6, 0), "R21": (37.8, 41.6, 0),
 "R19": (33, 45, 0), "R20": (36.4, 45, 0), "U10": (30, 58, 0), "C38": (30, 61, 0),
 # GNSS connector + switch
 "J8": (4, 66, 270), "U8": (12.5, 62, 0), "R13": (12.5, 58.9, 0), "C21": (12.5, 65.3, 0), "C22": (17.6, 62, 90),
 # reset / boot / SWD
 "SW1": (16, 73, 0), "SW2": (26.2, 73, 0), "R16": (24.5, 68, 0), "R17": (28, 68, 0), "J3": (36.6, 72, 0), "C35": (47.5, 56.5, 0),
 # LTE buck + socket
 "U3": (46.5, 70, 0), "C9": (43.1, 70, 90), "L2": (54.6, 70.5, 0), "C10": (61.3, 68.3, 90), "C11": (61.3, 72.2, 90),
 "R6": (44.6, 66.4, 0), "C8": (48.0, 66.4, 0), "R7": (44.6, 64.6, 0), "R8": (48.0, 64.6, 0), "J7": (66, 73.5, 90),
 # LoRa / HaLow sockets + switches
 "J5": (95, 40, 0), "U6": (84, 54, 0), "R11": (84, 50.9, 0), "C17": (84, 57.2, 0), "C18": (88.0, 54, 90),
 "J6": (95, 10, 0), "U7": (84, 24, 0), "R12": (84, 20.9, 0), "C19": (84, 27.2, 0), "C20": (88.0, 24, 90),
 # battery sense, LED
 "R1": (60, 56, 0), "R2": (63.4, 56, 0), "C4": (66.8, 56, 0), "R18": (61, 47.5, 0), "D4": (64.6, 47.5, 0),
 # USB-C
 "J2": (44, 3.675, 180), "U9": (44, 12.3, 0), "R14": (39.1, 10.2, 0), "R15": (51, 10.2, 0), "C23": (38.8, 13.2, 0),
 # crystal
 "Y1": (47.5, 52.5, 0), "C36": (43.4, 52.5, 180), "C37": (51.6, 52.5, 0),
 # VDDA filter, bulk
 "C31": (55.5, 52.5, 270), "FB1": (58.2, 52.2, 90), "C30": (40.6, 48.8, 0),
}
def load(ref):
    c = comps[ref]; lib, name = c["fp"].split(":")
    fp = pcbnew.FootprintLoad(f"{FPDIR}/{lib}.pretty", name)
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref); fp.SetValue(c["value"])
    fp.SetPath(pcbnew.KIID_PATH(f"{c['sheetpath']}{c['tstamp']}"))
    for k, v in c["fields"].items():
        if k in ("Footprint", "Datasheet", "Description") or not v: continue
        f = pcbnew.PCB_FIELD(fp, pcbnew.FIELD_T_USER, k); f.SetText(v); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab); fp.Add(f)
    board.Add(fp)
    for pad in fp.Pads():
        n = PIN.get((ref, pad.GetNumber()))
        if n: pad.SetNet(NET[n])
    return fp
FP = {}
def put(ref, x, y, rot):
    fp = FP.get(ref) or load(ref); FP[ref] = fp
    fp.SetPosition(V(x, y)); fp.SetOrientationDegrees(rot)
put("U1", *P["U1"])
def padxy(ref, num):
    for p in FP[ref].Pads():
        if p.GetNumber() == str(num):
            q = p.GetPosition(); return q.x / 1e6 - OX, q.y / 1e6 - OY
def radial(ref, pin, r=8.8, toff=0.0):
    """two-pad part placed radially outside MCU pin, pad 1 facing the MCU"""
    x, y = padxy("U1", pin); dx, dy = x - MX, y - MY
    if abs(dx) > abs(dy):
        s = 1 if dx > 0 else -1; put(ref, MX + s * r, y + toff, 0 if s > 0 else 180)
    else:
        s = 1 if dy > 0 else -1; put(ref, x + toff, MY + s * r, 270 if s > 0 else 90)
radial("C24", 19); radial("C25", 33); radial("C26", 48); radial("C28", 1, toff=-0.5)
radial("C32", 13)
put("C34", MX - 8.4, 44.6, 180); put("C27", MX - 8.4, 46.15, 180)   # in the corner, clear of the pin 58-61 escapes
radial("C29", 29, r=9.1, toff=-0.25)
x28, y28 = padxy("U1", 28); x31, y31 = padxy("U1", 31)
put("L4", MX + 12.6, (y28 + y31) / 2, 90 if y28 > y31 else 270)   # pad1 = VLXSMPS side
put("C33", MX + 15.6, y31 - 0.6, 90)
for ref, (x, y, r) in P.items():
    if ref != "U1": put(ref, x, y, r)
missing = set(comps) - set(FP); assert not missing, missing
# ---- board-only items: mounting holes
for i, (x, y) in enumerate([(4, 4), (W - 4, 4), (4, H - 4), (W - 4, H - 4)], 1):
    fp = pcbnew.FootprintLoad(f"{FPDIR}/MountingHole.pretty", "MountingHole_3.2mm_M3")
    fp.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3"))
    fp.SetReference(f"H{i}"); fp.SetValue("M3")
    fp.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    fp.Reference().SetVisible(False)
    board.Add(fp); fp.SetPosition(V(x, y))
# ---- outline with 2 mm corner radius
def line(a, b, layer=pcbnew.Edge_Cuts, w=0.1):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*b)); s.SetLayer(layer); s.SetWidth(mm(w)); board.Add(s)
def arc(c, start, ang):
    s = pcbnew.PCB_SHAPE(board); s.SetShape(pcbnew.SHAPE_T_ARC); s.SetCenter(V(*c)); s.SetStart(V(*start)); s.SetArcAngleAndEnd(pcbnew.EDA_ANGLE(ang, pcbnew.DEGREES_T)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(mm(0.1)); board.Add(s)
R = 2.0
line((R, 0), (W - R, 0)); line((W, R), (W, H - R)); line((W - R, H), (R, H)); line((0, H - R), (0, R))
arc((R, R), (0, R), 90); arc((W - R, R), (W - R, 0), 90); arc((W - R, H - R), (W, H - R), 90); arc((R, H - R), (R, H), 90)
# ---- planes
def zone(netname, layer, prio=0, inset=0.0, name=""):
    z = pcbnew.ZONE(board); z.SetLayer(layer); z.SetNet(NET[netname]); z.SetAssignedPriority(prio)
    o = z.Outline(); o.NewOutline()
    for x, y in [(inset, inset), (W - inset, inset), (W - inset, H - inset), (inset, H - inset)]: o.Append(mm(OX + x), mm(OY + y))
    z.SetMinThickness(mm(0.25)); z.SetLocalClearance(mm(0.2)); z.SetZoneName(name)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL); z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    board.Add(z); return z
zone("GND", pcbnew.In1_Cu, name="GND plane (L2)")
zone("+3V3", pcbnew.In2_Cu, name="+3V3 plane (L3)")
pcbnew.SaveBoard(OUT, board)
print("footprints", len(board.GetFootprints()), "nets", board.GetNetCount())
