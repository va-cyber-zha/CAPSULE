import math,uuid,re
from sexp import *
import os,importlib
import symlib as CL
D=importlib.import_module(os.environ["DESIGN"])
COMP,N,PIN2NET,POWER_SYM=D.COMP,D.N,D.PIN2NET,D.POWER_SYM
NS=uuid.UUID("6f1c2a4e-0000-4000-8000-0000000c0de2")
def U(*k): return str(uuid.uuid5(NS,"/".join(map(str,k))))
# ---------- library
LIB={}  # full -> dict(maker, pins)
for full in sorted({c["library"]+":"+c["symbol_name"] for c in COMP.values()}|set(POWER_SYM.values())):
    t=CL.get(full); LIB[full]=dict(text=(lambda t:(lambda f:t))(t),pins=pins(t))
def full_of(ref):
    c=COMP[ref]; return f'{c["library"]}:{c["symbol_name"]}'
G=1.27
def snap(v): return round(round(v/G)*G,2)
def rot(px,py,r):
    c=round(math.cos(math.radians(r))); s=round(math.sin(math.radians(r)))
    return px*c-py*s, px*s+py*c
OUTV={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}  # schematic outward vector for (pin angle) after rotation
class Sheet:
    def __init__(s,key,title,paper="A3"):
        s.key=key; s.title=title; s.paper=paper; s.items=[]; s.syms=[]; s.pts={}; s.boxes=[]; s.texts=[]; s.rects=[]
    def place(s,ref,x,y,r=0):
        s.syms.append((ref,snap(x),snap(y),r))
SHEETS={}
POS={}
def place(sheet,ref,x,y,r=0):
    POS[ref]=(sheet.key,snap(x),snap(y),r); sheet.place(ref,x,y,r)
def pin_geo(ref,num=None):
    sk,X,Y,R=POS[ref]; out=[]
    for p in LIB[full_of(ref)]['pins']:
        if num and p['num']!=num: continue
        qx,qy=rot(p['x'],p['y'],R); a=(p['a']+R)%360
        out.append(dict(p,sx=round(X+qx,2),sy=round(Y-qy,2),sa=a))
    return out
def pinpos(ref,num):
    p=pin_geo(ref,num)[0]; return p['sx'],p['sy']
# ---------------- emission
PROJECT=D.PROJECT; ROOT_UUID=U("root")
FONT='(effects (font (size 1.27 1.27))'
def prop(k,v,x,y,a=0,hide=False,just=None):
    j=f" (justify {just})" if just else ""
    h=" (hide yes)" if hide else ""
    return f'(property "{k}" "{v}" (at {x:g} {y:g} {a}){h} {FONT}{j}))'
PWRCOUNT=[0]
def sym_inst(sheetpath,ref,full,x,y,r,value,fields_xy,footprint="",extra={},is_power=False,dnp=False,fang=None,hidev=False,nobom=False):
    lib=LIB[full]; pins_=sorted({p['num'] for p in lib['pins']})
    (rx,ry,rj),(vx,vy,vj)=fields_xy
    fa=fang if fang is not None else ({90:270,270:90}.get(r,0))
    s=[f'(symbol (lib_id "{full}") (at {x:g} {y:g} {r}) (unit 1) (body_style 1) (exclude_from_sim no) (in_bom {"no" if (is_power or nobom) else "yes"}) (on_board {"no" if is_power else "yes"}) (in_pos_files {"no" if (is_power or nobom) else "yes"}) (dnp {"yes" if dnp else "no"}) (uuid "{U("sym",sheetpath,ref)}")',
       prop("Reference",ref,rx,ry,fa,hide=is_power,just=rj),prop("Value",value,vx,vy,fa,just=vj,hide=hidev),
       prop("Footprint",footprint,x,y,0,hide=True),prop("Datasheet","",x,y,0,hide=True),prop("Description","",x,y,0,hide=True)]
    for k,v in extra.items(): s.append(prop(k,v,x,y,0,hide=True))
    for n in pins_: s.append(f'(pin "{n}" (uuid "{U("pin",sheetpath,ref,n)}"))')
    s.append(f'(instances (project "{PROJECT}" (path "{sheetpath}" (reference "{ref}") (unit 1))))')
    s.append(')')
    return "\n".join(s)
