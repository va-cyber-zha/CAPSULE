# move or blank board-level texts by content; sync Datasheet fields from the schematic. usage: fixsilk.py <pcb> <sch> "text=dx,dy" "text=DEL" ...
import sys; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew
pcb,sch=sys.argv[1],sys.argv[2]; b=pcbnew.LoadBoard(pcb); comps,_=K.netlist(sch); n=0
for a in sys.argv[3:]:
    key,val=a.rsplit('=',1)
    for d in b.GetDrawings():
        if isinstance(d,pcbnew.PCB_TEXT) and d.GetText().strip().startswith(key):
            if val=='DEL': d.SetLayer(pcbnew.User_9) if hasattr(pcbnew,'User_9') else d.SetLayer(pcbnew.Cmts_User); d.SetText(''); n+=1
            else:
                dx,dy=[float(x) for x in val.split(',')]; p=d.GetPosition(); d.SetPosition(pcbnew.VECTOR2I(p.x+pcbnew.FromMM(dx),p.y+pcbnew.FromMM(dy))); n+=1
    for fp in b.GetFootprints():
        if fp.GetReference()==key:
            dx,dy=[float(x) for x in val.split(',')]; r=fp.Reference(); p=r.GetPosition(); r.SetPosition(pcbnew.VECTOR2I(p.x+pcbnew.FromMM(dx),p.y+pcbnew.FromMM(dy))); n+=1
for fp in b.GetFootprints():
    c=comps.get(fp.GetReference())
    if c and 'Datasheet' in c['fields']:
        f=([x for x in fp.GetFields() if x.GetName()=='Datasheet'] or [None])[0]
        if f and f.GetText()!=c['fields']['Datasheet']: f.SetText(c['fields']['Datasheet']); n+=1
pcbnew.SaveBoard(pcb,b); print('changed',n)
