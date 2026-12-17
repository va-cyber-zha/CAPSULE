import re
from sexp import *
OLD=libsyms(open("/mnt/user-data/uploads/slave board/slave_board/slave_board.kicad_sch").read())
def oldpins(full):
    return {p['num']:p for p in pins(OLD[full])}
F='(effects (font (size 1.27 1.27)))'
def pin_txt(p):
    hide=" (hide yes)" if p.get('hidden') else ""
    return (f'(pin {p["type"]} line (at {p["x"]:g} {p["y"]:g} {p["a"]}) (length {p.get("len",2.54):g}){hide} '
            f'(name "{p["name"]}" {F}) (number "{p["num"]}" {F}))')
def build_ic(name,refp,value,fp,desc,box,pinlist,lcsc=""):
    x0,y0,x1,y1=box  # y0 top (positive), y1 bottom
    props=[("Reference",refp,(x0,y0+1.27),False),("Value",value,(x0,y1-1.27),False),("Footprint",fp,(0,0),True),("Datasheet","",(0,0),True),("Description",desc,(0,0),True)]
    if lcsc: props.append(("LCSC",lcsc,(0,0),True))
    pr="".join(f'(property "{k}" "{v}" (at {a:g} {b:g} 0){" (hide yes)" if h else ""} (effects (font (size 1.27 1.27)) (justify left)))\n' for k,v,(a,b),h in props)
    body=f'(rectangle (start {x0:g} {y0:g}) (end {x1:g} {y1:g}) (stroke (width 0.254) (type default)) (fill (type background)))'
    pins_="\n".join(pin_txt(p) for p in pinlist)
    def make(full):
        return (f'(symbol "{full}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n{pr}'
                f'(symbol "{name}_0_1" {body})\n(symbol "{name}_1_1"\n{pins_})\n(embedded_fonts no))')
    return make
def layout_pins(full_old,box,left,right,top,bottom,hidden_nc,types_override={}):
    op=oldpins(full_old); x0,y0,x1,y1=box; out=[]
    def add(num,x,y,a,hide=False,typ=None,len_=2.54):
        o=op[num]; out.append(dict(num=num,name=o['name'],type=typ or types_override.get(num,o['type']),x=x,y=y,a=a,hidden=hide,len=len_))
    def side(lst,fx,fy,a):
        for i,e in enumerate(lst):
            if e is None: continue
            nums=e if isinstance(e,tuple) else (e,)
            x,y=fx(i),fy(i)
            for k,n in enumerate(nums):
                add(n,x,y,a,hide=k>0,typ=('passive' if k>0 else None))
    side(left,lambda i:x0-2.54,lambda i:y0-2.54*(i+1),0)
    side(right,lambda i:x1+2.54,lambda i:y0-2.54*(i+1),180)
    side(top,lambda i:x0+2.54*(i+1),lambda i:y0+2.54,270)
    side(bottom,lambda i:x0+2.54*(i+1),lambda i:y1-2.54,90)
    # hidden NC pins inside body on a grid
    gx=[x0+2.54*k for k in range(1,int((x1-x0)/2.54))]; gy=[y0-2.54*k for k in range(1,int((y0-y1)/2.54))]
    cells=[(a,b) for b in gy for a in gx]
    for n,(a,b) in zip(hidden_nc,cells): add(n,a,b,0,hide=True,typ='no_connect',len_=0)
    assert len(hidden_nc)<=len(cells)
    used={p['num'] for p in out}; miss=set(op)-used
    assert not miss,(full_old,sorted(miss))
    return out
