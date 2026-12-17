# Section-10 acceptance measurements taken from the board files (not from the layout scripts)
import sys,json,math,collections; sys.path.insert(0,'/home/claude/work/kit')
import pcbnew
R='/home/claude/work/out/Capsule_HW_v3/'; M=pcbnew.ToMM; out={}
def load(f): return pcbnew.LoadBoard(R+f)
def padxy(b,ref,num):
    p=[q for q in b.FindFootprintByReference(ref).Pads() if q.GetNumber()==num][0]; return (M(p.GetPosition().x),M(p.GetPosition().y)),p
def edge_gap(p1,p2):
    a=p1.GetBoundingBox(); c=p2.GetBoundingBox()
    dx=max(0,M(max(a.GetX(),c.GetX())-min(a.GetRight(),c.GetRight()))); dy=max(0,M(max(a.GetY(),c.GetY())-min(a.GetBottom(),c.GetBottom()))); return round(math.hypot(dx,dy),2)
b=load('main_v3/capsule_main_v3.kicad_pcb'); ox=oy=100.0
tr=collections.defaultdict(list); vias=collections.defaultdict(list)
for t in b.GetTracks():
    if t.Type()==pcbnew.PCB_VIA_T: vias[t.GetNetname()].append((M(t.GetPosition().x),M(t.GetPosition().y),M(t.GetDrill()),M(t.GetWidth(pcbnew.F_Cu))))
    else: tr[t.GetNetname()].append((b.GetLayerName(t.GetLayer()),M(t.GetLength()),M(t.GetWidth())))
rows=[]
# 6 switch nodes
for U,L in (('U2','L1'),('U3','L2'),('U4','L3')):
    net=[n for n in {q.GetNetname() for q in b.FindFootprintByReference(U).Pads()}&{q.GetNetname() for q in b.FindFootprintByReference(L).Pads()} if 'SW' in n][0]
    sw=[q for q in b.FindFootprintByReference(U).Pads() if q.GetNetname()==net][0]; lp=[q for q in b.FindFootprintByReference(L).Pads() if q.GetNetname()==net][0]
    d=math.dist((M(sw.GetPosition().x),M(sw.GetPosition().y)),(M(lp.GetPosition().x),M(lp.GetPosition().y)))
    rows.append(('6 switch node',net,f"layers {sorted({l for l,_,_ in tr[net]})}, vias {len(vias[net])}, pin-to-inductor pad centres {d:.2f} mm, pad edge gap {edge_gap(sw,lp)} mm, track length {sum(l for _,l,_ in tr[net]):.1f} mm, widths {sorted({w for _,_,w in tr[net]})}"))
# 7 input caps
for U,vin,gnd,caps in (('U2','3','1',['C1','C3']),('U3','3','1',['C9','C52']),('U4',None,None,['C12'])):
    fp=b.FindFootprintByReference(U)
    for C in caps:
        cf=b.FindFootprintByReference(C); res=[]
        for cp in cf.Pads():
            same=[q for q in fp.Pads() if q.GetNetname()==cp.GetNetname()]
            if same: res.append(f"{cp.GetNetname()}: {min(edge_gap(cp,q) for q in same)} mm edge-to-edge to {U} pin {min(same,key=lambda q:edge_gap(cp,q)).GetNumber()}")
        rows.append(('7 input cap',f'{C} at {U}','; '.join(res)))
# 8 converter GND vias
for U in ('U2','U3','U4'):
    for q in b.FindFootprintByReference(U).Pads():
        if q.GetNetname()=='GND':
            x,y=M(q.GetPosition().x),M(q.GetPosition().y); n=[round(math.dist((x,y),(vx,vy)),2) for vx,vy,_,_ in vias['GND'] if math.dist((x,y),(vx,vy))<=2.5]
            rows.append(('8 converter GND',f'{U} pin {q.GetNumber()}',f"{len([d for d in n if d<=2.0])} GND vias within 2.0 mm, {len(n)} within 2.5 mm (distances {sorted(n)})"))
# 9 crystal
for net,pin in (('/LSE_IN','3'),('/LSE_OUT','4')):
    (ux,uy),_=padxy(b,'U1',pin); yp=[q for q in b.FindFootprintByReference('Y1').Pads() if q.GetNetname()==net][0]
    rows.append(('9 crystal',net,f"U1.{pin} to Y1 pad centre {math.dist((ux,uy),(M(yp.GetPosition().x),M(yp.GetPosition().y))):.2f} mm, track {sum(l for _,l,_ in tr[net]):.2f} mm on {sorted({l for l,_,_ in tr[net]})}, vias {len(vias[net])}"))
yb=b.FindFootprintByReference('Y1').GetBoundingBox(False,False); under=collections.Counter()
for t in b.GetTracks():
    if t.Type()!=pcbnew.PCB_VIA_T and yb.Contains(t.GetStart()) or (t.Type()!=pcbnew.PCB_VIA_T and yb.Contains(t.GetEnd())): under[(b.GetLayerName(t.GetLayer()),t.GetNetname())]+=1
rows.append(('9 crystal','copper inside Y1 body outline',str(dict(under))))
# 11 load switches
for U in ('U6','U7','U8'):
    fp=b.FindFootprintByReference(U); nets={q.GetNumber():q.GetNetname() for q in fp.Pads()}
    ct=nets['4']; ctp=[(f.GetReference(),q.GetNumber()) for f in b.GetFootprints() for q in f.Pads() if q.GetNetname()==ct and f.GetReference()!=U]
    rows.append(('11 load switch',U,f"CT net {ct} -> {ctp}; QOD (pin 5) net {nets['5']} == VOUT (pin 6) net {nets['6']}: {nets['5']==nets['6']}; ON net {nets['3']}"))
# 12 L2 plane
inl=[t for t in b.GetTracks() if t.Type()!=pcbnew.PCB_VIA_T and t.GetLayer() in (pcbnew.In1_Cu,pcbnew.In2_Cu)]
for z in b.Zones():
    if z.GetIsRuleArea(): continue
    for l in z.GetLayerSet().Seq():
        if l in (pcbnew.In1_Cu,pcbnew.In2_Cu):
            poly=z.GetFilledPolysList(l); rows.append(('12 planes',f"{b.GetLayerName(l)} zone '{z.GetZoneName()}' net {z.GetNetname()}",f"filled islands {poly.OutlineCount()}, area {poly.Area()/1e12:.0f} mm2, holes {sum(poly.HoleCount(i) for i in range(poly.OutlineCount()))}"))
rows.append(('12 planes','tracks on In1/In2',str(len(inl))))
# 17 limits
allv=[v for vs in vias.values() for v in vs]; allt=[t for ts in tr.values() for t in ts]
rows.append(('17 limits','main',f"min track {min(w for _,_,w in allt):.3f} mm, min via drill {min(v[2] for v in allv):.2f} mm, min via pad {min(v[3] for v in allv):.2f} mm (annular {(min(v[3]-v[2] for v in allv))/2:.3f} mm), vias {len(allv)}, GND vias {len(vias['GND'])}, +3V3 vias {len(vias['+3V3'])}"))
for r in rows: print(' | '.join(r))
json.dump(rows,open('/home/claude/work/checks_main.json','w'),indent=1)
