import sys; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew, mkproj
from pcbkit import F,B,IN1,IN2
R='/home/claude/work/out/Capsule_HW_v3/lte_v2/'
mkproj.proj('lte_v2','capsule_lte_v2',([mkproj.nc('RF',0.35,0.35),mkproj.nc('VBAT',1.0,0.2)],[{'netclass':'RF','pattern':'/LTE_RF'},{'netclass':'RF','pattern':'/LTE_ANT'},{'netclass':'VBAT','pattern':'VBAT_LTE'}]))
W,H=50,52
p=K.PCB.new(R+'capsule_lte_v2.kicad_sch','/home/claude/work/kit/base4.kicad_pcb',W,H); p.out=R+'capsule_lte_v2.kicad_pcb'
p.outline([(0,0),(W,0),(W,H),(8,H),(8,44),(0,44)]); p.hole('H1',12.0,48.8); p.hole('H2',46.5,48.6)
MX,MY=33.0,22.0
p.put('U2',MX,MY,0); p.put('J1',5.54,4.0,180,'B'); p.put('J4',MX,3.3,90); p.put('R14',MX,7.3,90); p.put('C4',44.6,4.2,0)
p.put('U3',12.0,16.5,180); p.put('U4',12.0,25.6,180); p.put('J2',34.0,43.9,0)
print('J1',[p.pad('J1',n) for n in('1','2','3')],'J4.1',p.pad('J4','1'),'R14',p.pad('R14','1'),p.pad('R14','2'),'C4',p.pad('C4','1'),'U2.60',p.pad('U2','60'),'U2.55',p.pad('U2','55'),'U3.1',p.pad('U3','1'))
bb=p.fp['J2'].GetBoundingBox(False); print('SIM bbox',[round(K.MM(v)-100,1) for v in (bb.GetX(),bb.GetY(),bb.GetRight(),bb.GetBottom())],[ (q.GetNumber(),)+tuple(round(K.MM(c)-100,1) for c in (q.GetPosition().x,q.GetPosition().y)) for q in p.fp['J2'].Pads()][:8])
# SIMCom forbidden areas (HD V1.04 Fig. 4, read from the drawing) and RF corridor
for cx,cy,w,h in ((MX-9.96,MY-8.0,2.2,2.6),(MX+2.5,MY+3.1,2.2,2.2)): p.keepout([F],[(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],"A7672E forbidden area (no copper)")
for cx in (MX-10,MX+10): pass
p.rasterize()
if p.pad('R14','1')[1]<p.pad('R14','2')[1]: p.put('R14',MX,7.3,-90)
p.rasterize(); rf=p.pad('U2','60'); r1=p.pad('R14','1'); r2=p.pad('R14','2'); j=p.pad('J4','1')
p.track('LTE_RF',[rf,r1],0.35); p.track('LTE_ANT',[r2,j],0.35)
FREE=[('C18',MX-1.6,7.9,0),('C19',MX+1.6,5.7,180),('D3',MX-1.6,5.7,0),('C11',36.0,7.4,90),('C10',37.2,7.4,90),('C9',38.4,7.4,90),('C8',39.6,7.4,90),
 ('C5',36.6,3.4,90),('D1',10.4,3.4,0),('C6',14.6,3.4,0),('C7',18.4,3.4,0),('TP3',22.2,3.4,0),
 ('C14',10.3,12.2,0),('C12',14.0,12.2,0),('C13',14.0,21.0,0),('C15',10.3,21.0,0),('R8',12.0,30.2,0),
 ('Q1',13.0,8.2,0),('R4',9.6,8.4,90),('R5',16.6,7.0,90),('Q2',13.0,33.6,0),('R6',9.8,33.4,90),('R7',16.6,34.0,90),
 ('Q3',19.6,46.8,0),('R12',16.0,45.6,0),('D2',12.4,45.2,0),('R13',16.0,47.6,0),
 ('R9',43.6,36.6,0),('R10',43.6,38.2,0),('R11',43.6,39.8,0),('C16',43.6,41.4,0),('C17',43.6,43.0,0),('U5',44.6,46.2,0),('J3',13.5,40.2,0),('TP1',19.6,37.2,0),('TP2',19.6,40.0,0)]
for ref,x,y,rot in FREE:
    pos=p.place_free(ref,x,y,rot,'F',clear=0.25,rmax=9.0)
    if ref in ('C18','C19','D3'):
        sg=[k for k in p.fp[ref].Pads() if k.GetNetname()!='GND'][0].GetPosition().x; gd=[k for k in p.fp[ref].Pads() if k.GetNetname()=='GND'][0].GetPosition().x; ax=K.mm(100+MX)
        if abs(sg-ax)>abs(gd-ax): p.put(ref,pos[0],pos[1],rot+180); p.rasterize(); p.cyard()
for ref,net in (('C18','LTE_RF'),('C19','LTE_ANT'),('D3','LTE_ANT')):
    q=[k for k in p.fp[ref].Pads() if k.GetNetname().endswith(net)][0]; v=q.GetPosition(); x,y=K.MM(v.x)-100,K.MM(v.y)-100; p.track(net,[(x,y),(MX,y)],0.35)
GS=[]
for ref in ('C18','C19','D3'):
    q=[k for k in p.fp[ref].Pads() if k.GetNetname()=='GND'][0]; v=q.GetPosition(); x,y=K.MM(v.x)-100,K.MM(v.y)-100; sg=1 if x>MX else -1; p.track('GND',[(x,y),(x+sg*1.0,y)],0.3); p.via('GND',round(x+sg*1.0,3),y); GS.append(ref)
p.keepout([F],[(MX-0.75,4.9),(MX+0.75,4.9),(MX+0.75,9.0),(MX-0.75,9.0)],"RF 50 ohm microstrip: 0.35 mm over L2 GND, no pour within 0.55 mm, no vias",tracks=False,vias=True,pour=True); p.rasterize()
print('fanout fails',[p.fanout(n,w=0.3,skip=set(GS)) for n in ('GND',)])
PV=[q for r in ('U2','C4','C5','C8','C9','C10','C11') for q in p.fp[r].Pads() if q.GetNetname()=='VBAT_LTE']
p.route('VBAT_LTE',w=0.8,c=0.26,via=False,pads=[q for r in ('D1','J1','C6','C7','TP3') for q in p.fp[r].Pads() if q.GetNetname()=='VBAT_LTE'])
p.zone('VBAT_LTE',F,[(35.4,10.9),(35.4,0.8),(49.4,0.8),(49.4,9.9),(40.4,9.9),(40.4,10.9)],prio=2,zname='VBAT_LTE F',solid=True,cl=0.2)
for r in ('U3','U4','U5'): p.stubs(r,0.6)
for n,w in (('+3V3',0.3),('LTE_1V8',0.2),('SIM_VDD',0.3)): p.route(n,w=w)
for n in ('LTE_TXD_1V8','LTE_RXD_1V8','LTE_RTS_1V8','LTE_CTS_1V8','LTE_DTR_1V8','LTE_RI_1V8','LTE_STATUS_1V8','LTE_USB_DP','LTE_USB_DM','LTE_VBUS','LTE_USB_BOOT','SIM_DATA','SIM_CLK','SIM_RST'): p.route(n)
p.autoroute(skip={'GND','+3V3','VBAT_LTE','LTE_RF','LTE_ANT','LTE_1V8','SIM_VDD'})
print('retry ->',p.retry())
for n in p.fail[:3]: print(n,p.diag(n))
p.zone('GND',IN1,zname='pour GND L2',inset=0.3); p.zone('GND',IN2,zname='pour GND L3',inset=0.3)
p.zone('VBAT_LTE',IN2,[(0.5,0.5),(49.5,0.5),(49.5,12.4),(9.6,12.4),(9.6,8.3),(0.5,8.3)],prio=1,zname='pour VBAT_LTE L3',cl=0.25)
p.zone('GND',F,zname='pour GND F',inset=0.3); p.zone('GND',B,zname='pour GND B',inset=0.3)
nv=p.stitch('VBAT_LTE',grid=False,c=0.25,extra=[(x,y) for y in (1.5,9.2,5.4) for x in (36.2,37.4,38.6,39.8,41.0,42.2,43.4,44.6,45.8,47.0,48.2)]); print('VBAT vias',nv)
p.fill(); n=p.stitch(pitch=4.0,c=0.45,extra=[(MX+dx,y) for dx in (-1.6,1.6) for y in (4.4,5.6,6.8,8.0,9.0)]); p.fill()
S=pcbnew.F_SilkS
p.text('CAPSULE LTE v2',4.2,22.0,0.9,pcbnew.B_SilkS,90); p.text('A7672E 2026-12-17',9.0,45.5,0.8,S,90) if False else None; p.text('1',7.6,2.4,0.9,S)
p.text('HEADER J1 ON THIS (BOTTOM) SIDE',28,40,0.8,pcbnew.B_SilkS); p.text('CAPSULE LTE v2 A7672E 2026-12-17',28,44,0.9,pcbnew.B_SilkS); p.text('FITS MAIN v3 ONLY - VBAT 3.4-4.2V',28,47,0.9,pcbnew.B_SilkS)
print('silk',p.silk_refs(hide=())); print('stitch',n,'fail',p.fail); p.png('/tmp/lte_dbg.png',2); p.drc(show=3)