def wire(a,b,key):
    return f'(wire (pts (xy {a[0]:g} {a[1]:g}) (xy {b[0]:g} {b[1]:g})) (stroke (width 0) (type default)) (uuid "{U("w",key)}"))'
def label_txt(kind,name,x,y,ang,key):
    just={0:"left bottom",90:"left bottom",180:"right bottom",270:"right bottom"}[ang]
    if kind=="local":
        return f'(label "{name}" (at {x:g} {y:g} {ang}) (fields_autoplaced yes) {FONT} (justify {just})) (uuid "{U("l",key)}"))'
    j={0:"left",90:"left",180:"right",270:"right"}[ang]
    return (f'(global_label "{name}" (shape bidirectional) (at {x:g} {y:g} {ang}) (fields_autoplaced yes) {FONT} (justify {j})) (uuid "{U("g",key)}") '
            f'(property "Intersheetrefs" "${{INTERSHEET_REFS}}" (at {x:g} {y:g} 0) {FONT} (justify {j}) (hide yes))))')
def text_w(name,glob): return 1.0*len(name)+ (4.0 if glob else 1.0)
def symbbox(ref):
    sk,X,Y,R=POS[ref]; x0,x1,y0,y1=bbox(LIB[full_of(ref)]['text'](0))
    pts=[rot(a,b,R) for a in (x0,x1) for b in (y0,y1)]
    xs=[X+p[0] for p in pts]; ys=[Y-p[1] for p in pts]
    return min(xs),min(ys),max(xs),max(ys)
