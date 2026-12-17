# Capsule_Global symbol library for the v2 main board
import os,re
from sexp import *
OLD_SCH=os.path.join(os.path.dirname(os.path.abspath(__file__)),"symbol_source.kicad_sch")  # embedded symbols of the last generated schematic
def _libsyms(text):
    i=text.index("(lib_symbols"); blk=find_block(text,i); out={}
    for m in re.finditer(r'^\(symbol "([^"]+:[^"]+)"',blk,re.M):
        out[m.group(1)]=find_block(blk,m.start())
    return out
OLD=_libsyms(open(OLD_SCH).read())
F='(effects (font (size 1.27 1.27)))'
SYMS={}
# power symbols cloned from +3V3
base=OLD["power:+3V3"]
def pw(name):
    t=base.replace('"+3V3"',f'"{name}"').replace('"+3V3_0_1"',f'"{name}_0_1"').replace('"+3V3_1_1"',f'"{name}_1_1"').replace('name \\"+3V3\\"',f'name \\"{name}\\"')
    t=t.replace('(symbol "power:+3V3"','(symbol "@@FULL@@"',1)
    return lambda full:t.replace("@@FULL@@",full)
for n in ["VBAT_LTE","VBUS","+3V3_HALOW","+3V3_GNSS","+3V3_LORA"]: SYMS[n]=pw(n)
# generic 2-row connectors, odd pins left, even pins right
def conn2(rows):
    name=f"Conn_02x{rows:02d}"; h=2.54*rows
    top=round(2.54*(rows-1)/2,2)
    y0,y1=top+1.27,top-2.54*(rows-1)-1.27
    pins=[]
    for i in range(rows):
        y=round(top-2.54*i,2)
        pins.append(f'(pin passive line (at -5.08 {y:g} 0) (length 3.81) (name "Pin_{2*i+1}" {F}) (number "{2*i+1}" {F}))')
        pins.append(f'(pin passive line (at 5.08 {y:g} 180) (length 3.81) (name "Pin_{2*i+2}" {F}) (number "{2*i+2}" {F}))')
    pr=(f'(property "Reference" "J" (at 0 {y0+1.27:g} 0) {F})\n(property "Value" "{name}" (at 0 {y1-1.27:g} 0) {F})\n'
        f'(property "Footprint" "" (at 0 0 0) (hide yes) {F})\n(property "Datasheet" "" (at 0 0 0) (hide yes) {F})\n'
        f'(property "Description" "Generic connector, double row, 02x{rows:02d}, odd/even pin numbering" (at 0 0 0) (hide yes) {F})\n')
    body=f'(rectangle (start -1.27 {y0:g}) (end 1.27 {y1:g}) (stroke (width 0.254) (type default)) (fill (type background)))'
    def make(full):
        return (f'(symbol "{full}" (pin_names (offset 1.016) (hide yes)) (exclude_from_sim no) (in_bom yes) (on_board yes)\n{pr}'
                f'(symbol "{name}_0_1" {body})\n(symbol "{name}_1_1"\n'+"\n".join(pins)+')\n(embedded_fonts no))')
    return name,make
for r in (5,8,9,10):
    n,m=conn2(r); SYMS[n]=m
# MCU symbol from the Rev B project
mcu=OLD.get("Capsule:STM32U385RGT6Q") or OLD["Capsule_Global:STM32U385RGT6Q"]
SYMS["STM32U385RGT6Q"]=lambda full,t=mcu: re.sub(r'^\(symbol "[^"]*"',f'(symbol "{full}"',t,count=1)
LIBNAME="Capsule_Global"
def lib_file():
    out=[]
    for n,f in SYMS.items():
        out.append(f(n))
    return "(kicad_symbol_lib (version 20251024) (generator \"capsule_gen\") (generator_version \"10.0\")\n"+"\n".join(out)+"\n)\n"
