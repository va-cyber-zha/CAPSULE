import sys; sys.path.insert(0,'/home/claude/work/kit')
import pcbkit as K, pcbnew
from pcbkit import F,B,IN1,IN2
R='/home/claude/work/out/Capsule_HW_v3/lora_v2/'
p=K.PCB.new(R+'capsule_lora_v2.kicad_sch','/home/claude/work/kit/base4.kicad_pcb',36,30); p.out=R+'capsule_lora_v2.kicad_pcb'
p.outline(r=1.0); p.hole('H1',3.2,3.2); p.hole('H2',32.8,3.2)
p.put('U1',18,11,90); p.put('J1',9.11,25.0,-90,'B')
p.put('C2',14.0,21.6,180); p.put('C1',17.3,21.6,0); p.put('C3',5.6,20.6,0)
p.put('R1',29.5,14.0,90); p.put('R2',31.8,14.0,90); p.put('R3',29.5,18.6,90); p.put('R4',31.8,18.6,90)
p.put('TP1',29.6,22.4); p.put('TP2',32.6,22.4); p.put('TP3',29.6,9.4); p.put('TP4',32.6,9.4)
ax,ay=p.pad('U1','1')
p.keepout([F,IN1,IN2,B],[(ax-1.5,ay-1.6),(ax+1.2,ay-1.6),(ax+1.2,ay+1.6),(ax-1.5,ay+1.6)],"ANT pad: no copper (antenna = IPEX on module)")
p.keepout([F],[(9.9,4.3),(26.1,4.3),(26.1,17.7),(9.9,17.7)],"under module: no tracks/vias on F.Cu",pour=False)
p.rasterize()
P3=[q for r in ('J1','C1','C2','C3','U1') for q in p.fp[r].Pads() if q.GetNetname()=='+3V3_LORA']
p.route('+3V3_LORA',w=0.5,c=0.2,via=False,pads=P3)
for n in ('+3V3_LORA','GND'): p.fanout(n,w=0.4)
p.autoroute(skip={'GND','+3V3_LORA'})
p.png('/tmp/lora_dbg.png',1)
p.zone('GND',IN1,zname='pour GND L2',inset=0.3); p.zone('+3V3_LORA',IN2,zname='pour +3V3_LORA L3',inset=0.3)
p.zone('GND',F,zname='pour GND F',inset=0.3); p.zone('GND',B,zname='pour GND B',inset=0.3)
p.fill(); n=p.stitch(pitch=5.0); p.fill()
S=pcbnew.F_SilkS
p.text('CAPSULE LoRa v2',3.4,12.0,0.9,S,90); p.text('Ra-01SH 2026-12-17',5.2,10.0,0.8,S,90); p.text('FITS MAIN v3 ONLY',18,29.3,0.8,S)
p.text('1',7.6,23.6,0.9,S); p.text('TXEN',29.0,24.3,0.8,S); p.text('RXEN',33.0,24.3,0.8,S); p.text('DIO2',29.0,7.5,0.8,S); p.text('DIO3',33.0,7.5,0.8,S)
p.text('HEADER J1 ON THIS (BOTTOM) SIDE',18,22.0,0.8,pcbnew.B_SilkS)
print('silk',p.silk_refs(hide=('TP',))); print('stitch',n,'fail',p.fail); p.drc()
ln,vi=p.stats(); print({k:(round(v,1),vi.get(k,0)) for k,v in ln.items()})
