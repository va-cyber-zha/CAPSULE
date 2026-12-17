# remove dangling track ends reported by DRC (unused escape stubs), repeat until none; refill zones
import pcbnew, json, sys, subprocess
pcb = sys.argv[1]
for it in range(6):
    subprocess.run(["kicad-cli", "pcb", "drc", "--severity-all", "--format", "json", "-o", "/tmp/drc_d.json", pcb], capture_output=True)
    d = json.load(open("/tmp/drc_d.json"))
    ids = {i["uuid"] for v in d["violations"] if v["type"] == "track_dangling" for i in v["items"]}
    if not ids: break
    b = pcbnew.LoadBoard(pcb); n = 0
    for t in list(b.GetTracks()):
        if t.m_Uuid.AsString() in ids: b.Remove(t); n += 1
    pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(pcb, b); print("removed", n)
