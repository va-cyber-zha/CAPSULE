# Build one JLCPCB panel from the three finished breakouts (copies; the source boards are not touched).
import sys,re,math,json,shutil,subprocess,collections; sys.path.insert(0,'/home/claude/work/kit')
import pcbnew
from sexp import find_block
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
R='/home/claude/work/out/Capsule_HW_v3/'; M=pcbnew.ToMM; F=pcbnew.FromMM
OX,OY=100.0,100.0; GAP=2.0; RAIL=5.0; TAB=3.0
LAY=[('HALOW','halow_v2/capsule_halow_v2',(7.0,0.0)),('LORA','lora_v2/capsule_lora_v2',(53.0,0.0)),('LTE','lte_v2/capsule_lte_v2',(7.0,40.0))]
PW,PH=96.0,92.0
items=[]; polys={}; pads={}; header=None
for name,f,(px,py) in LAY:
    b=pcbnew.LoadBoard(R+f+'.kicad_pcb'); xs=[];ys=[]
    for d in b.GetDrawings():
        if d.GetLayer()==pcbnew.Edge_Cuts:
            for v in (d.GetStart(),d.GetEnd()): xs.append(M(v.x)); ys.append(M(v.y))
    x0,y0=min(xs),min(ys); dx,dy=OX+px-x0,OY+py-y0; mv=pcbnew.VECTOR2I(F(dx),F(dy))
    ps=pcbnew.SHAPE_POLY_SET(); b.GetBoardPolygonOutlines(ps,False); o=ps.Outline(0); polys[name]=Polygon([(M(o.CPoint(i).x)+dx-OX,M(o.CPoint(i).y)+dy-OY) for i in range(o.PointCount())])
    for it in list(b.GetFootprints())+list(b.GetTracks())+list(b.GetDrawings())+list(b.Zones()): it.Move(mv)
    for d in b.GetDrawings():
        if d.GetLayer()==pcbnew.Edge_Cuts: d.SetLayer(pcbnew.User_1)      # original outline kept for reference on User.1
    pads[name]=[(M(q.GetPosition().x)-OX,M(q.GetPosition().y)-OY,max(M(q.GetBoundingBox().GetWidth()),M(q.GetBoundingBox().GetHeight()))/2) for fp in b.GetFootprints() for q in fp.Pads()]
    tmp=f'/tmp/panel_{name}.kicad_pcb'; pcbnew.SaveBoard(tmp,b); t=open(tmp).read()
    t=re.sub(r'\(net "([^"]+)"\)',lambda m:f'(net "{name}/{m.group(1).lstrip("/")}")',t); t=re.sub(r'\(net_name "([^"]+)"\)',lambda m:f'(net_name "{name}/{m.group(1).lstrip("/")}")',t)
    i=min(k for k in (t.find('\n\t(footprint'),t.find('\n\t(gr_'),t.find('\n\t(segment')) if k>0)
    if header is None: header=t[:i]
    body=t[i:t.rstrip().rfind(')')]; items.append(body)
    print(name,'placed at',(px,py),'size',[round(v,2) for v in polys[name].bounds])
panel=box(0,0,PW,PH); boards=unary_union(list(polys.values()))
slot=unary_union([p.buffer(GAP,join_style=2) for p in polys.values()]).difference(boards).intersection(panel)
# tabs: straight board edges, >=5 mm from corners, as far as possible from any pad; every board gets tabs on at least three sides where a neighbour (rail, waste or board) exists
tabs=[]; bites=[]
def edge_candidates(name):
    p=polys[name]; c=list(p.exterior.coords); out=[]
    for a,b_ in zip(c,c[1:]):
        L=math.dist(a,b_)
        if L<14: continue
        ux,uy=(b_[0]-a[0])/L,(b_[1]-a[1])/L; nx,ny=uy,-ux          # outward normal for a clockwise ring; test both
        for s in [x for x in [L*0.25,L*0.5,L*0.75] if 6<=x<=L-6]:
            m=(a[0]+ux*s,a[1]+uy*s)
            for sg in (1,-1):
                q=(m[0]+sg*nx*(GAP+0.5),m[1]+sg*ny*(GAP+0.5))
                if not p.contains(Point(m[0]+sg*nx*0.2,m[1]+sg*ny*0.2)) and panel.contains(Point(q)):
                    clr=min(math.dist(m,(x,y))-r for x,y,r in pads[name]); out.append((clr,m,(ux,uy),(sg*nx,sg*ny),(a,b_)))
    return out