def emit_sheet(sh,sheetpath,netsheets,report):
    out=[]; conn={}  # point -> net
    boxes=[]
    def claim(pt,net,what):
        pt=(round(pt[0],2),round(pt[1],2))
        if pt in conn and conn[pt]!=net: report.append(f"[{sh.key}] CONFLICT at {pt}: {conn[pt]} vs {net} ({what})")
        conn[pt]=net
    allpins=[]
    for ref,X,Y,R in sh.syms:
        for p in pin_geo(ref):
            p['ref']=ref; allpins.append(p)
    # net pin lists on this sheet (visible pins only, dedupe by position)
    seen={}; vis=[]
    for p in allpins:
        k=(p['ref'],p['sx'],p['sy'])
        if p['hidden'] and p['type']=='no_connect': continue
        net=PIN2NET.get(f"{p['ref']}.{p['num']}")
        if k in seen:
            if seen[k]!=net: report.append(f"[{sh.key}] stacked pins differ {k} {seen[k]} {net}")
            continue
        seen[k]=net
        if p['hidden']: continue
        p['net']=net; vis.append(p)
        claim((p['sx'],p['sy']),net or f"NC:{p['ref']}.{p['num']}","pin")
    for ref,*_ in sh.syms: boxes.append((ref,symbbox(ref)))
    bynet={}
    for p in vis:
        if p['net']: bynet.setdefault(p['net'],[]).append(p)
    direct=set()
    for net,ps in bynet.items():
        if net in POWER_SYM or len(ps)!=2 or len(N[net])!=2: continue
        a,b=ps; ox,oy=OUTV[a['sa']]
        dx,dy=b['sx']-a['sx'],b['sy']-a['sy']
        if (dx==0)==(dy==0): continue
        d=math.hypot(dx,dy); ux,uy=dx/d,dy/d
        if (round(ux),round(uy))!=(ox,oy) or OUTV[b['sa']]!=(-ox,-oy): continue
        # check other points on segment & boxes
        bad=False
        for q in vis:
            if q in (a,b): continue
            if dx==0 and q['sx']==a['sx'] and min(a['sy'],b['sy'])<q['sy']<max(a['sy'],b['sy']): bad=True
            if dy==0 and q['sy']==a['sy'] and min(a['sx'],b['sx'])<q['sx']<max(a['sx'],b['sx']): bad=True
        for r,(x0,y0,x1,y1) in boxes:
            if r in (a['ref'],b['ref']): continue
            mx0,mx1=sorted((a['sx'],b['sx'])); my0,my1=sorted((a['sy'],b['sy']))
            if mx0<x1 and mx1>x0 and my0<y1 and my1>y0: bad=True
        if bad: continue
        direct.add(net); out.append(wire((a['sx'],a['sy']),(b['sx'],b['sy']),(sh.key,net,"direct")))
    lbl_boxes=[]
    # merge adjacent same-net power stubs (same outward direction, 2.54 apart perpendicular)
    stubend={}
    for p in vis:
        if p['net'] and p['net'] not in direct and (p['net'] in POWER_SYM or len(N[p['net']])==2):
            ox,oy=OUTV[p['sa']]; stubend[id(p)]=(round(p['sx']+ox*2.54,2),round(p['sy']+oy*2.54,2),ox,oy)
    skip_sym=set(); vpow=[]
    for p in vis:
        if id(p) not in stubend: continue
        x,y,ox,oy=stubend[id(p)]
        for q in vis:
            if q is p or id(q) not in stubend or q['net']!=p['net'] or id(q) in skip_sym or id(p) in skip_sym: continue
            x2,y2,ox2,oy2=stubend[id(q)]
            if (ox,oy)!=(ox2,oy2): continue
            if (ox!=0 and x==x2 and abs(y-y2)==2.54) or (oy!=0 and y==y2 and abs(x-x2)==2.54):
                # keep symbol on the one nearer the 'up' side (smaller y) / left
                keep,drop=(p,q) if (y,x)<(y2,x2) else (q,p)
                skip_sym.add(id(drop)); out.append(wire(stubend[id(keep)][:2],stubend[id(drop)][:2],(sh.key,keep['ref'],keep['num'],"merge")))
    for p in vis:
        net=p['net']; key=(sh.key,p['ref'],p['num'])
        if net is None:
            if p['type'] in('no_connect',): continue
            out.append(f'(no_connect (at {p["sx"]:g} {p["sy"]:g}) (uuid "{U("nc",*key)}"))'); continue
        if net in direct: continue
        ox,oy=OUTV[p['sa']]; L=2.54
        if net in POWER_SYM and ox==0 and id(p) not in skip_sym:
            for _ in range(3):
                ey=round(p['sy']+oy*L,2)
                clash=[1 for (vx_,vy_,vn) in vpow if vy_==ey and vn!=net and abs(vx_-p['sx'])<0.6*(len(vn)+len(net))]
                if not clash: break
                L+=3.81
            vpow.append((p['sx'],round(p['sy']+oy*L,2),net))
        e=(round(p['sx']+ox*L,2),round(p['sy']+oy*L,2))
        out.append(wire((p['sx'],p['sy']),e,key)); claim(e,net,"stub")
        ang={(1,0):0,(0,-1):90,(-1,0):180,(0,1):270}[(ox,oy)]
        if id(p) in skip_sym: continue
        if net not in POWER_SYM and len(N[net])==2 and any(id(q) in skip_sym for q in bynet.get(net,[])): continue
        if net in POWER_SYM:
            full=POWER_SYM[net]; isg=(net=="GND")
            # rotation so body points outward
            r=({90:0,270:180,180:90,0:270}[ang] if not isg else {270:0,90:180,0:90,180:270}[ang])
            PWRCOUNT[0]+=1; pref=f"#PWR{PWRCOUNT[0]:03d}"
            vj=None; hidev=False
            if ox==0: vx,vy=e[0],(e[1]-3.6 if oy<0 else e[1]+4.2)
            else: vx,vy=e[0]+ox*2.3,e[1]-2.6
            hidev = isg and ox!=0
            out.append(sym_inst(sheetpath,pref,full,e[0],e[1],r,net,((e[0],e[1],None),(round(vx,2),round(vy,2),vj)),is_power=True,hidev=hidev))
        else:
            kind="global" if len(netsheets[net])>1 else "local"
            out.append(label_txt(kind,net,e[0],e[1],ang,key))
            w=text_w(net,kind=="global")
            if ang==0: bb=(e[0],e[1]-1,e[0]+w,e[1]+1)
            elif ang==180: bb=(e[0]-w,e[1]-1,e[0],e[1]+1)
            elif ang==90: bb=(e[0]-1,e[1]-w,e[0]+1,e[1])
            else: bb=(e[0]-1,e[1],e[0]+1,e[1]+w)
            lbl_boxes.append((p['ref'],net,bb))
    # overlap report: labels vs foreign symbol boxes
    for r,net,(a0,b0,a1,b1) in lbl_boxes:
        for r2,(x0,y0,x1,y1) in boxes:
            if r2==r: continue
            if a0<x1 and a1>x0 and b0<y1 and b1>y0: report.append(f"[{sh.key}] label {net} of {r} overlaps {r2}")
    for i,(ra,ba) in enumerate(boxes):
        for rb,bb in boxes[i+1:]:
            if ba[0]<bb[2] and ba[2]>bb[0] and ba[1]<bb[3] and ba[3]>bb[1]: report.append(f"[{sh.key}] symbol {ra} overlaps {rb}")
    # symbols
    for ref,X,Y,R in sh.syms:
        c=COMP[ref]; full=full_of(ref); x0,y0,x1,y1=symbbox(ref)
        if c["library"]=="Capsule" and c["symbol_name"].startswith("Conn_02x"):
            f=((X-3.0,y0-4.5,"left"),(X-6.0,y1+3.5,"left"))
        elif ref.startswith("#FLG"):
            f=((X,Y,None),(X,Y-3.3 if R==0 else Y+4.3,None))
        elif (x1-x0)<(y1-y0)*0.8 and (x1-x0)<8:
            f=((x1+0.8,Y-1.27,"left"),(x1+0.8,Y+1.27,"left"))
        else:
            f=((x0,y0-1.0,"left"),(x0,y1+2.0,"left"))
        extra={k:v for k,v in (c.get("properties") or {}).items()}
        out.append(sym_inst(sheetpath,ref,full,X,Y,R,c["value"],f,footprint=c.get("footprint",""),extra=extra,is_power=ref.startswith("#FLG"),dnp=bool(c.get("dnp")),nobom=bool(c.get("nobom"))))
    for (txt,x,y,size) in sh.texts:
        bold=" (thickness %.3f) (bold yes)"%(size*0.2) if size>=2 else ""
        out.append(f'(text "{txt}" (exclude_from_sim no) (at {x:g} {y:g} 0) (effects (font (size {size} {size}){bold}) (justify left bottom)) (uuid "{U("t",sh.key,txt,x,y)}"))')
    for (x0,y0,x1,y1) in getattr(sh,"frames",[]):  # sh_frames
        out.append(f'(rectangle (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width 0.5) (type solid) (color 132 0 0 1)) (fill (type none)) (uuid "{U("fr",sh.key,x0,y0)}"))')
    for (x0,y0,x1,y1) in sh.rects:
        out.append(f'(rectangle (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width 0.254) (type dash) (color 72 72 160 1)) (fill (type none)) (uuid "{U("r",sh.key,x0,y0)}"))')
    used={full_of(r) for r,*_ in sh.syms}|{POWER_SYM[n] for n in bynet if n in POWER_SYM}
    libtxt="(lib_symbols\n"+"\n".join(LIB[f]['text'](f) for f in sorted(used))+"\n)"
    return libtxt,"\n".join(out)
def sheet_file(sh,libtxt,body,page,sheet_uuid,is_root=False,extra=""):
    tb=f'(title_block (title "{D.TITLE}") (date "{D.DATE}") (rev "{D.REV}") (company "Capstone - acoustic sensing capsule") (comment 1 "{D.COMMENT}"))'
    tail='(sheet_instances (path "/" (page "1")))' if is_root else ""
    return (f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0") (uuid "{sheet_uuid}") (paper "{sh.paper}")\n{tb}\n{libtxt}\n{body}\n{extra}\n{tail}\n(embedded_fonts no)\n)\n')

def row(sh,refs,x,y,dx=10.16):
    for i,r in enumerate(refs): place(sh,r,x+i*dx,y)
def block(sh,title,x0,y0,x1,y1):
    sh.rects.append((x0,y0,x1,y1)); sh.texts.append((title,x0+2,y0+5,2.0))
