import sys,shutil; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew, math
from pcbkit import F,B,MM,mm
R='/home/claude/work/out/Capsule_HW_v3/halow_v2/'; SRC='/home/claude/work/src_comms/HaLow_V0.0.2_Finished/Capsule_HaLow.V0.0.3.kicad_pcb'
import re,math
from sexp import find_block
comps,nets=K.netlist(R+'capsule_halow_v2.kicad_sch')
PIN={(r,p):n for n,nodes in nets.items() for r,p in nodes}
b0=pcbnew.LoadBoard(SRC)
def ppos(ref,num):
    for q in b0.FindFootprintByReference(ref).Pads():
        if q.GetNumber()==num: v=q.GetPosition(); return (MM(v.x),MM(v.y))
bridges=[('/HALOW_SCK',ppos('R3','1'),ppos('R3','2')),('/HALOW_MOSI',ppos('R4','1'),ppos('R4','2'))]; j12=[ppos('J1','1'),ppos('J1','2')]; jy={n:ppos('J1',n)[1] for n in ('1','3','5')}
DEAD={'/VBAT','/HALOW_EN','/HALOW_L1','/HALOW_L2','/HALOW_VINA','/HALOW_TRST'}; REMOVE={'U1','L1','C1','C2','C3','R1','R2','R3','R4','R14'}
t=open(SRC).read(); out=['(kicad_pcb']; pos=len('(kicad_pcb'); ndel=0
while True:
    k=t.find('(',pos)
    if k<0: break
    blk=find_block(t,k); pos=k+len(blk); kind=re.match(r'\((\w+)',blk).group(1); keep=True
    if kind=='footprint':
        if re.search(r'\(property "Reference" "([^"]+)"',blk).group(1) in REMOVE: keep=False
    elif kind in('segment','via','arc'):
        m=re.search(r'\(net "([^"]*)"\)',blk); n=m.group(1) if m else ''
        if n in DEAD: keep=False
        elif kind=='segment' and n in('GND','/+3V3_HALOW') and '(layer "B.Cu")' in blk: keep=False
        elif kind=='segment' and n=='GND':
            ends=[tuple(map(float,e)) for e in re.findall(r'\((?:start|end) ([\-\d.]+) ([\-\d.]+)\)',blk)]
            if any(math.hypot(e[0]-q[0],e[1]-q[1])<1.3 for e in ends for q in j12): keep=False
    elif kind=='gr_poly' and '(layer "B.Cu")' in blk and '(net ' in blk: keep=False
    elif kind=='gr_text':
        m=re.match(r'\(gr_text "([^"]*)"',blk); a=re.search(r'\(at ([\-\d.]+) ([\-\d.]+)',blk); txt=m.group(1); y=float(a.group(2)); x=float(a.group(1))
        if x<116:
            new=None
            if txt.strip()=='GND' and abs(y-jy['1'])<1.4: new='+3V3'
            elif txt.strip()=='VBAT': new='GND'
            elif txt.strip()=='HALW_EN': new='NC'
            elif txt.strip()=='V_Bat': new='+3V3'
            if new: blk=blk.replace(f'(gr_text "{txt}"',f'(gr_text "{new}"',1); print('label',repr(txt),'->',new,'@',x,y)
        if 'CAPSULE_HaLow' in txt: blk=blk.replace(f'(gr_text "{txt}"','(gr_text "CAPSULE HaLow v2"',1)
    if keep: out.append(blk)
    else: ndel+=1
t2="\n".join(out)+"\n)\n"
for a,c in (('(net "/+3V3_HALOW")','(net "+3V3_HALOW")'),('(net "/HALOW_SPI_CLK")','(net "/HALOW_SCK")'),('(net "/HALOW_SPI_MOSI")','(net "/HALOW_MOSI")'),('(name "Ground_Pour")','(name "pour GND F")'),('(name "L2_GND")','(name "pour L2_GND")'),('(name "L3_3V3")','(name "pour L3_3V3")')): t2=t2.replace(a,c)
open('/tmp/halow_pre.kicad_pcb','w').write(t2); del b0
shutil.copy(R+'capsule_halow_v2.kicad_pro','/tmp/halow_pre.kicad_pro')
b=pcbnew.LoadBoard('/tmp/halow_pre.kicad_pcb')
for n in nets:
    if not b.FindNet(n): b.Add(pcbnew.NETINFO_ITEM(b,n))
