import os
from layout import *
import engine as E
OFF={"power":(0,12.7),"mcu":(297.18,12.7),"periph":(709.88,12.7),
     "radio":(0,284.48),"lte":(414.02,284.48),"gnss":(828.04,284.48)}
TITLE={"power":"1  POWER SUPPLY","mcu":"2  MCU - STM32U385","periph":"3  USB, FLASH, SENSOR, MICROPHONE",
       "radio":"4  LoRa + Wi-Fi HaLow","lte":"5  LTE Cat-1 + SIM","gnss":"6  GNSS"}
ALL=Sheet("all","Complete schematic","A0")
for s in SHEETLIST:
    dx,dy=OFF[s.key]
    for ref,x,y,r in s.syms:
        E.POS[ref]=("all",snap(x+dx),snap(y+dy),r); ALL.syms.append((ref,snap(x+dx),snap(y+dy),r))
    for (a,b,c,d) in s.rects: ALL.rects.append((a+dx,b+dy,c+dx,d+dy))
    for (t,x,y,sz) in s.texts: ALL.texts.append((t,x+dx,y+dy,sz))
    xs=[r[0] for r in s.rects]+[r[2] for r in s.rects]; ys=[r[1] for r in s.rects]+[r[3] for r in s.rects]
    fx0,fy0,fx1,fy1=min(xs)+dx-4,min(ys)+dy-10,max(xs)+dx+4,max(ys)+dy+4
    ALL.frames=getattr(ALL,"frames",[])+[(fx0,fy0,fx1,fy1)]
    ALL.texts.append((TITLE[s.key],fx0+3,fy0+7.5,3.5))
ALL.texts.append(("Capsule slave board Rev B - complete schematic (all blocks on one page)",20,830-60,5.0))
netsheets={n:{"all"} for n in N}
report=[]; OUT="/home/claude/sch/out_single"; os.makedirs(OUT,exist_ok=True)
path=f"/{ROOT_UUID}"
lib,body=emit_sheet(ALL,path,netsheets,report)
ALL.title="Complete schematic"
open(f"{OUT}/slave_board.kicad_sch","w").write(sheet_file(ALL,lib,body,1,ROOT_UUID,is_root=True))
print("\n".join(report) or "no issues")
import re; t=open(f"{OUT}/slave_board.kicad_sch").read()
print("symbols",len(re.findall(r'\(symbol \(lib_id',t)),"labels",t.count("(label "),"glabels",t.count("(global_label"),"size",len(t))
