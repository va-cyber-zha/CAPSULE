import sys; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew, mkproj
from pcbkit import F,B,IN1,IN2
R='/home/claude/work/out/Capsule_HW_v3/main_v3/'
nc=mkproj.nc
mkproj.proj('main_v3','capsule_main_v3',([nc('Power',0.8,0.2),nc('USB',0.2,0.13)],[{'netclass':'Power','pattern':p} for p in ('+12V','/+12V_IN','/VBAT_IN','/VBAT_F','/SW_5V','/SW_LTE','/SW_3V3','/+5V_BUCK','+5V','/VBAT_LTE_SW','VBAT_LTE','/+3V3_BUCK','VBUS')]+[{'netclass':'USB','pattern':'/USB_D*'}]),dclr=0.13)
W=H=100
p=K.PCB.new(R+'capsule_main_v3.kicad_sch','/home/claude/work/kit/base4.kicad_pcb',W,H); p.out=R+'capsule_main_v3.kicad_pcb'
p.outline(r=2.0)
for i,(x,y) in enumerate([(4,4),(96,4),(4,96),(96,96)],1): p.hole(f'H{i}',x,y,"MountingHole_3.2mm_M3","M3")
# breakout standoff holes (M2) and outlines on Dwgs.User: HaLow (54..98, 8..46), LoRa (58..94, 48..78), LTE (2..52, 47..99, notch at bottom-left)
BO={'HALOW':(54,8,44,38),'LORA':(58,48,36,30),'LTE':(2,47,50,52)}
for i,(x,y) in enumerate([(95.05,43.05),(95.2,10.9),(61.2,51.2),(90.8,51.2),(14.0,95.8),(48.5,95.6)],5): p.hole(f'H{i}',x,y)
for n,(x,y,w,h) in BO.items(): p.rect(x,y,x+w,y+h); p.text(n+' BREAKOUT OUTLINE',x+w/2,y+h-1.2,1.0,pcbnew.Dwgs_User)
# ---- fixed parts
MX,MY=75.25,57.25; ROT=int(__import__('os').environ.get('MROT','90'))
import math
def LOC(dx,dy):
    a=math.radians(ROT); return (round(MX+dx*math.cos(a)+dy*math.sin(a),3),round(MY-dx*math.sin(a)+dy*math.cos(a),3))
WANT={0:dict(R='R',L='L',U='U',D='D'),90:dict(R='U',L='D',U='L',D='R'),180:dict(R='L',L='R',U='D',D='U'),270:dict(R='D',L='U',U='R',D='L')}[ROT]
p.put('U1',MX,MY,ROT); p.put('J5',67.11,73.0,90); p.put('J6',63.0,13.8,0); p.put('J7',7.54,51.0,0)
print('J5',[p.pad('J5',n) for n in('1','2','3')],'J6',[p.pad('J6',n) for n in('1','2','3')],'J7',[p.pad('J7',n) for n in('1','2','3')])
p.put('J1',11.5,12.6,90); p.put('F1',18.0,12.6,0); p.put('D1',25.6,12.6,180); p.put('D2',31.6,12.6,90); p.put('C50',38.8,12.3,0); p.put('J2',45.0,3.68,180)
# 5 V buck
UX,UY=26.0,27.8
p.put('U2',UX,UY,0); p.put('C1',UX-3.3,UY,90); p.put('L1',UX-11.6,UY,180); p.put('C5',UX+0.4,UY-4.1,180); p.put('C6',6.2,UY,-90); p.put('C7',3.7,UY,-90)
p.put('C3',UX-0.4,UY+2.7,0); p.put('C2',UX+0.6,UY+4.9,0); p.put('R5',UX+3.4,UY+1.6,-90); p.put('R4',UX+4.9,UY+1.6,90); p.put('C53',UX+6.4,UY+1.6,90); p.put('R3',UX+3.2,UY-2.6,90); p.put('R53',UX+4.75,UY-2.6,90)
# LTE buck
VX,VY=30.0,40.6
p.put('U3',VX,VY,0); p.put('C9',VX-3.3,VY,90); p.put('L2',VX-11.6,VY,180); p.put('C8',VX+0.4,VY-4.1,180); p.put('C10',10.2,VY,-90); p.put('C11',7.7,VY,-90)
p.put('C52',VX-0.4,VY+2.7,0); p.put('C51',VX+0.6,VY+4.9,0); p.put('R8',VX+3.4,VY+1.6,-90); p.put('R7',VX+4.9,VY+1.6,90); p.put('C54',VX+6.4,VY+1.6,90); p.put('R6',VX+3.4,VY-2.6,90)
# 3.3 V buck
p.put('U4',45.0,22.0,0); p.put('L3',38.1,22.95,180); p.put('C12',48.2,22.2,-90); p.put('C13',32.65,21.0,90); p.put('C14',32.65,25.0,90); p.put('D3',47.4,13.2,90)
p.put('J3',61.0,95.0,90); p.put('SW1',72.8,95.6,0); p.put('SW2',81.0,95.6,0); p.put('J4',55.2,78.6,0); p.put('J8',96.4,84.5,90); p.put('J9',96.6,51.6,90)
pinxy=lambda r,net:[p.pad(r,q.GetNumber()) for q in p.fp[r].Pads() if q.GetNetname().endswith(net)][0]
best=None
for yr in (90,-90):
    p.put('Y1',*LOC(-7.85,-2.5),yr+ROT); d=sum(math.dist(pinxy('U1',n),pinxy('Y1',n)) for n in ('LSE_IN','LSE_OUT'))
    if best is None or d<best[0]: best=(d,yr)