for name in polys:
    cand=sorted(edge_candidates(name),key=lambda c:-c[0]); used=collections.Counter(); n=0
    for clr,m,u,nrm,edge in cand:
        if used[edge]>=1 or clr<2.0: continue
        if any(math.dist(m,t[1])<8 for t in tabs): continue
        used[edge]+=1; n+=1; tabs.append((name,m,u,nrm,clr))
        if n>=4: break
    print(name,'tabs',[(round(t[1][0],1),round(t[1][1],1),'pad clearance %.1f'%t[4]) for t in tabs if t[0]==name])
tabpoly=[]
for name,m,u,nrm,clr in tabs:
    a=(m[0]-u[0]*TAB/2-nrm[0]*0.3,m[1]-u[1]*TAB/2-nrm[1]*0.3); b_=(m[0]+u[0]*TAB/2-nrm[0]*0.3,m[1]+u[1]*TAB/2-nrm[1]*0.3)
    c=(b_[0]+nrm[0]*(GAP+0.6),b_[1]+nrm[1]*(GAP+0.6)); d=(a[0]+nrm[0]*(GAP+0.6),a[1]+nrm[1]*(GAP+0.6)); tabpoly.append(Polygon([a,b_,c,d]))
    for k in range(-2,3):          # mouse bites: 0.5 mm holes, 0.75 mm pitch, 0.2 mm inside the board edge
        bites.append((m[0]+u[0]*k*0.75-nrm[0]*0.2,m[1]+u[1]*k*0.75-nrm[1]*0.2))
        ox_,oy_=m[0]+u[0]*k*0.75+nrm[0]*(GAP+0.2),m[1]+u[1]*k*0.75+nrm[1]*(GAP+0.2)
        if boards.contains(Point(ox_,oy_)): bites.append((ox_,oy_))          # far end lands on a neighbouring board: perforate that side too
shape=panel.difference(slot.difference(unary_union(tabpoly)))
shape=shape.buffer(0)
geoms=list(shape.geoms) if shape.geom_type=='MultiPolygon' else [shape]
print('panel pieces',len(geoms),[round(g.area) for g in geoms],'holes',[len(g.interiors) for g in geoms])
main_=max(geoms,key=lambda g:g.area)
txt=header+''.join(items)+'\n)\n'; out=R+'panel/capsule_breakouts_panel.kicad_pcb'; open(out,'w').write(txt)
shutil.copy(R+'lte_v2/capsule_lte_v2.kicad_pro',R+'panel/capsule_breakouts_panel.kicad_pro'); shutil.copy(R+'lte_v2/capsule_lte_v2.kicad_dru',R+'panel/capsule_breakouts_panel.kicad_dru')
shutil.copy(R+'lte_v2/fp-lib-table',R+'panel/fp-lib-table'); shutil.copy(R+'lte_v2/sym-lib-table',R+'panel/sym-lib-table')
b=pcbnew.LoadBoard(out)
def V(x,y): return pcbnew.VECTOR2I(F(OX+x),F(OY+y))
def ring(coords):
    c=[(round(x,4),round(y,4)) for x,y in coords]
    # merge collinear points
    o=[c[0]]
    for i in range(1,len(c)-1):
        a,b_,d=o[-1],c[i],c[i+1]
        if abs((b_[0]-a[0])*(d[1]-a[1])-(b_[1]-a[1])*(d[0]-a[0]))>1e-7: o.append(b_)
    o.append(c[-1])
    for a,b_ in zip(o,o[1:]):
        if a==b_: continue
        s=pcbnew.PCB_SHAPE(b); s.SetShape(pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(*a)); s.SetEnd(V(*b_)); s.SetLayer(pcbnew.Edge_Cuts); s.SetWidth(F(0.1)); b.Add(s)
