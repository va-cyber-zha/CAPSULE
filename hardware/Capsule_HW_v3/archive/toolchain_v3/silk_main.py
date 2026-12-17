import sys; sys.path.insert(0,'/home/claude/work/kit')
import pcbnew, json, subprocess, collections
P='/home/claude/work/out/Capsule_HW_v3/main_v3/capsule_main_v3.kicad_pcb'; b=pcbnew.LoadBoard(P); M=pcbnew.ToMM; F=pcbnew.FromMM
def V(x,y): return pcbnew.VECTOR2I(F(100+x),F(100+y))
def text(t,x,y,size=0.8,rot=0):
    d=pcbnew.PCB_TEXT(b); d.SetText(t); d.SetLayer(pcbnew.F_SilkS); d.SetPosition(V(x,y)); d.SetTextSize(pcbnew.VECTOR2I(F(size),F(size))); d.SetTextThickness(F(0.15)); d.SetTextAngleDegrees(rot); b.Add(d); return d
MOVE={'I2C':(96.6,45.5),'BATT 9-15V':(17.5,6.0),'+':(14.5,9.2),'-':(14.5,17.6),'SWD':(62.8,90.0),'J5: LoRa v2':(71.6,78.9),'GNSS':None}
for d in b.GetDrawings():
    if isinstance(d,pcbnew.PCB_TEXT) and d.GetLayer()==pcbnew.F_SilkS and d.GetText() in MOVE:
        if MOVE[d.GetText()] is None: d.SetText(''); d.SetLayer(pcbnew.Cmts_User)
        else: d.SetPosition(V(*MOVE[d.GetText()]))
NAME={'+12V':'12V','+5V':'5V','+3V3':'3V3','+1V8':'1V8','/VDD11':'V11','VBAT_LTE':'VLTE','+3V3_LORA':'3V LO','+3V3_HALOW':'3V HA','+3V3_GNSS':'3V GN','/NRST':'NRST','/BOOT0':'BT0','/LTE_TXD':'L_TX','/LTE_RXD':'L_RX',
      '/HALOW_SCK':'SCK','/HALOW_MOSI':'MOSI','/HALOW_MISO':'MISO','/HALOW_CS':'CS','/LTE_RESET':'L_RST','/LORA_SP15':'SP15','/LORA_SP16':'SP16','GND':'GND'}
OVR=json.load(open('/tmp/tp_ovr.json')) if len(sys.argv)>1 else {}
for fp in b.GetFootprints():
    r=fp.GetReference()
    if r.startswith('TP'):
        ref=fp.Reference(); x,y=M(fp.GetPosition().x)-100,M(fp.GetPosition().y)-100; rx,ry=M(ref.GetPosition().x)-100,M(ref.GetPosition().y)-100
        if not ref.IsVisible(): rx,ry=x,y-1.9
        if r in OVR: rx,ry=x+OVR[r][0],y+OVR[r][1]
        ref.SetVisible(False); text(NAME[fp.Pads()[0].GetNetname()],rx,ry,0.8)
    if r=='U10': fp.Reference().SetPosition(V(92.4,66.4))
    if r=='R73': fp.Reference().SetVisible(False)
for i,(t,py) in enumerate(zip(('1V8','GND','CLK','THS','DAT','WAK'),(78.6,81.14,83.68,86.22,88.76,90.0))): text(t,58.9,py,0.8)
for i,t in enumerate(('GNSS J8','1:3V3 2:GND 3:TX','4:RX 5:PPS 6:INT')): text(t,93.4,74.2+i*1.1,0.8)
pcbnew.SaveBoard(P,b)
out=P.replace('.kicad_pcb','-drc.json'); subprocess.run(['kicad-cli','pcb','drc','--format','json','--severity-all','--units','mm','--schematic-parity','-o',out,P],capture_output=True)
d=json.load(open(out)); print(dict(collections.Counter((v['severity'],v['type']) for v in d['violations'])),'unconnected',len(d['unconnected_items']),'parity',len(d.get('schematic_parity',[])))
for v in d['violations']:
    if v['type'].startswith('silk'): print('  ',v['type'],'|',' ; '.join(i['description'][:50] for i in v['items']),'@',round(v['items'][0]['pos']['x']-100,1),round(v['items'][0]['pos']['y']-100,1))