p.put('Y1',*LOC(-7.85,-2.5),best[1]+ROT); p.put('U10',97.6,62.0,180); p.put('C38',93.2,62.375,-90)
def face(ref,x,y,pin,want):
    for rot in (0,90,180,270):
        p.put(ref,x,y,rot); px,py=p.pad(ref,pin); d=(round(px-x,2),round(py-y,2))
        if (want=='L' and d[0]<-0.2) or (want=='R' and d[0]>0.2) or (want=='U' and d[1]<-0.2) or (want=='D' and d[1]>0.2): return
LX=LY=0
for ref,x,y,pin,want in (('C24',LX-3.0,LY+9.7,'1','R'),('C25',LX+10.0,LY+3.75,'1','L'),('C26',LX+10.0,LY-3.75,'1','L'),('C27',LX-4.6,LY-9.7,'1','L'),('C34',LX-2.05,LY-8.2,'1','D'),
    ('C28',LX-10.0,LY-6.0,'1','R'),('C32',LX-8.3,LY+2.25,'1','R'),('C31',LX-10.0,LY+4.3,'1','R'),('C36',LX-10.7,LY-3.75,'1','R'),('C37',LX-10.7,LY-1.25,'1','R'),
    ('L4',LX+1.3,LY+8.7,'1','U'),('C33',LX+3.5,LY+8.3,'1','U'),('C35',LX-10.0,LY+0.7,'1','R')): face(ref,*LOC(x,y),pin,WANT[want])
for r in ('C1','C9','C6','C7','C10','C11','C5','C8','L1','L2','Y1','C12','U4','D1'): print(r,[(q.GetNumber(),q.GetNetname(),)+p.pad(r,q.GetNumber()) for q in p.fp[r].Pads()][:2],end=' ')
print()
# sensor island: slots above/below, copper-free
for pts in ([(94.8,59.2),(99.2,59.2),(99.2,60.0),(94.8,60.0)],[(94.8,64.0),(99.2,64.0),(99.2,64.8),(94.8,64.8)]): p.slot(pts)
p.keepout([F,IN1,IN2,B],[(95.7,60.1),(99.6,60.1),(99.6,63.9),(95.7,63.9)],"SHT40 island: no copper pour, no vias (thermal isolation)",tracks=False,vias=True,pour=True)
p.rasterize()
for net,refs in (('LSE_IN',['U1','Y1','C36']),('LSE_OUT',['U1','Y1','C37'])): p.route(net,w=0.2,via=False,layers=(0,),margin=3)
p.fanout('GND',w=0.25,refs={'C36','C37'})
p.block([F],[LOC(-11.2,-4.85),LOC(-6.5,-4.85),LOC(-6.5,-0.3),LOC(-11.2,-0.3)]); p.rasterize()
def pin(n): return [q for q in p.fp['U1'].Pads() if q.GetNumber()==str(n)]
for net,pn,refs in (('VDD11',62,['C34']),('VDDA',13,['C32']),('VLXSMPS',28,['L4']),('VDD11',31,['C33','L4']),('NRST',7,[])):
    if refs and not p.route(net,w=0.2,c=0.14,via=False,layers=(0,),pads=pin(pn)+p.padsof(net,refs),quiet=True): print('local fail',net,pn)
