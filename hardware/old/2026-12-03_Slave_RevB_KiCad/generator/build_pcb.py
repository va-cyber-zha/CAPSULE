import sys,re,math,uuid; sys.path+=["/home/claude/pcb","/home/claude/sch"]
from fpgeo import *; from place import *
import layout as LY
from engine import U as SU, ROOT_UUID, POS
from design import COMP,N,PIN2NET
OX,OY=ORG; BW,BH=BOARD
NS=uuid.UUID("12345678-0000-4000-8000-0000000000bb")
def U(*k): return str(uuid.uuid5(NS,"/".join(map(str,k))))
# ---- nets
netnames=["GND"]+sorted(n for n in N if n!="GND")
NID={n:i+1 for i,n in enumerate(netnames)}
SHEETS={s.key:s for s in LY.SHEETLIST}
def rotp(x,y,r):
    c=round(math.cos(math.radians(r)),9); s=round(math.sin(math.radians(r)),9)
    return x*c+y*s, -x*s+y*c
def find_blocks(t,head):
    i=0
    while True:
        k=t.find(head,i)
        if k<0: return
        d=0;j=k
        while True:
            ch=t[j]
            if ch=='"':
                j+=1
                while t[j]!='"': j+= 2 if t[j]=='\\' else 1
            elif ch=='(': d+=1
            elif ch==')':
                d-=1
                if d==0: break
            j+=1
        yield k,j+1; i=j+1
ABSPADS=[]  # (ref,num,net,x,y,w,h,layers_is_smd_top)
def fp_instance(ref,fpfull,cx,cy,rot,value,path=None,sheetname=None,sheetfile=None,board_only=False):
    name=fpfull.split(":")[1]; t=fptext(name)
    t=re.sub(r'\n\t\(version \d+\)|\n\t\(generator "[^"]*"\)|\n\t\(generator_version "[^"]*"\)',"",t)
    t=t.replace(f'(footprint "{name}"',f'(footprint "{fpfull}"',1)
    X,Y=OX+cx,OY+cy
    head=f'\n\t(layer "F.Cu")\n\t(uuid "{U("fp",ref)}")\n\t(at {X:.4f} {Y:.4f}{" "+str(rot) if rot else ""})'
    t=t.replace('\n\t(layer "F.Cu")',head,1)
    if path: t=t.replace("\n\t(attr",f'\n\t(path "{path}")\n\t(sheetname "{sheetname}")\n\t(sheetfile "{sheetfile}")\n\t(attr',1)
    if board_only: t=re.sub(r'\(attr ([^)]*)\)',lambda m:f'(attr {m.group(1)} board_only exclude_from_pos_files exclude_from_bom)',t,1)
    t=re.sub(r'\(property "Reference" "REF\*\*"',f'(property "Reference" "{ref}"',t,1)
    t=re.sub(r'\(property "Value" "[^"]*"',f'(property "Value" "{value}"',t,1)
    # shrink reference silk text
    def fixref(m):
        b=m.group(0); return b.replace("(size 1 1)","(size 0.8 0.8)").replace("(thickness 0.15)","(thickness 0.12)")
    for k,j in list(find_blocks(t,'(property "Reference"'))[:1]:
        t=t[:k]+fixref(re.match(r'.*',t[k:j],re.S))+t[j:]
    # rotate pad & text angles, attach nets
    out=[];last=0
    for k,j in list(find_blocks(t,"(pad ")):
        b=t[k:j]; m=re.match(r'\(pad "([^"]*)" (\w+) (\w+)\s*\(at ([\-\d.]+) ([\-\d.]+)(?: ([\-\d.]+))?\)',b)
        num,ptype,shape,px,py,pa=m.groups(); pa=float(pa or 0)
        b=b[:m.start(4)-4]+f'(at {px} {py} {(pa+rot)%360:g})'+b[m.end():]
        net=PIN2NET.get(f"{ref}.{num}") if num else None
        if net: b=b[:-1]+f'\n\t\t(net {NID[net]} "{net}")\n\t)'
        sz=re.search(r'\(size ([\d.]+) ([\d.]+)\)',b); w,h=map(float,sz.groups())
        ax,ay=rotp(float(px),float(py),rot); tot=(pa+rot)%180
        if round(tot)==90: w,h=h,w
        ABSPADS.append(dict(ref=ref,num=num,net=net,x=X+ax,y=Y+ay,w=w,h=h,smd=(ptype=="smd"),thru=(ptype in("thru_hole","np_thru_hole")),ptype=ptype,shape=shape,drill=float((re.search(r'\(drill (?:oval )?([\d.]+)',b) or [0,0])[1])))
        out.append(t[last:k]); out.append(b); last=j
    out.append(t[last:]); t="".join(out)
    if rot:
        def rotfield(m): 
            a=float(m.group(3) or 0); return f'(at {m.group(1)} {m.group(2)} {(a+rot)%360:g})'
        # property/fp_text positions: rotate angle only (positions are relative)
        for hd in ('(property ','(fp_text '):
            o=[];last=0
            for k,j in list(find_blocks(t,hd)):
                b=t[k:j]; b=re.sub(r'\(at ([\-\d.]+) ([\-\d.]+)(?: ([\-\d.]+))?\)',rotfield,b,1)
                o.append(t[last:k]); o.append(b); last=j
            o.append(t[last:]); t="".join(o)
    return "\t"+t.strip().replace("\n","\n\t")
