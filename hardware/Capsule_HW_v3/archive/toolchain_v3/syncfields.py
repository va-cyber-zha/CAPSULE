# copy Value + BOM fields from the schematic into an existing board (no layout change)
import sys; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew
sch,pcb=sys.argv[1],sys.argv[2]; comps,_=K.netlist(sch); b=pcbnew.LoadBoard(pcb); n=0
for fp in b.GetFootprints():
    c=comps.get(fp.GetReference())
    if not c: continue
    if fp.GetValue()!=c['value']: fp.SetValue(c['value']); n+=1
    have={f.GetName():f for f in fp.GetFields()}
    for k,v in c['fields'].items():
        if k in ('Footprint','Datasheet','Description','Reference','Value'): continue
        if k in have:
            if have[k].GetText()!=v: have[k].SetText(v); n+=1
        elif v:
            f=pcbnew.PCB_FIELD(fp,pcbnew.FIELD_T_USER,k); f.SetText(v); f.SetVisible(False); f.SetLayer(pcbnew.F_Fab); fp.Add(f); n+=1
pcbnew.SaveBoard(pcb,b); print('fields updated',n,pcb.split('/')[-1])
