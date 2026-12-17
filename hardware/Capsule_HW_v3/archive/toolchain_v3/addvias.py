# add GND vias next to converter GND pins and input/output capacitor GND pads (P-3), on the finished board
import sys,math,pickle,json,subprocess,collections; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew, numpy as np
P='/home/claude/work/out/Capsule_HW_v3/main_v3/capsule_main_v3.kicad_pcb'
st=pickle.load(open('/home/claude/work/stage/main_s1.pkl','rb')); b=pcbnew.LoadBoard(P); p=K.PCB(b,100,100); p.out=P
p.outline_pts=st['outline_pts']; p.kos=st['kos']; p.rblocks=st['rblocks']; p.slots=st['slots']; p.rasterize(); p.setfat(st['FAT'])
M=pcbnew.ToMM; nid=p.nid['GND']
def gv(): return [(M(t.GetPosition().x)-100,M(t.GetPosition().y)-100) for t in b.GetTracks() if t.Type()==pcbnew.PCB_VIA_T and t.GetNetname()=='GND']
targets=[('U2','1',3),('U3','1',3),('U4','2',3)]+[(c,None,2) for c in ('C1','C2','C9','C51','C6','C7','C10','C11','C12','C13','C14','C3','C52')]
rep=[]
for ref,num,want in targets:
    fp=p.fp[ref]; pad=[q for q in fp.Pads() if q.GetNetname()=='GND' and (num is None or q.GetNumber()==num)][0]; x,y=M(pad.GetPosition().x)-100,M(pad.GetPosition().y)-100
    have=sum(1 for vx,vy in gv() if math.dist((x,y),(vx,vy))<=2.0); added=0
    cands=sorted(((x+r*math.cos(a),y+r*math.sin(a)) for r in (0.9,1.1,1.3,1.5,1.7,1.9) for a in np.arange(0,2*math.pi,math.pi/12)),key=lambda c:math.dist(c,(x,y)))
    for cx,cy in cands:
        if have+added>=want: break
        cx,cy=round(round(cx/0.05)*0.05,2),round(round(cy/0.05)*0.05,2); ok=p._viaok(nid,0.2,0.6,(0,p.gh,0,p.gw))
        if ok[int(round(cy/0.05)),int(round(cx/0.05))]: p.via('GND',cx,cy); added+=1
    rep.append((ref,num or pad.GetNumber(),have,added))
print(rep); p.fill(); p.save()
out=P.replace('.kicad_pcb','-drc.json'); subprocess.run(['kicad-cli','pcb','drc','--format','json','--severity-all','--units','mm','--schematic-parity','-o',out,P],capture_output=True)
d=json.load(open(out)); print(dict(collections.Counter((v['severity'],v['type']) for v in d['violations'])),'unconnected',len(d['unconnected_items']))