# ---- footprints
FPS=[]
for ref,c in COMP.items():
    if ref.startswith("#"): continue
    cx,cy,r=PL[ref]; sk=POS[ref][0]
    symu=SU("sym",f"/{ROOT_UUID}",ref)
    FPS.append(fp_instance(ref,c["footprint"],cx,cy,r,c["value"],path=f"/{symu}",sheetname="/",sheetfile="slave_board.kicad_sch"))
for i,(x,y) in enumerate(HOLES):
    FPS.append(fp_instance(f"H{i+1}","MountingHole:MountingHole_3.2mm_M3",x,y,0,"M3",board_only=True))
# ---- GND fan-out vias
VIA_D,VIA_H=0.6,0.3
VIAS=[];SEGS=[]
def pad_clear(x,y,r,skip=None):
    for p in ABSPADS:
        if p is skip: continue
        dx=max(abs(x-p['x'])-p['w']/2,0); dy=max(abs(y-p['y'])-p['h']/2,0)
        if math.hypot(dx,dy)< r+ (0.15 if p['net']=="GND" and False else 0.2): return False
    for (vx,vy,_) in VIAS:
        if math.hypot(x-vx,y-vy)<VIA_D+0.25: return False
    if x<OX+1 or y<OY+1 or x>OX+BW-1 or y>OY+BH-1: return False
    return True
def seg_clear(x0,y0,x1,y1,hw,own):
    # sample along segment; distance to other-net pads must exceed hw+0.2
    for k in range(11):
        t=k/10; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
        for q in ABSPADS:
            if q is own or q['net']=="GND": continue
            dx=max(abs(x-q['x'])-q['w']/2,0); dy=max(abs(y-q['y'])-q['h']/2,0)
            if math.hypot(dx,dy)<hw+0.2: return False
    return True
RF_KEEP=[]  # rectangles where no vias except
gndpads=[p for p in ABSPADS if p['net']=="GND" and p['smd']]
done=0
for p in gndpads:
    ok=False
    for dist in (0.75,1.1,1.5):
        for ang in (90,270,0,180,45,135,225,315):
            ex=p['w']/2+dist*0.0; 
            # place via just outside the pad edge along direction
            ux,uy=math.cos(math.radians(ang)),-math.sin(math.radians(ang))
            reach=abs(ux)*p['w']/2+abs(uy)*p['h']/2
            vx,vy=p['x']+ux*(reach+dist*0.6+VIA_D/2),p['y']+uy*(reach+dist*0.6+VIA_D/2)
            if pad_clear(vx,vy,VIA_D/2,skip=p) and seg_clear(p['x'],p['y'],vx,vy,0.15,p):
                VIAS.append((round(vx,3),round(vy,3),"GND"))
                SEGS.append((p['x'],p['y'],vx,vy,0.3,"F.Cu","GND")); ok=True; break
        if ok: break
    done+=ok
print("gnd pads",len(gndpads),"fanned",done,file=sys.stderr)
# stitching vias along edge
for x in [OX+2+i*4 for i in range(int((BW-4)/4)+1)]:
    for y in (OY+1.3,OY+BH-1.3):
        if pad_clear(x,y,VIA_D/2+0.3): VIAS.append((x,y,"GND"))
