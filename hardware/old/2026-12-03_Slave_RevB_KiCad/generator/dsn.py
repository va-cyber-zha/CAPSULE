import sys,math,re; sys.path+=["/home/claude/pcb","/home/claude/sch"]
import io,contextlib
with contextlib.redirect_stderr(io.StringIO()):
    import build_pcb as B
from design import N
S=1000
def X(v): return round(v*S)
def Y(v): return round(-v*S)
LAY=["F.Cu","In1.Cu","In2.Cu","B.Cu"]
ROUTE_EXCLUDE={"GND"}
pstacks={}
def padstack(p):
    w,h=round(p['w'],4),round(p['h'],4)
    if p['ptype']=="smd": layers=["F.Cu"]
    else: layers=LAY
    if p['shape'] in("circle",) or (p['shape']=="oval" and abs(w-h)<1e-6):
        name=f"Round[{'T' if len(layers)==1 else 'A'}]Pad_{X(w)}_um"
        shp="".join(f"(shape (circle {l} {X(w)}))" for l in layers)
    elif p['shape']=="oval":
        name=f"Oval[{'T' if len(layers)==1 else 'A'}]Pad_{X(w)}x{X(h)}_um"
        if w>h: d=h; a=(w-h)/2; seg=f"{X(-a)} 0 {X(a)} 0"
        else: d=w; a=(h-w)/2; seg=f"0 {X(-a)} 0 {X(a)}"
        shp="".join(f"(shape (path {l} {X(d)} {seg}))" for l in layers)
    else:
        name=f"Rect[{'T' if len(layers)==1 else 'A'}]Pad_{X(w)}x{X(h)}_um"
        shp="".join(f"(shape (rect {l} {X(-w/2)} {X(-h/2)} {X(w/2)} {X(h/2)}))" for l in layers)
    pstacks[name]=f'(padstack "{name}" {shp} (attach off))'
    return name
# one image per component, pins in absolute-relative coords (rotation already applied)
comp={}
for p in B.ABSPADS:
    comp.setdefault(p['ref'],[]).append(p)
images=[];places=[];keepouts=[]
for ref,ps in comp.items():
    cx=B.OX+B.PL[ref][0] if ref in B.PL else None
    cx,cy=(B.OX+B.PL[ref][0],B.OY+B.PL[ref][1]) if ref in B.PL else (ps[0]['x'],ps[0]['y'])
    pins=[];seen={}
    for p in ps:
        if p['ptype']=="np_thru_hole":
            r=p['w']/2+0.2; keepouts.append(f'(keepout "" (circle signal {X(2*r)} {X(p["x"])} {Y(p["y"])}))'); continue
        num=p['num'] or "~"
        k=num; seen[k]=seen.get(k,0)+1
        pid=num if seen[k]==1 else f"{num}@{seen[k]-1}"
        pins.append(f'(pin "{padstack(p)}" "{pid}" {X(p["x"]-cx)} {Y(p["y"]-cy)})')
        p['pid']=pid
    images.append(f'(image "IMG_{ref}" {" ".join(pins)})')
    places.append(f'(component "IMG_{ref}" (place "{ref}" {X(cx)} {Y(cy)} front 0))')
VIA="Via[0-3]_600:300_um"
pstacks[VIA]=f'(padstack "{VIA}" '+"".join(f"(shape (circle {l} 600))" for l in LAY)+' (attach off))'
VIA8="Via[0-3]_800:400_um"
pstacks[VIA8]=f'(padstack "{VIA8}" '+"".join(f"(shape (circle {l} 800))" for l in LAY)+' (attach off))'
# net classes from project
import json
pro=json.load(open("/home/claude/pcb/slave_board.kicad_pro"))
cls={c["name"]:c for c in pro["net_settings"]["classes"]}
import fnmatch
def cls_of(n):
    for pp in pro["net_settings"]["netclass_patterns"]:
        if fnmatch.fnmatchcase(n,pp["pattern"]): return pp["netclass"]
    return "Default"
nets=[];members={}
for n,pl in N.items():
    if n in ROUTE_EXCLUDE: continue
    pins=[]
    for p in B.ABSPADS:
        if p['net']==n and p['ptype']!="np_thru_hole": pins.append(f'"{p["ref"]}"-"{p["pid"]}"')
    if len(pins)<2: continue
    nets.append(f'(net "{n}" (pins {" ".join(pins)}))'); members.setdefault(cls_of(n),[]).append(n)
classes=[]
for c,ns in members.items():
    k=cls[c]; via=VIA8 if k["via_diameter"]>=0.8 else VIA
    classes.append(f'(class "{c}" {" ".join(chr(34)+n+chr(34) for n in ns)} (circuit (use_via "{via}")) (rule (width {X(k["track_width"])}) (clearance {X(k["clearance"])})))')
wiring=[]
for (a,b,c,d,w,ly,n) in B.SEGS: wiring.append(f'(wire (path {ly} {X(w)} {X(a)} {Y(b)} {X(c)} {Y(d)}) (type protect))')
for (x,y,n) in B.VIAS: wiring.append(f'(via "{VIA}" {X(x)} {Y(y)} (type protect))')
x0,y0,x1,y1=B.OX,B.OY,B.OX+B.BW,B.OY+B.BH
dsn=f'''(pcb "slave_board.dsn"
 (parser (string_quote ") (space_in_quoted_tokens on) (host_cad "KiCad's Pcbnew") (host_version "10.0"))
 (resolution um 10)
 (unit um)
 (structure
  (layer F.Cu (type signal) (property (index 0)))
  (layer In1.Cu (type power) (property (index 1)))
  (layer In2.Cu (type signal) (property (index 2)))
  (layer B.Cu (type signal) (property (index 3)))
  (boundary (path pcb 0 {X(x0)} {Y(y0)} {X(x1)} {Y(y0)} {X(x1)} {Y(y1)} {X(x0)} {Y(y1)} {X(x0)} {Y(y0)}))
  {chr(10).join(keepouts)}
  (via "{VIA}" "{VIA8}")
  (rule (width 200) (clearance 150) (clearance 150 (type default_smd)) (clearance 50 (type smd_smd)))
 )
 (placement
  {chr(10).join(places)}
 )
 (library
  {chr(10).join(images)}
  {chr(10).join(pstacks.values())}
 )
 (network
  {chr(10).join(nets)}
  {chr(10).join(classes)}
 )
 (wiring
  {chr(10).join(wiring)}
 )
)
'''
open("/home/claude/pcb/board.dsn","w").write(dsn); print("nets",len(nets),"images",len(images),"padstacks",len(pstacks))