FREE=[('JP1',31.6,17.4,0),('R1',36.0,17.6,0),('R2',39.0,17.6,0),('C4',42.0,17.6,0),('U9',36.5,4.6,90),('R14',33.0,2.6,0),('R15',33.0,4.4,0),('C23',33.0,6.4,0),
 ('R9',45.0,18.9,0),('R10',48.0,18.9,0),('JP3',37.0,28.4,0),('C56',41.0,28.4,0),('D5',46.5,31.0,0),('JP2',4.6,46.0,90),
 ('U6',62.2,69.6,0),('R11',59.6,67.0,0),('C17',62.4,66.6,0),('C57',65.2,66.8,0),('JP4',60.2,73.4,0),('C18',64.0,76.6,0),
 ('U7',57.0,22.0,0),('R12',57.0,18.6,0),('C19',57.0,25.2,0),('C58',57.0,27.0,0),('JP5',57.0,13.0,0),('C20',57.4,10.0,0),
 ('FB1',64.3,60.3,90),('C30',83.6,57.2,0),
 ('C29',80.6,65.4,90),
 ('R60',73.8,67.6,90),('R61',75.2,67.6,90),('R62',83.6,59.4,0),('R63',86.0,58.2,0),('R64',78.0,49.6,90),('R21',84.6,44.6,90),('R22',84.6,48.0,90),('R23',86.2,46.2,90),('C39',73.4,45.6,0),
 ('R16',70.0,46.6,0),('R17',76.0,90.4,0),('R19',86.2,54.6,90),('R20',87.8,54.6,90),('R18',87.6,95.0,0),('D4',87.6,97.0,0),
 ('U12',46.5,84.6,0),('U13',46.5,90.2,180),('U14',51.5,79.4,0),('U5',40.0,80.0,0),('C15',37.2,80.0,90),('C16',40.0,82.8,0),('C40',43.6,81.8,0),('C41',49.2,82.2,0),('C42',43.4,87.9,0),('C43',43.6,92.8,0),
 ('R65',52.4,83.7,0),('R70',52.4,86.2,0),('R71',52.4,88.8,180),('R72',52.4,91.3,180),('R66',49.6,88.0,90),('R67',49.6,91.4,90),('R68',42.6,83.6,0),('R69',42.6,85.4,0),
 ('U8',88.6,80.4,0),('R13',85.2,80.0,90),('C21',88.6,77.6,0) if False else ('C21',85.0,83.4,0),('C59',88.4,83.6,0),('C22',91.6,80.2,90),('U15',90.4,88.0,0),('R73',86.0,86.2,0),('R74',86.0,87.8,0),('R75',86.0,89.4,0),('R76',86.0,91.0,0),('R77',81.0,88.4,0),('R78',81.0,90.2,0),
 ('TP14',66,4,0),('TP15',69,4,0),('TP16',72,4,0),('TP17',75,4,0),('TP8',78,4,0),('TP3',81,4,0),('TP21',85,4,0),('TP1',35.6,20.4,0),('TP2',50.0,27.6,0),('TP6',2.6,44.6,0),('TP22',2.8,34.6,0),('TP23',50.0,36.0,0),
 ('TP5',70.4,44.4,0),('TP4',43.5,79.0,0),('TP10',73.0,89.6,0),('TP11',78.6,89.8,0),('TP12',51.0,41.5,0),('TP13',51.0,44.5,0),('TP7',79.0,84.6,0),('TP9',82.0,83.6,0),('TP18',11.5,72.5,0),('TP19',79.0,81.4,0),('TP20',82.0,80.6,0),('TP24',91.6,93.4,0)]
ROTSET={'FB1','C30','C29','R60','R61','R62','R63','R64','R21','R22','R23','C39','R16','TP5','U11'}
FREE=[('U11',79.0,45.6,0)]+FREE
for ref,x,y,rot in FREE:
    if ref in ROTSET:
        dx,dy=x-MX,y-MY; m=max(abs(dx),abs(dy))
        if ref in ('C30','R60','R61','R62','R63','R64','C29') and m<10.6: dx,dy=dx*10.6/m,dy*10.6/m      # keep the fan-out ring clear
        x,y=LOC(dx,dy); rot=rot+ROT
    p.place_free(ref,x,y,rot,'F',clear=0.5,rmax=10.0)