for y in [OY+2+i*4 for i in range(int((BH-4)/4)+1)]:
    for x in (OX+1.3,OX+BW-1.3):
        if pad_clear(x,y,VIA_D/2+0.3): VIAS.append((x,y,"GND"))
# ---- RF feed lines (50 ohm, 0.35 mm on F.Cu over In1 GND)
PP={(p['ref'],p['num']):p for p in ABSPADS}
for net,(a,b_) in {"LORA_ANT":(("U5","21"),("J5","1")),"HALOW_ANT":(("U2","40"),("J6","1")),"GNSS_ANT":(("U4","11"),("J7","1")),"LTE_ANT":(("U3","60"),("J8","1"))}.items():
    pa,pb=PP[a],PP[b_]
    pts=[(pa['x'],pa['y'])]
    if abs(pa['x']-pb['x'])>0.01 and abs(pa['y']-pb['y'])>0.01: pts.append((pb['x'],pa['y']))
    pts.append((pb['x'],pb['y']))
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        SEGS.append((x0,y0,x1,y1,0.35,"F.Cu",net))
        for q in ABSPADS:
            if q['net']==net: continue
            for k in range(21):
                t=k/20; x=x0+(x1-x0)*t; y=y0+(y1-y0)*t
                dx=max(abs(x-q['x'])-q['w']/2,0); dy=max(abs(y-q['y'])-q['h']/2,0)
                if math.hypot(dx,dy)<0.175+0.2: print("RF clash",net,q['ref'],q['num'],file=sys.stderr); break
        # drop GND vias/fanouts too close to RF line
        def near(x,y,r):
            L=math.hypot(x1-x0,y1-y0) or 1e-9; t=max(0,min(1,((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/L**2))
            return math.hypot(x-(x0+t*(x1-x0)),y-(y0+t*(y1-y0)))<r
        bad={(vx,vy) for (vx,vy,n) in VIAS if near(vx,vy,0.175+0.3+0.25)}
        VIAS[:]=[v for v in VIAS if (v[0],v[1]) not in bad]
        SEGS[:]=[s for s in SEGS if not (s[6]=="GND" and (s[2],s[3]) in {(round(a,3),round(b,3)) for a,b in bad}) and not (s[6]=="GND" and (round(s[2],3),round(s[3],3)) in bad)]
# ---- write board
LAYERS='''	(layers
		(0 "F.Cu" signal)
		(4 "In1.Cu" power "In1.GND")
		(6 "In2.Cu" signal "In2.Sig_PWR")
		(2 "B.Cu" signal)
		(9 "F.Adhes" user "F.Adhesive")
		(11 "B.Adhes" user "B.Adhesive")
		(13 "F.Paste" user)
		(15 "B.Paste" user)
		(5 "F.SilkS" user "F.Silkscreen")
		(7 "B.SilkS" user "B.Silkscreen")
		(1 "F.Mask" user)
		(3 "B.Mask" user)
		(17 "Dwgs.User" user "User.Drawings")
		(19 "Cmts.User" user "User.Comments")
		(21 "Eco1.User" user "User.Eco1")
		(23 "Eco2.User" user "User.Eco2")
		(25 "Edge.Cuts" user)
		(27 "Margin" user)
		(31 "F.CrtYd" user "F.Courtyard")
		(29 "B.CrtYd" user "B.Courtyard")
		(35 "F.Fab" user)
		(33 "B.Fab" user)
	)'''
STACK='''		(stackup
			(layer "F.SilkS" (type "Top Silk Screen") (color "White"))
			(layer "F.Paste" (type "Top Solder Paste"))
			(layer "F.Mask" (type "Top Solder Mask") (color "Green") (thickness 0.01))
			(layer "F.Cu" (type "copper") (thickness 0.035))
			(layer "dielectric 1" (type "prepreg") (color "FR4 natural") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "In1.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 2" (type "core") (color "FR4 natural") (thickness 1.065) (material "FR4") (epsilon_r 4.6) (loss_tangent 0.02))
			(layer "In2.Cu" (type "copper") (thickness 0.0152))
			(layer "dielectric 3" (type "prepreg") (color "FR4 natural") (thickness 0.2104) (material "7628") (epsilon_r 4.4) (loss_tangent 0.02))
			(layer "B.Cu" (type "copper") (thickness 0.035))
			(layer "B.Mask" (type "Bottom Solder Mask") (color "Green") (thickness 0.01))
			(layer "B.Paste" (type "Bottom Solder Paste"))
			(layer "B.SilkS" (type "Bottom Silk Screen") (color "White"))
			(copper_finish "ENIG")
			(dielectric_constraints no)
		)'''
def zone(net,layer,prio,thermal=True,key=""):
    x0,y0,x1,y1=OX,OY,OX+BW,OY+BH
    pad="(connect_pads (clearance 0.2))" if thermal else "(connect_pads yes (clearance 0.2))"
    return (f'\t(zone (net {NID[net]}) (net_name "{net}") (layer "{layer}") (uuid "{U("zone",layer,net,key)}") (name "{net}_{layer}") (hatch edge 0.5) (priority {prio})\n'
            f'\t\t{pad} (min_thickness 0.2) (filled_areas_thickness no)\n'
            f'\t\t(fill (thermal_gap 0.3) (thermal_bridge_width 0.35) (island_removal_mode 1) (island_area_min 1))\n'
            f'\t\t(polygon (pts (xy {x0} {y0}) (xy {x1} {y0}) (xy {x1} {y1}) (xy {x0} {y1})))\n\t)')
def write_board(path,extra_tracks=""):
    L=[f'(kicad_pcb\n\t(version 20241229)\n\t(generator "pcbnew")\n\t(generator_version "9.0")',
       '\t(general\n\t\t(thickness 1.6)\n\t\t(legacy_teardrops no)\n\t)','\t(paper "A4")',
       '\t(title_block (title "Capsule slave board") (date "2026-12-03") (rev "B") (company "Capstone - acoustic sensing capsule") (comment 1 "4-layer JLC04161H-7628, 1.6 mm, ENIG"))',
       LAYERS,
       f'\t(setup\n{STACK}\n\t\t(pad_to_mask_clearance 0)\n\t\t(solder_mask_min_width 0)\n\t\t(allow_soldermask_bridges_in_footprints no)\n\t\t(tenting front back)\n\t\t(aux_axis_origin {OX} {OY})\n\t\t(grid_origin {OX} {OY})\n\t)',
       '\t(net 0 "")']+[f'\t(net {NID[n]} "{n}")' for n in netnames]
    L+=FPS
    x0,y0,x1,y1=OX,OY,OX+BW,OY+BH
    L.append(f'\t(gr_rect (start {x0} {y0}) (end {x1} {y1}) (stroke (width 0.1) (type default)) (fill no) (layer "Edge.Cuts") (uuid "{U("edge")}"))')
    L.append(f'\t(gr_text "Capsule slave Rev B  -  JLC04161H-7628" (at {OX+60} {OY+BH-3} 0) (layer "B.SilkS") (uuid "{U("txt")}") (effects (font (size 1.2 1.2) (thickness 0.18)) (justify mirror)))')
    for i,(x,y,n) in enumerate(VIAS):
        L.append(f'\t(via (at {x:.3f} {y:.3f}) (size {VIA_D}) (drill {VIA_H}) (layers "F.Cu" "B.Cu") (net {NID[n]}) (uuid "{U("via",i)}"))')
    for i,(a,b,c,d,w,ly,n) in enumerate(SEGS):
        L.append(f'\t(segment (start {a:.3f} {b:.3f}) (end {c:.3f} {d:.3f}) (width {w}) (layer "{ly}") (net {NID[n]}) (uuid "{U("seg",i)}"))')
    if extra_tracks: L.append(extra_tracks)
    L.append(zone("GND","In1.Cu",0,thermal=False,key="a"))
    L.append(zone("GND","In2.Cu",0,key="b"))
    L.append(zone("GND","F.Cu",0,key="c"))
    L.append(zone("GND","B.Cu",0,key="d"))
    L.append('\t(embedded_fonts no)\n)\n')
    open(path,"w").write("\n".join(L))
if __name__=="__main__":
    write_board("/home/claude/pcb/slave_board.kicad_pcb")
    print("written",len(VIAS),"vias",len(SEGS),"segs",file=sys.stderr)
