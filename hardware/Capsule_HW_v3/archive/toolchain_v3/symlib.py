# Symbol sources: stock KiCad 10 libs (flattening 'extends') + project library "Capsule"
import re,os
from sexp import find_block
STOCK="/usr/share/kicad/symbols"; _cache={}
def _lib(lib):
    if lib not in _cache: _cache[lib]=open(f"{STOCK}/{lib}.kicad_sym").read()
    return _cache[lib]
def _raw(text,name):
    m=re.search(r'\n\s*\(symbol "%s"\s'%re.escape(name),text)
    if not m: raise KeyError(name)
    return find_block(text,m.start()+text[m.start():].index('('))
def _props(b):
    out={}
    for m in re.finditer(r'\(property "([^"]+)"',b): out[m.group(1)]=find_block(b,m.start())
    return out
def stock(lib,name):
    t=_lib(lib); b=_raw(t,name); m=re.search(r'\(extends "([^"]+)"\)',b)
    if m:
        par=m.group(1); p=stock(lib,par)
        p=p.replace(f'(symbol "{par}"',f'(symbol "{name}"',1); p=re.sub(r'\(symbol "%s_(\d+_\d+)"'%re.escape(par),lambda k:f'(symbol "{name}_{k.group(1)}"',p)
        pp=_props(p)
        for k,v in _props(b).items():
            if k in pp: p=p.replace(pp[k],v)
            else:
                i=p.index('(symbol "',5); p=p[:i]+v+"\n\t\t"+p[i:]
        b=p
    return b
F='(effects (font (size 1.27 1.27)))'
def box(name,left,right,ref="U",w=10.16,desc=""):
    n=max(len(left),len(right)); top=round(2.54*(n-1)/2/2.54)*2.54; h=top+2.54
    pins=[]
    for i,(num,nm,ty) in enumerate(left): pins.append(f'(pin {ty} line (at {-w-2.54:g} {top-2.54*i:g} 0) (length 2.54) (name "{nm}" {F}) (number "{num}" {F}))')
    for i,(num,nm,ty) in enumerate(right): pins.append(f'(pin {ty} line (at {w+2.54:g} {top-2.54*i:g} 180) (length 2.54) (name "{nm}" {F}) (number "{num}" {F}))')
    return (f'(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)\n(property "Reference" "{ref}" (at {-w:g} {h+1.27:g} 0) {F})\n(property "Value" "{name}" (at 0 {-(top+2.54)-1.27:g} 0) {F})\n'
            f'(property "Footprint" "" (at 0 0 0) (hide yes) {F})\n(property "Datasheet" "" (at 0 0 0) (hide yes) {F})\n(property "Description" "{desc}" (at 0 0 0) (hide yes) {F})\n'
            f'(symbol "{name}_0_1" (rectangle (start {-w:g} {h:g}) (end {w:g} {-(top+2.54):g}) (stroke (width 0.254) (type default)) (fill (type background))))\n(symbol "{name}_1_1"\n'+"\n".join(pins)+')\n(embedded_fonts no))')
CUSTOM={}
def _load_custom():
    W='/home/claude/work/'
    g=open(W+'src_main/Capsule_Global_Library/Capsule_Global.kicad_sym').read(); r=open(W+'src_comms/lib/Capsule_RF.kicad_sym').read()
    for n in ["VBAT_LTE","VBUS","+3V3_HALOW","+3V3_GNSS","+3V3_LORA","Conn_02x05","Conn_02x08","Conn_02x09","Conn_02x10","STM32U385RGT6Q"]: CUSTOM[n]=_raw("\n"+g,n)
    for n in ["FGH100M","A7672E"]: CUSTOM[n]=_raw(r,n)
    CUSTOM["FGH100M"]=CUSTOM["FGH100M"].replace('"GPIO10"','"RESERVED"')
    base=CUSTOM["VBUS"]
    for n in ["+3V3_BUCK","+12V_IN","LTE_1V8","SIM_VDD"]:
        CUSTOM[n]=base.replace('"VBUS"',f'"{n}"').replace('"VBUS_0_1"',f'"{n}_0_1"').replace('"VBUS_1_1"',f'"{n}_1_1"').replace('name \\"VBUS\\"',f'name \\"{n}\\"')
    t=stock("Power_Management","TPS22917DBV"); i=t.index('(name "QOD"'); j=t.rfind('(pin ',0,i); t=t[:j]+t[j:i].replace('open_collector','passive')+t[i:]; CUSTOM["TPS22917DBV"]=t
    I,O,B,P,PW,NC="input","output","bidirectional","passive","power_in","no_connect"
    CUSTOM["Ra-01SH"]=box("Ra-01SH",[("3","3V3",PW),("4","RESET",I),("12","SCK",I),("14","MOSI",I),("13","MISO",O),("15","NSS",I),("10","BUSY",O),("6","DIO1",B),("2","GND",PW),("9","GND",PW)],
        [("1","ANT",P),("5","TXEN",B),("11","RXEN",B),("7","DIO2",B),("8","DIO3",B),("16","GND",PW)],desc="Ai-Thinker Ra-01SH SX1262 LoRa module, 803-930 MHz, SMD-16, IPEX")
_load_custom()
def get(full):
    lib,name=full.split(":",1)
    b=CUSTOM[name] if lib=="Capsule" else stock(lib,name)
    return re.sub(r'^\(symbol "[^"]*"',f'(symbol "{full}"',b,count=1)
def lib_file():
    return '(kicad_symbol_lib (version 20251024) (generator "capsule_hw_v3") (generator_version "10.0")\n'+"\n".join(CUSTOM.values())+"\n)\n"
