import sys; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew, pickle, collections
from pcbkit import F,B,IN1,IN2
R='/home/claude/work/out/Capsule_HW_v3/main_v3/'
st=pickle.load(open('/home/claude/work/stage/main_s1.pkl','rb')); b=pcbnew.LoadBoard('/home/claude/work/stage/main_s1.kicad_pcb'); p=K.PCB(b,100,100); p.out=R+'capsule_main_v3.kicad_pcb'
p.outline_pts=st['outline_pts']; p.kos=st['kos']; p.rblocks=st['rblocks']; p.slots=st['slots']; SK=st['SK']; p.rasterize(); p.setfat(st['FAT'])
todo=[]
for name in p.NET:
    if name in SK or name.lstrip('/') in SK: continue
    pads=[q for fp in p.b.GetFootprints() for q in fp.Pads() if q.GetNetname()==name]
    if len(pads)<2: continue
    xs=[q.GetPosition().x for q in pads]; ys=[q.GetPosition().y for q in pads]; todo.append((K.MM(max(xs)-min(xs)+max(ys)-min(ys)),name))
p.begin(); bad=p.rrr([n for _,n in sorted(todo)],verbose=False,maxit=5000); print('RRR unrouted ->',bad,'rips',sum(p.rips.values())); p.commit()
p.zone('GND',IN1,zname='pour GND L2',inset=0.3); p.zone('+3V3',IN2,zname='pour +3V3 L3',inset=0.3)
p.zone('VBAT_LTE',F,[(3.2,47.0),(9.6,47.0),(9.6,55.0),(3.2,55.0)],prio=2,zname='VBAT_LTE F',solid=True); p.zone('VBAT_LTE',B,[(3.2,45.0),(9.6,45.0),(9.6,55.0),(3.2,55.0)],prio=2,zname='VBAT_LTE B',solid=True)
p.zone('GND',F,zname='pour GND F',inset=0.3); p.zone('GND',B,zname='pour GND B',inset=0.3)
p.fill(); n=p.stitch(pitch=5.0,c=0.3); p.fill()
S=pcbnew.F_SilkS
for t,x,y,s_ in (('CAPSULE MAIN v3  2026-12-17',27,97.6,1.0),('BATT 9-15V',9.0,3.6,1.0),('+',15.4,11.0,1.4),('-',15.4,17.6,1.4),('J6: HaLow v2 ONLY',76,36.0,1.0),('J5: LoRa v2',76,78.9,0.9),('J7: LTE v2',22,60.0,1.0),
  ('RESET',72.8,91.6,0.8),('BOOT',81.0,91.6,0.8),('SWD',61.0,90.6,0.8),('MIC 1V8',57.6,76.6,0.8),('GNSS',92.2,84.5,0.8),('I2C',92.4,51.6,0.8),('USB',45.0,9.6,0.8),('LED',90.4,97.0,0.8)): p.text(t,x,y,s_,S)
import collections
print('silk',p.silk_refs(hide=())); print('stitch',n,'fail',p.fail); p.png('/tmp/main_dbg.png',2); d=p.drc(show=0)
print('CY',[' '.join(i['description'].split()[-1] for i in v['items']) for v in d['violations'] if v['type']=='courtyards_overlap'])
print('OPEN',sorted({i['description'].split('[')[1].split(']')[0] for u in d['unconnected_items'] for i in u['items'][:1]}))
print('ERR',[(v['type'],[i['description'][:38] for i in v['items']]) for v in d['violations'] if v['severity']=='error' and v['type']!='courtyards_overlap'][:8])
