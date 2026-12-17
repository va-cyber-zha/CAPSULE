# Tidy silkscreen: uniform reference size, auto-place references clear of pads/other text, add board labels.
import pcbnew, sys
pcb = sys.argv[1]; b = pcbnew.LoadBoard(pcb); mm = pcbnew.FromMM
OX, OY = 100.0, 100.0
def box(bb, g=0.0): return (bb.GetLeft() / 1e6 - g, bb.GetTop() / 1e6 - g, bb.GetRight() / 1e6 + g, bb.GetBottom() / 1e6 + g)
def hit(a, c): return a[0] < c[2] and a[2] > c[0] and a[1] < c[3] and a[3] > c[1]
obst = []
for fp in b.GetFootprints():
    for p in fp.Pads(): obst.append(box(p.GetBoundingBox(), 0.15))
    for g in fp.GraphicalItems():
        if g.GetLayer() == pcbnew.F_SilkS and g.Type() != pcbnew.PCB_TEXT_T: pass
placed = []
def silkgfx(fp):
    return [box(g.GetBoundingBox(), 0.05) for g in fp.GraphicalItems() if g.GetLayer() == pcbnew.F_SilkS]
allgfx = {fp.GetReference(): silkgfx(fp) for fp in b.GetFootprints()}
hidden = []
for fp in sorted(b.GetFootprints(), key=lambda f: -f.GetCourtyard(pcbnew.F_CrtYd).BBox().GetWidth()):
    ref = fp.Reference(); val = fp.Value()
    val.SetLayer(pcbnew.F_Fab); 
    ref.SetLayer(pcbnew.F_SilkS); ref.SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8))); ref.SetTextThickness(mm(0.15)); ref.SetKeepUpright(True)
    if fp.GetReference().startswith("H"): ref.SetVisible(False); continue
    cy = box(fp.GetCourtyard(pcbnew.F_CrtYd).BBox()); cx, cyy = (cy[0] + cy[2]) / 2, (cy[1] + cy[3]) / 2
    n = len(fp.GetReference()); tw, th = 0.72 * n + 0.2, 1.0
    cands = []
    for off in (0.0, 0.5, 1.0):
        cands += [(cx, cy[1] - th / 2 - 0.1 - off, 0), (cx, cy[3] + th / 2 + 0.1 + off, 0), (cy[0] - tw / 2 - 0.15 - off, cyy, 0), (cy[2] + tw / 2 + 0.15 + off, cyy, 0),
                  (cy[0] - th / 2 - 0.1 - off, cyy, 90), (cy[2] + th / 2 + 0.1 + off, cyy, 90)]
    ok = False
    for x, y, rot in cands:
        w, h = (tw, th) if rot == 0 else (th, tw)
        bx = (x - w / 2, y - h / 2, x + w / 2, y + h / 2)
        if bx[0] < OX + 0.6 or bx[1] < OY + 0.6 or bx[2] > OX + 99.4 or bx[3] > OY + 79.4: continue
        if any(hit(bx, o) for o in obst) or any(hit(bx, o) for o in placed): continue
        if any(hit(bx, o) for r, gl in allgfx.items() for o in gl): continue
        ref.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y))); ref.SetTextAngleDegrees(rot); ref.SetVisible(True); placed.append(bx); ok = True; break
    if not ok:
        ref.SetLayer(pcbnew.F_Fab); ref.SetPosition(fp.GetPosition()); hidden.append(fp.GetReference())
def label(txt, x, y, size=1.0, rot=0):
    w, h = 0.9 * size * len(txt), size * 1.3
    if rot: w, h = h, w
    bx = (OX + x - w / 2, OY + y - h / 2, OX + x + w / 2, OY + y + h / 2)
    if any(hit(bx, o) for o in obst) or any(hit(bx, o) for o in placed) or any(hit(bx, o) for r, gl in allgfx.items() for o in gl): print("label skipped", txt); return
    t = pcbnew.PCB_TEXT(b); t.SetText(txt); t.SetLayer(pcbnew.F_SilkS); t.SetPosition(pcbnew.VECTOR2I(mm(OX + x), mm(OY + y)))
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size))); t.SetTextThickness(mm(0.15 if size <= 1.0 else 0.2)); t.SetTextAngleDegrees(rot); b.Add(t); placed.append(bx)
if len(sys.argv) > 2:
    label("Capsule main v2", 76, 3.0, 1.2); label("BATT 12V", 12, 10.5, 1.0); label("+", 8.2, 5, 1.0); label("USB DFU", 44, 20.5, 1.0)
    label("HaLow", 86.5, 33.5, 1.0); label("LoRa", 86.5, 61.5, 1.0); label("LTE", 61, 76.5, 1.0); label("GNSS", 11.5, 70.2, 1.0, 0)
    label("MIC 1V8", 8.5, 40.2, 1.0); label("SWD", 36.6, 77.3, 1.0); label("RESET", 16, 77.5, 1.0); label("BOOT", 26.2, 77.5, 1.0)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(pcb, b); print("refs on fab only:", hidden)
