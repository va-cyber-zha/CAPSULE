# Safe clean-up of fan-out leftovers: trim dangling track ends back to the last junction (never past it), drop dangling vias only if connectivity survives.
import sys,json,math,subprocess,shutil; sys.path.insert(0,'/home/claude/work/kit')
from sexp import find_block
import pcbnew
path=sys.argv[1]; M=pcbnew.ToMM; F=pcbnew.FromMM
def drc(p):
    out='/tmp/_p2.json'; subprocess.run(['kicad-cli','pcb','drc','--format','json','--severity-all','--units','mm','-o',out,p],capture_output=True); return json.load(open(out))
def fill(p):
    b=pcbnew.LoadBoard(p); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); pcbnew.SaveBoard(p,b)
def delete(p,uuids):
    t=open(p).read(); n=0
    for u in uuids:
        i=t.find(f'(uuid "{u}")')
        if i<0: continue
        j=max(t.rfind('\n\t(via',0,i),t.rfind('\n\t(segment',0,i)); blk=find_block(t,j+2)
        if f'(uuid "{u}")' in blk: t=t[:j]+t[j+2+len(blk):]; n+=1
    open(p,'w').write(t); return n
def pt_seg(p,a,b):
    ax,ay,bx,by=a[0],a[1],b[0],b[1]; dx,dy=bx-ax,by-ay; L2=dx*dx+dy*dy
    if L2==0: return math.dist(p,a),0.0
    t=max(0,min(1,((p[0]-ax)*dx+(p[1]-ay)*dy)/L2)); return math.dist(p,(ax+t*dx,ay+t*dy)),t
for rnd in range(8):
    fill(path); d=drc(path); dang={v['items'][0]['uuid'] for v in d['violations'] if v['type']=='track_dangling'}; dv={v['items'][0]['uuid'] for v in d['violations'] if v['type']=='via_dangling'}
    un0=len(d['unconnected_items']); print('round',rnd,'dangling tracks',len(dang),'vias',len(dv),'unconnected',un0,flush=True)
    if not dang and not dv: break
    b=pcbnew.LoadBoard(path); items=list(b.GetTracks()); kill=[]; changed=0
    bynet={}
    for t in items: bynet.setdefault(t.GetNetCode(),[]).append(t)
    pads={}
    for fp in b.GetFootprints():
        for q in fp.Pads(): pads.setdefault(q.GetNetCode(),[]).append(q)
    for t in items:
        if t.m_Uuid.AsString() not in dang or t.Type()==pcbnew.PCB_VIA_T: continue
        A=(M(t.GetStart().x),M(t.GetStart().y)); B=(M(t.GetEnd().x),M(t.GetEnd().y)); lay=t.GetLayer(); w=M(t.GetWidth()); L=math.dist(A,B)
        touch=[]      # (parameter along A->B, what)
        for o in bynet[t.GetNetCode()]:
            if o is t: continue
            if o.Type()==pcbnew.PCB_VIA_T:
                c=(M(o.GetPosition().x),M(o.GetPosition().y)); dist,tt=pt_seg(c,A,B)
                if dist<=M(o.GetWidth(pcbnew.F_Cu))/2: touch.append(tt)
            elif o.GetLayer()==lay:
                for e in (o.GetStart(),o.GetEnd()):
                    c=(M(e.x),M(e.y)); dist,tt=pt_seg(c,A,B)
                    if dist<=max(w,M(o.GetWidth()))/2+0.005: touch.append(tt)
                for e,tt0 in ((A,0.0),(B,1.0)):       # our end lying on the other segment
                    dist,_=pt_seg(e,(M(o.GetStart().x),M(o.GetStart().y)),(M(o.GetEnd().x),M(o.GetEnd().y)))
                    if dist<=M(o.GetWidth())/2+0.005: touch.append(tt0)
        for q in pads.get(t.GetNetCode(),[]):
            if not q.IsOnLayer(lay): continue
            for k in range(0,21):
                tt=k/20; pnt=pcbnew.VECTOR2I(F(A[0]+(B[0]-A[0])*tt),F(A[1]+(B[1]-A[1])*tt))
                if q.HitTest(pnt): touch.append(tt)
        for z in b.Zones():
            if z.GetIsRuleArea() or z.GetNetCode()!=t.GetNetCode() or not z.IsOnLayer(lay): continue
            for k in range(0,21):
                tt=k/20; pnt=pcbnew.VECTOR2I(F(A[0]+(B[0]-A[0])*tt),F(A[1]+(B[1]-A[1])*tt))
                if z.HitTestFilledArea(lay,pnt): touch.append(tt)
        if not touch: kill.append(t.m_Uuid.AsString()); continue
        lo,hi=min(touch),max(touch)
        if hi-lo<1e-6 or (hi-lo)*L<0.02: kill.append(t.m_Uuid.AsString()); continue
        if lo>1e-6: t.SetStart(pcbnew.VECTOR2I(F(A[0]+(B[0]-A[0])*lo),F(A[1]+(B[1]-A[1])*lo))); changed+=1
        if hi<1-1e-6: t.SetEnd(pcbnew.VECTOR2I(F(A[0]+(B[0]-A[0])*hi),F(A[1]+(B[1]-A[1])*hi))); changed+=1
    pcbnew.SaveBoard(path,b); n=delete(path,kill); print('   trimmed ends',changed,'deleted segments',n,flush=True)
    if dv and not dang or (changed==0 and n==0):
        keep=set(json.load(open('/tmp/_p2_keep.json'))) if rnd and __import__('os').path.exists('/tmp/_p2_keep.json') else set()
        for u in sorted(dv-keep):
            shutil.copy(path,'/tmp/_p2_bak.kicad_pcb'); delete(path,[u]); fill(path); dd=drc(path)
            if len(dd['unconnected_items'])>un0: shutil.copy('/tmp/_p2_bak.kicad_pcb',path); keep.add(u); print('   via kept (needed)',u[:8])
        json.dump(sorted(keep),open('/tmp/_p2_keep.json','w'))
        if not (dv-keep): break
d=drc(path); import collections
print('final',dict(collections.Counter((v['severity'],v['type']) for v in d['violations'])),'unconnected',len(d['unconnected_items']))