p.sync_fields()
# ---- critical hand routes (order of work: converters, crystal + SMPS, supplies)
def P(r,n): return p.pad(r,n)
for U,C,L,CB,sw,bst,cin in (('U2','C1','L1','C5','SW_5V','BST_5V','C3'),('U3','C9','L2','C8','SW_LTE','BST_LTE','C52')):
    x2,y2=P(U,'2'); xl,yl=P(L,'1'); p.track(sw,[(x2,y2),(x2-1.0,y2)],0.45); p.track(sw,[(x2-1.0,y2),(xl,yl)],0.9)   # switch node: straight, F.Cu, under the input cap, no vias
    xb,yb=P(CB,'2'); p.track(sw,[(x2+0.3,y2),(x2+1.14,y2),(x2+1.14,yb+0.75),(xb,yb)],0.25)  # SW to boot cap under the IC body
    x6,y6=P(U,'6'); x1,y1=P(CB,'1'); p.track(bst,[(x6,y6),(x6,y1),(x1,y1)],0.25)
    x1,y1=P(U,'1'); cg=[q for q in p.fp[C].Pads() if q.GetNetname()=='GND'][0]; gx,gy=P(C,cg.GetNumber()); p.track('GND',[(x1,y1),(gx+0.9,y1),(gx,gy)],0.5)
    x3,y3=P(U,'3'); cv=[q for q in p.fp[C].Pads() if q.GetNetname()=='+12V'][0]; vx,vy=P(C,cv.GetNumber()); p.track('+12V',[(x3,y3),(vx+0.9,y3),(vx,vy)],0.5)
    for dx,dy in ((-0.3,-1.5),(-1.5,-1.5),(-2.7,-1.5)): p.via('GND',round(gx+1.2+dx,2),round(gy+dy+0.3,2))
p.rasterize(); p.cyard()
# SHT40 island: four thin tracks through the 4 mm neck, order top->bottom SCL, +3V3, GND, SDA (no crossings, no vias on the island)
u=lambda n: p.pad('U10',n); cv={q.GetNetname():p.pad('C38',q.GetNumber()) for q in p.fp['C38'].Pads()}
assert abs(cv['+3V3'][1]-u('3')[1])<0.05 and u('3')[0]<u('2')[0] and u('3')[1]<u('4')[1], (cv,u('3'),u('4'))
p.track('+3V3',[cv['+3V3'],u('3')],0.2); p.track('GND',[cv['GND'],(cv['GND'][0]+0.75,u('4')[1]),u('4')],0.2)
p.track('I2C_SCL',[(94.2,59.6),(94.2,60.45),(94.6,60.85),(u('2')[0]+0.2,60.85),(u('2')[0]+0.2,u('2')[1])],0.2); p.track('I2C_SDA',[(94.2,64.6),(94.2,63.6),(94.6,63.2),(u('1')[0]+0.2,63.2),(u('1')[0]+0.2,u('1')[1])],0.2)
# USB-C: D+ pair joined on the connector side, D- pair on the board side, each leaves with one stub
j=lambda n: p.pad('J2',n)
p.track('USB_DP',[(j('A6')[0],7.0),(j('A6')[0],6.35),(j('B6')[0],6.35),(j('B6')[0],7.0)],0.2); p.track('USB_DP',[(j('B6')[0],7.7),(j('B6')[0],9.3)],0.2)
p.track('USB_DM',[(j('B7')[0],7.7),(j('B7')[0],8.45),(j('A7')[0],8.45),(j('A7')[0],7.7)],0.2); p.track('USB_DM',[(j('A6')[0],8.45),(j('A6')[0],9.3)],0.2)
for a_,b_ in (('A12','SH'),('A1','SH')):
    sh=min([q for q in p.fp['J2'].Pads() if q.GetNumber()=='SH'],key=lambda q:math.dist(j(a_),(K.MM(q.GetPosition().x)-100,K.MM(q.GetPosition().y)-100)))
    p.track('GND',[j(a_),(round(K.MM(sh.GetPosition().x)-100,3),round(K.MM(sh.GetPosition().y)-100,3))],0.3)