for net,a,c in bridges:
    tr=pcbnew.PCB_TRACK(b); tr.SetStart(pcbnew.VECTOR2I(mm(a[0]),mm(a[1]))); tr.SetEnd(pcbnew.VECTOR2I(mm(c[0]),mm(c[1]))); tr.SetWidth(mm(0.3)); tr.SetLayer(F); tr.SetNet(b.FindNet(net)); b.Add(tr)
for f in b.GetFootprints():
    ref=f.GetReference()
    if ref not in comps: continue
    c=comps[ref]; f.SetValue(c['value']); f.SetPath(pcbnew.KIID_PATH(f"{c['sheetpath']}{c['tstamp']}")); lib,name=c['fp'].split(':'); f.SetFPID(pcbnew.LIB_ID(lib,name))
    a=f.GetAttributes()&~pcbnew.FP_DNP
    f.SetAttributes(a|pcbnew.FP_DNP|pcbnew.FP_EXCLUDE_FROM_POS_FILES if c['dnp'] else a)
    for fl in f.GetFields():
        if fl.GetName()=='Description': fl.SetText('')
    for pad in f.Pads():
        n=PIN.get((ref,pad.GetNumber())); pad.SetNet(b.FindNet(n) if n else b.FindNet(""))
p=K.PCB(b,44,38,100.0,100.0,comps,nets); p.PIN=PIN; p.out=R+'capsule_halow_v2.kicad_pcb'; p.outline_pts=[(0,0),(44,0),(44,38),(0,38)]
# new parts: nearest legal spot to the wanted position (pads clear of existing copper and vias)
for r in ('H1','H2'): p.fp[r].SetAttributes(pcbnew.FP_BOARD_ONLY|pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES)
for f in b.GetFootprints():
    for g in f.GraphicalItems():
        if g.GetLayer()==pcbnew.F_SilkS and isinstance(g,pcbnew.PCB_TEXT): g.SetLayer(pcbnew.F_Fab)
        elif g.GetLayer()==pcbnew.B_SilkS and isinstance(g,pcbnew.PCB_TEXT): g.SetLayer(pcbnew.B_Fab)
p.rasterize(); W=[]
for i,x in enumerate((36.3,35.2,34.1,33.0,31.9,30.8)): W.append((f'R{17+i}',x,12.3,90,'F'))
for i,y in enumerate((24.82,23.72,22.62)): W.append((f'R{23+i}',22.8,y,180,'F'))
W+=[('R16',39.5,15.6,90,'F'),('R26',23.0,18.3,0,'F'),('R27',26.0,30.4,180,'F'),('R28',28.2,30.4,180,'F'),('R29',30.4,30.0,180,'F')]
W+=[(f'TP{i+1}',x,33.4,0,'F') for i,x in enumerate((20.5,22.8,25.1,27.4,29.7))]
W+=[('C4',29.6,11.8,0,'B'),('C5',36.2,22.6,90,'B'),('C6',26.0,10.0,0,'B')]
for ref,x,y,rot,sd in W: print(ref,p.place_free(ref,x,y,rot,sd,clear=0.22),end=' ')
print(); p.sync_fields()
p.rasterize()
for n in ('GND','+3V3_HALOW'): p.fanout(n,w=0.3)
todo=[n for n in p.NET if n not in('GND','+3V3_HALOW')]
for n in sorted(todo): p.route(n,w=0.2,quiet=False)
S=pcbnew.F_SilkS
for g in b.GetDrawings():
    if isinstance(g,pcbnew.PCB_TEXT) and g.GetLayer() in (pcbnew.F_SilkS,pcbnew.B_SilkS) and g.GetTextThickness()<mm(0.15): g.SetTextThickness(mm(0.15))
p.text('CAPSULE HaLow v2  2026-12-17',14.5,36.6,0.8,S); p.text('FITS MAIN v3 ONLY',14.5,35.2,0.9,S); p.text('ONE REFLOW ONLY, PEAK 246C MAX',24,33.0,0.8,pcbnew.B_SilkS)
p.text('HEADER J1 ON THIS (BOTTOM) SIDE - FITS MAIN v3 ONLY',23,36.6,0.8,pcbnew.B_SilkS)

print('silk',p.silk_refs(hide=()))
p.fill(); print('deleted tracks',ndel,'fail',p.fail); p.drc(show=4)
