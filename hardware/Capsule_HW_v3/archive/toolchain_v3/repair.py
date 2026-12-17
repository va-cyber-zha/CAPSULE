# fresh-process repair: drop tracks that short (per DRC), re-route any open nets on a complete raster, refill, DRC
import sys,json,re; sys.path.insert(0,'/home/claude/work/kit')
from sexp import find_block
import pcbkit as K, pcbnew
path,W,H=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); skip=set(sys.argv[4].split(',')) if len(sys.argv)>4 else set()
d=json.load(open(path.replace('.kicad_pcb','-drc.json'))); ids=set()
for v in d['violations']:
    if v['type'] in ('shorting_items','tracks_crossing','clearance'):
        for it in v['items']:
            if it['description'].startswith('Track') and 'GND' not in it['description']: ids.add(it['uuid']); break
t=open(path).read(); n=0
for u in ids:
    i=t.find(f'(uuid "{u}")')
    if i<0: continue
    j=t.rfind('\n\t(segment',0,i); blk=find_block(t,j+2)
    if f'(uuid "{u}")' in blk: t=t[:j]+t[j+2+len(blk):]; n+=1
open(path,'w').write(t); b=pcbnew.LoadBoard(path); p=K.PCB(b,W,H); p.out=path
bb=b.GetBoardEdgesBoundingBox(); p.outline_pts=[(0,0),(W,0),(W,H),(0,H)]
for z in b.Zones():
    if z.GetZoneName().startswith('pour') or z.GetIsRuleArea(): continue
p.rasterize(); nets=[x for x in p.NET if x not in skip and x.lstrip('/') not in skip]
for name in nets: p.route(name,quiet=True)
p.retry(); p.fill(); print('removed',n,'still failing',p.fail); p.drc(show=4)