print('local EN/FB',[p.route(n_,w=0.2,c=0.15,margin=3,quiet=True) for n_ in ('LTE_EN_x',)] if False else '', p.route('LTE_EN',w=0.2,c=0.15,pads=p.padsof('LTE_EN',['R6','U3']),margin=3,quiet=True))
for r in ('U12','U13'): print('stubs',r,p.stubs(r,1.0))
for r in ('U14','U15','U9','U6','U7','U8','U5','U11','J3','J8','J9'): p.stubs(r,0.5)
print('VDD11/VDDA',p.route('VDD11',w=0.25,c=0.15,via=False,layers=(0,)),p.route('VDDA',w=0.25,c=0.15))
import os
if os.environ.get('DOG'): p.dbg=set(os.environ['DOG'].split(','))
print('dogbones U1 signals',p.dogbones('U1',skip={'3','4','28','31','62','13'},inward={'2','5','6','7'},w=0.13,c=0.13,vc=0.12,escape=False,phase=[(1,0.7),(-1,0.7),(1,1.8),(-1,1.8)]))
# B-layer escape lanes for the vias that sit under the chip: out between the outer via rows to 3 mm beyond the pad ring
esc=[]
# pins the regular pattern could not serve: shortest 0.13 mm track to the nearest legal via spot
done={d[1] for d in p.dog if d[0]=='U1'}
for q in p.fp['U1'].Pads():
    if q.GetNumber() in done or not q.GetNetname() or q.GetNumber() in {'3','4','28','31','62','13'}: continue
    before={(t.GetPosition().x,t.GetPosition().y) for t in p.b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T}
    nf=p.fanout(q.GetNetname(),w=0.13,c=0.105,maxlen=3.5,refs={'U1'})
    if nf: p.fail=[f for f in p.fail if not f.startswith('fanout')]; nf=p.fanout(q.GetNetname(),w=0.13,c=0.085,maxlen=3.5,refs={'U1'})
    v=[t for t in p.b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and (t.GetPosition().x,t.GetPosition().y) not in before]
    v0= v=[t for t in p.b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and (t.GetPosition().x,t.GetPosition().y) not in before]
    bb=q.GetBoundingBox(); hw,hh=K.MM(bb.GetWidth())/2,K.MM(bb.GetHeight())/2; px,py=p.pad('U1',q.GetNumber()); d0=((1 if px>MX else -1,0) if hw>=hh else (0,1 if py>MY else -1)); ext=max(hw,hh)
    print('  rescue pin',q.GetNumber(),q.GetNetname(),'fail' if nf else 'ok',len(v))
    for t_ in v:
        vx,vy=round(K.MM(t_.GetPosition().x)-100,3),round(K.MM(t_.GetPosition().y)-100,3)
        if abs(vx-MX)<5.0 and abs(vy-MY)<5.0 and q.GetNetname() not in ('GND','+3V3'): p.dog.append(('U1',q.GetNumber(),q.GetNetname(),-1,0,(vx,vy),d0,(px,py),ext))
for ref,num,name,sg,L,vxy,d0,pxy,ext in [d for d in p.dog if d[0]=='U1' and d[3]==-1 and d[2] not in ('GND','+3V3')]:
    ok=False
    for R_ in (3.0,3.4,2.6,3.8):
        for lat in (0.0,0.25,-0.25,0.5,-0.5):
            tgt=(round(pxy[0]+d0[0]*(ext+R_)+abs(d0[1])*lat,2),round(pxy[1]+d0[1]*(ext+R_)+abs(d0[0])*lat,2))
            if p.escape(name,vxy,tgt): ok=True; break
        if ok: break
    if not ok: esc.append(num)
print('escape lanes missing for pins',esc)
if os.environ.get('DOG'): p.png('/tmp/dog.png',1); sys.exit()
print('stubs J2',p.stubs('J2',0.7,only={'A5','B5'}))

