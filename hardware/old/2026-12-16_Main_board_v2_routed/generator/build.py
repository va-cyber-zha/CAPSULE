import os,re,sys
from layout import *
placed={r for s in SHEETLIST for r,*_ in s.syms}
missing=set(COMP)-placed; assert not missing,missing
netsheets={n:{"all"} for n in N}
report=[]; OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A.title="Complete schematic"
lib,body=emit_sheet(A,f"/{ROOT_UUID}",netsheets,report)
body+=f'\n(text "Capsule main board v2 - power, MCU, USB-C DFU, SWD, breakout sockets. Breakouts carry the radios; this board switches their supplies." (exclude_from_sim no) (at 15 588 0) (effects (font (size 3 3) (thickness 0.6) (bold yes)) (justify left bottom)) (uuid "{U("title")}"))'
open(f"{OUT}/capsule_main_v2.kicad_sch","w").write(sheet_file(A,lib,body,1,ROOT_UUID,is_root=True))
import capsule_lib as CL
os.makedirs(f"{OUT}/Capsule_Global_Library",exist_ok=True)
open(f"{OUT}/Capsule_Global_Library/Capsule_Global.kicad_sym","w").write(CL.lib_file())
print("\n".join(report) or "no issues"); print("issues",len(report))
t=open(f"{OUT}/capsule_main_v2.kicad_sch").read()
print("symbols",len(re.findall(r'\(symbol \(lib_id',t)),"labels",t.count("(label "),"nc",t.count("(no_connect"))
