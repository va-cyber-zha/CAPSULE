# text-level removal of dangling vias/tracks reported by DRC, then refill + DRC (separate process: no pcbnew Remove())
import sys,json,re; sys.path.insert(0,'/home/claude/work/kit')
from sexp import find_block
import pcbkit as K, pcbnew
path,W,H=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); types=set(sys.argv[4].split(',')) if len(sys.argv)>4 else {'via_dangling','track_dangling','holes_co_located'}
b=pcbnew.LoadBoard(path); p=K.PCB(b,W,H); p.out=path; p.fill(); p.drc(show=0)
for _ in range(3):
    d=json.load(open(path.replace('.kicad_pcb','-drc.json'))); ids=set()
    for v in d['violations']:
        if v['type'] in types and v['items']: ids.add(v['items'][0]['uuid'])
    if not ids: break
    t=open(path).read(); n=0
    for u in ids:
        i=t.find(f'(uuid "{u}")')
        if i<0: continue
        j=max(t.rfind('\n\t(via',0,i),t.rfind('\n\t(segment',0,i)); blk=find_block(t,j+2)
        if f'(uuid "{u}")' in blk: t=t[:j]+t[j+2+len(blk):]; n+=1
    open(path,'w').write(t); b=pcbnew.LoadBoard(path); p=K.PCB(b,W,H); p.out=path; p.fill(); print('pruned',n); p.drc(show=3)