p.rasterize()
print('fanout fails',p.fanout('GND',w=0.3,skip={'U10','U1','C36','C37'}),p.fanout('+3V3',w=0.3,skip={'U10','U1'}),[f for f in p.fail if f.startswith('fanout')])
for f in [f for f in p.fail if f.startswith('fanout')]:
    _,net,rp=f.split(); ref,num=rp.split('.'); me=[q for q in p.fp[ref].Pads() if q.GetNumber()==num][0]; mx,my=p.pad(ref,num)
    oth=sorted([q for fp in p.b.GetFootprints() for q in fp.Pads() if q.GetNetname()==net and q is not me and not (fp.GetReference()==ref and q.GetNumber()==num)],key=lambda q:(K.MM(q.GetPosition().x)-100-mx)**2+(K.MM(q.GetPosition().y)-100-my)**2)
    for o in oth[:4]:
        if p.route(net,w=0.25,c=0.125,pads=[me,o],margin=3,margins=(3,),quiet=True): p.fail.remove(f); print('  fanout fallback',f,'->',o.GetParentFootprint().GetReference()+'.'+o.GetNumber()); break
        p.fail=[x for x in p.fail if x!=p.net(net)]
nn=lambda r,n:[q.GetNetname() for q in p.fp[r].Pads() if q.GetNumber()==n][0]
PW=[(nn('J1','1'),1.5),(nn('F1','2'),1.5),(nn('D1','1'),1.5),(nn('U4','3'),1.0),('VBAT_LTE_SW',1.5),('VBAT_LTE',1.5),('+3V3_BUCK',1.2),('VBUS',0.5),('LORA_SW',0.5),('HALOW_SW',0.6),('+3V3_LORA',0.5),('+3V3_HALOW',0.6),('+3V3_GNSS',0.4)]
LATE=[('+1V8',0.3)]
p.route('+12V',w=1.2,c=0.26,viacost=3000,margin=12,pads=p.padsof('+12V',['JP1','C1','C2','C9','C51'])); p.route('+12V',w=0.4,c=0.2)
p.route('+5V',w=1.0,c=0.26,viacost=3000,margin=12,pads=p.padsof('+5V',['D3','D5','C12'])); p.route('+5V',w=0.4,c=0.2)
p.route('+5V_BUCK',w=1.0,c=0.26,viacost=3000,margin=12,pads=p.padsof('+5V_BUCK',['L1','C6','C7','D5'])); p.route('+5V_BUCK',w=0.25,c=0.15)
for n,w in PW:
    try:
        if not p.route(n,w=w,c=0.26,viacost=3000,margin=12,quiet=True):
            p.fail=[f for f in p.fail if f!=p.net(n)]
            if not p.route(n,w=min(w,0.4),c=0.18,viacost=1500,margin=12): print('PW FAIL',n)
    except KeyError as e: print('no net',e)
FAT=['+12V','+12V_IN','VBAT_IN','VBAT_F','SW_5V','SW_LTE','SW_3V3','+5V_BUCK','+5V','VBAT_LTE_SW','VBAT_LTE','+3V3_BUCK','VBUS']
p.setfat(FAT)
p.route('USB_DM',w=0.2,viacost=100); p.route('USB_DP',w=0.2,viacost=100)
p.route('+1V8',w=0.3,c=0.15,viacost=800,margin=12)
SK={'+1V8','GND','+3V3','USB_DP','USB_DM','LSE_IN','LSE_OUT','VLXSMPS','VDD11','VDDA'}|{n for n,_ in PW}|{n.lstrip('/') for n,_ in PW}|{'+12V','+5V','+5V_BUCK'}
p.setfat(FAT)
for name in sorted(p.NET):
    if name in SK or name.lstrip('/') in SK: continue
    if sum(1 for fp in p.b.GetFootprints() for q in fp.Pads() if q.GetNetname()==name)<2: continue
    for ref,r_ in p.encl(name,0.2):
        big=[x for x in r_ if (isinstance(x,int) and x>20000) or (isinstance(x,str) and int(x.split('>')[1])>20000)]
        if not big: print('  WALLED-IN',name,ref,r_)
import pickle, os
os.makedirs('/home/claude/work/stage',exist_ok=True); out=p.out; p.out='/home/claude/work/stage/main_s1.kicad_pcb'; p.save(); p.out=out
import shutil; shutil.copy(R+'capsule_main_v3.kicad_pro','/home/claude/work/stage/main_s1.kicad_pro')
pickle.dump(dict(FAT=FAT,outline_pts=p.outline_pts,kos=getattr(p,'kos',[]),rblocks=getattr(p,'rblocks',[]),slots=getattr(p,'slots',[]),SK=SK,fail=p.fail),open('/home/claude/work/stage/main_s1.pkl','wb'))
print('stage 1 saved', p.fail)
