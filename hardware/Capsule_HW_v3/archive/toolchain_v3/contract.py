# Header contract (check 3) and collision check (check 4), measured from the four board files
import sys,json,math; sys.path.insert(0,'/home/claude/work/kit')
import pcbnew
R='/home/claude/work/out/Capsule_HW_v3/'; M=pcbnew.ToMM
main=pcbnew.LoadBoard(R+'main_v3/capsule_main_v3.kicad_pcb')
def origin(b):
    xs=[];ys=[]
    for d in b.GetDrawings():
        if d.GetLayer()==pcbnew.Edge_Cuts and isinstance(d,pcbnew.PCB_SHAPE):
            for v in (d.GetStart(),d.GetEnd()): xs.append(M(v.x)); ys.append(M(v.y))
    return min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys)
mo=origin(main)
BO=[('LoRa','lora_v2/capsule_lora_v2.kicad_pcb','J5',(58,48),{'+3V3':'+3V3_LORA','+3V3_LORA':'+3V3_LORA'}),
    ('HaLow','halow_v2/capsule_halow_v2.kicad_pcb','J6',(54.05,8.05),{'+3V3':'+3V3_HALOW','+3V3_HALOW':'+3V3_HALOW'}),
    ('LTE','lte_v2/capsule_lte_v2.kicad_pcb','J7',(2,47),{})]
def norm(n): 
    n=n.lstrip('/')
    return '' if n.startswith('unconnected-') else n
res={}; rects={}
for name,f,sock,(ox,oy),alias in BO:
    b=pcbnew.LoadBoard(R+f); bo=origin(b); rects[name]=(ox,oy,ox+bo[2],oy+bo[3]); rows=[]; ok=True
    sp={q.GetNumber():(M(q.GetPosition().x)-mo[0],M(q.GetPosition().y)-mo[1],norm(q.GetNetname())) for q in main.FindFootprintByReference(sock).Pads()}
    hj=b.FindFootprintByReference('J1'); side='bottom' if hj.IsFlipped() else 'top'
    for q in sorted(hj.Pads(),key=lambda q:int(q.GetNumber())):
        x,y=M(q.GetPosition().x)-bo[0]+ox,M(q.GetPosition().y)-bo[1]+oy; n=norm(q.GetNetname()); n2=alias.get(n,n)
        best=min(sp.items(),key=lambda kv:math.dist((x,y),kv[1][:2])); d=math.dist((x,y),best[1][:2]); mn=best[1][2]
        match=(d<0.06 and best[0]==q.GetNumber() and (n2==mn or (n2=='' and mn=='') or (mn=='' and n2!='') ))
        note='' if n2==mn else ('main side not connected (allowed by section 5.1)' if mn=='' and n2!='' else ('breakout side not connected' if n2=='' else 'NET MISMATCH'))
        if note=='NET MISMATCH' or d>=0.06 or best[0]!=q.GetNumber(): ok=False
        rows.append((q.GetNumber(),round(x,2),round(y,2),n,best[0],round(best[1][0],2),round(best[1][1],2),mn,round(d,3),note))
    res[name]=dict(socket=sock,header_side=side,offset=(ox,oy),size=(round(bo[2],2),round(bo[3],2)),ok=ok,rows=rows)
    print(name,'header on',side,'| size',res[name]['size'],'| offset',(ox,oy),'| contract OK' if ok else '| CONTRACT FAIL',[r for r in rows if r[-1]])
# collisions: breakout rectangles vs each other and vs main outline, standoff holes vs main holes
names=list(rects); col=[]
for i in range(3):
    for j in range(i+1,3):
        a,b_=rects[names[i]],rects[names[j]]; gx=max(a[0],b_[0])-min(a[2],b_[2]); gy=max(a[1],b_[1])-min(a[3],b_[3]); col.append((names[i],names[j],round(max(gx,gy),2)))
inside={n:(r[0]>=0 and r[1]>=0 and r[2]<=mo[2] and r[3]<=mo[3]) for n,r in rects.items()}
print('gaps between breakout bodies (mm, >=1 required):',col,'| inside main outline:',inside)
# standoff holes
mh=[(M(fp.GetPosition().x)-mo[0],M(fp.GetPosition().y)-mo[1],fp.GetValue()) for fp in main.GetFootprints() if fp.GetReference().startswith('H')]
hol={}
for name,f,sock,(ox,oy),alias in BO:
    b=pcbnew.LoadBoard(R+f); bo=origin(b); hh=[]
    for fp in b.GetFootprints():
        if fp.GetReference().startswith('H'):
            x,y=M(fp.GetPosition().x)-bo[0]+ox,M(fp.GetPosition().y)-bo[1]+oy; m=min(mh,key=lambda h:math.dist((x,y),h[:2])); hh.append((fp.GetReference(),round(x,2),round(y,2),round(math.dist((x,y),m[:2]),3),m[2]))
    hol[name]=hh; print(name,'standoff holes -> main hole offset:',hh)
# tall parts under breakouts: list main footprints inside each breakout rectangle with known height class
json.dump(dict(contract=res,gaps=col,inside=inside,holes=hol,rects=rects),open('/home/claude/work/contract.json','w'),indent=1)