SYMS={}
# ---------- STM32U385RGT6Q
box=(-20.32,48.26,20.32,-48.26)
L=[None,None,'7','60',None,'3','4',None,'28',('31','62'),None,'5','6',None,'8','9','10','11','37','38','39','40','51','52','53','2',None,'54']
R=[None,None,'14','15','16','17','20','21','22','23','41','42','43','44','45','46','49','50',None,'24','25','26','55','56','57','58','59','61','27','34','35','36']
T=[None,None,'1',None,None,('19','33','64'),None,None,'29',None,None,'48',None,None,'13']
B=[None,None,None,('18','32','47','63'),None,None,'30',None,None,'12']
P=layout_pins("Capsule_Slave:STM32U385RGT6Q",box,L,R,T,B,[])
SYMS["STM32U385RGT6Q"]=build_ic("STM32U385RGT6Q","U","STM32U385RGT6Q","Package_QFP:LQFP-64_10x10mm_P0.5mm","STM32U385RGT6Q Cortex-M33 160 MHz, 1 MB flash, LQFP64 with SMPS",box,P,"C45338544")
# ---------- E22
box=(-10.16,15.24,10.16,-15.24)
L=['9',None,'15','19','18','17','16','14','13']
R=['21',None,'6','7','8']
B=[None,None,None,('1','2','3','4','5','10','11','12','20','22')]
P=layout_pins("Capsule_E22:E22-900M22S",box,L,R,[],B,[])
SYMS["E22-900M22S"]=build_ic("E22-900M22S","U","E22-900M22S","Capsule:Ebyte_E22-900M22S","Ebyte E22-900M22S LoRa module, SX1262 + TCXO, 22 dBm, 850-930 MHz, SPI",box,P,"C411293")
# ---------- FGH100M
box=(-12.7,25.4,12.7,-27.94)
L=['17','4','22',None,'8','6',None,'24','23','25','26','19','20']
R=['40',None,'10','11','12','13','14','15','16','30','29','28','27',None,'32','33','34','35','36']
B=[None,None,None,None,('1','2','3','5','7','18','21','31','38','39')]
P=layout_pins("Capsule_FGH100M:FGH100MABMD",box,L,R,[],B,['9','37'])
SYMS["FGH100MABMD"]=build_ic("FGH100MABMD","U","FGH100MABMD","Capsule:Quectel_FGH100M","Quectel FGH100M Wi-Fi HaLow (802.11ah) module, SDIO/SPI host interface",box,P,"C23509203")
# ---------- A7672E
op=oldpins("Capsule_A7672E:A7672E")
gnd=tuple(sorted([n for n,p in op.items() if p['name']=='GND'],key=int))
used={'55','56','57','15','1','9','10','3','4','30','31','32','33','60'}|set(gnd)
nc=sorted([n for n in op if n not in used],key=int)
box=(-15.24,17.78,15.24,-15.24)
L=[('55','56','57'),None,'15',None,'1',None,'9','10','3','4']
R=['60',None,None,None,'30','31','32','33']
B=[None,None,None,None,None,gnd]
P=layout_pins("Capsule_A7672E:A7672E",box,L,R,[],B,nc)
SYMS["A7672E"]=build_ic("A7672E","U","A7672E","Capsule:SIMCom_A7672E_LGA124","SIMCom A7672E LTE Cat-1 + GSM module, LCC+LGA 24x24 mm (unused pins hidden as NC)",box,P,"C3040901")
# ---------- power symbols cloned from +3V3
base=OLD["power:+3V3"]
def pw(name):
    t=base.replace('"+3V3"',f'"{name}"').replace('"+3V3_0_1"',f'"{name}_0_1"').replace('"+3V3_1_1"',f'"{name}_1_1"').replace('name \\"+3V3\\"',f'name \\"{name}\\"')
    t=t.replace('(symbol "power:+3V3"','(symbol "@@FULL@@"',1)
    return lambda full:t.replace("@@FULL@@",full)
for n in ["VBAT_LTE","VBUS","+3V3_HALOW","+3V3_GNSS","VDD_1V8_LTE"]: SYMS[n]=pw(n)
def lib_file():
    return "(kicad_symbol_lib (version 20251024) (generator \"capsule_gen\") (generator_version \"10.0\")\n"+"\n".join(f(n) for n,f in SYMS.items())+"\n)\n"
if __name__=="__main__":
    open("Capsule.kicad_sym","w").write(lib_file()); print("ok",list(SYMS))