for g in geoms:
    ring(g.exterior.coords)
    for it in g.interiors: ring(it.coords)
def npth(x,y,d,ref):
    fp=pcbnew.FOOTPRINT(b); fp.SetReference(ref); fp.SetValue('NPTH %.1f'%d); fp.SetPosition(V(x,y)); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    pd=pcbnew.PAD(fp); pd.SetAttribute(pcbnew.PAD_ATTRIB_NPTH); pd.SetShape(pcbnew.F_Cu,pcbnew.PAD_SHAPE_CIRCLE); pd.SetSize(pcbnew.F_Cu,pcbnew.VECTOR2I(F(d),F(d))); pd.SetDrillSize(pcbnew.VECTOR2I(F(d),F(d))); pd.SetLayerSet(pcbnew.PAD.UnplatedHoleMask()); pd.SetPosition(V(x,y)); fp.Add(pd)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_BOARD_ONLY); b.Add(fp)
for i,(x,y) in enumerate(bites): npth(x,y,0.5,f'MB{i+1}')
for i,(x,y) in enumerate([(2.5,5.0),(2.5,PH-5.0),(PW-2.5,5.0)]): npth(x,y,2.0,f'TH{i+1}')
def fid(x,y,ref):
    fp=pcbnew.FOOTPRINT(b); fp.SetReference(ref); fp.SetValue('Fiducial'); fp.SetPosition(V(x,y)); fp.Reference().SetVisible(False); fp.Value().SetVisible(False)
    pd=pcbnew.PAD(fp); pd.SetAttribute(pcbnew.PAD_ATTRIB_SMD); pd.SetShape(pcbnew.F_Cu,pcbnew.PAD_SHAPE_CIRCLE); pd.SetSize(pcbnew.F_Cu,pcbnew.VECTOR2I(F(1.0),F(1.0))); ls=pcbnew.LSET(); ls.AddLayer(pcbnew.F_Cu); ls.AddLayer(pcbnew.F_Mask); pd.SetLayerSet(ls); pd.SetLocalSolderMaskMargin(F(0.5)); pd.SetPosition(V(x,y)); fp.Add(pd)
    fp.SetAttributes(pcbnew.FP_EXCLUDE_FROM_BOM|pcbnew.FP_EXCLUDE_FROM_POS_FILES|pcbnew.FP_BOARD_ONLY); b.Add(fp)
for i,(x,y) in enumerate([(2.5,12.0),(2.5,PH-12.0),(PW-2.5,PH-12.0)]): fid(x,y,f'FID{i+1}')
for txt_,x,y,rot in (('CAPSULE BREAKOUTS PANEL v2  2026-12-17  JLC04161H-7628 1.6mm ENIG',PW-2.5,PH/2+8,90),('HALOW v2 + LORA v2 + LTE v2  -  rails are waste',2.5,PH/2,90)):
    d=pcbnew.PCB_TEXT(b); d.SetText(txt_); d.SetLayer(pcbnew.F_SilkS); d.SetPosition(V(x,y)); d.SetTextSize(pcbnew.VECTOR2I(F(1.0),F(1.0))); d.SetTextThickness(F(0.15)); d.SetTextAngleDegrees(rot); b.Add(d)
pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(out,b)
rep=out.replace('.kicad_pcb','-drc.json'); subprocess.run(['kicad-cli','pcb','drc','--format','json','--severity-all','--units','mm','-o',rep,out],capture_output=True)
d=json.load(open(rep)); print('PANEL DRC',dict(collections.Counter((v['severity'],v['type']) for v in d['violations'])),'unconnected',len(d['unconnected_items']))
for v in d['violations'][:12]:
    if v['severity']=='error': print('  ',v['type'],v['description'][:80],' ; '.join(i['description'][:40] for i in v['items']),round(v['items'][0]['pos']['x']-100,1),round(v['items'][0]['pos']['y']-100,1))
json.dump(dict(size=(PW,PH),layout=[(n,p) for n,_,p in LAY],tabs=[(t[0],round(t[1][0],2),round(t[1][1],2),round(t[4],2)) for t in tabs],bites=len(bites)),open('/home/claude/work/panel.json','w'))
