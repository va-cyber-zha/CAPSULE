# Apply routes.json to the placed board, add pours, fill zones, save.
import pcbnew, json, sys
SRC, ROUTES, OUT = sys.argv[1:4]
OX, OY, W, H = 100.0, 100.0, 100.0, 80.0
mm = pcbnew.FromMM
b = pcbnew.LoadBoard(SRC); d = json.load(open(ROUTES))
L = [pcbnew.F_Cu, pcbnew.B_Cu]
for s in d["segs"]:
    net = b.FindNet(s["net"])
    for a, c in zip(s["pts"], s["pts"][1:]):
        t = pcbnew.PCB_TRACK(b); t.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1]))); t.SetEnd(pcbnew.VECTOR2I(mm(c[0]), mm(c[1])))
        t.SetWidth(mm(s["w"])); t.SetLayer(L[s["layer"]]); t.SetNet(net); b.Add(t)
for v in d["vias"]:
    via = pcbnew.PCB_VIA(b); via.SetPosition(pcbnew.VECTOR2I(mm(v["x"]), mm(v["y"]))); via.SetViaType(pcbnew.VIATYPE_THROUGH)
    via.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu); via.SetDrill(mm(v["drill"]))
    try: via.SetWidth(pcbnew.F_Cu, mm(v["d"]))
    except TypeError: via.SetWidth(mm(v["d"]))
    via.SetNet(b.FindNet(v["net"])); b.Add(via)
def zone(netname, layer, rect, prio=0, name="", clr=0.25, thermal=True):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(b.FindNet(netname)); z.SetAssignedPriority(prio)
    o = z.Outline(); o.NewOutline(); x0, y0, x1, y1 = rect
    for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]: o.Append(mm(OX + x), mm(OY + y))
    z.SetMinThickness(mm(0.25)); z.SetLocalClearance(mm(clr)); z.SetZoneName(name)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL if thermal else pcbnew.ZONE_CONNECTION_FULL)
    z.SetThermalReliefGap(mm(0.25)); z.SetThermalReliefSpokeWidth(mm(0.4))
    z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z); return z
zone("VBAT_LTE", pcbnew.In2_Cu, d["island"], prio=1, name="VBAT_LTE island (L3)", clr=0.3, thermal=False)
zone("GND", pcbnew.F_Cu, (0, 0, W, H), name="GND pour (L1)", clr=0.3)
zone("GND", pcbnew.B_Cu, (0, 0, W, H), name="GND pour (L4)", clr=0.3)
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(OUT, b)
print("tracks", len(b.GetTracks()))
