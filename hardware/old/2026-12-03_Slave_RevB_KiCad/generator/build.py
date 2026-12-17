import os,json
from layout import *
placed={r for s in SHEETLIST for r,*_ in s.syms}
missing=set(COMP)-placed; assert not missing,missing
netsheets={}
for n,ps in N.items():
    netsheets[n]={POS[p.split('.')[0]][0] for p in ps}
report=[]; OUT="/home/claude/sch/out"; os.makedirs(OUT,exist_ok=True)
sheet_uuids={s.key:U("sheetsym",s.key) for s in SHEETLIST}
for i,s in enumerate(SHEETLIST):
    path=f"/{ROOT_UUID}/{sheet_uuids[s.key]}"
    lib,body=emit_sheet(s,path,netsheets,report)
    open(f"{OUT}/{s.key}.kicad_sch","w").write(sheet_file(s,lib,body,i+2,U("file",s.key)))
# root
root=Sheet("root","Overview","A4")
root.texts.append(("Capsule slave board Rev B - all-in-one radio node",20,30,3.0))
txt=[]
for i,s in enumerate(SHEETLIST):
    x=20+(i%3)*90; y=50+(i//3)*60
    txt.append(f'(sheet (at {x} {y}) (size 70 40) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no) (fields_autoplaced yes) '
               f'(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0.0000)) (uuid "{sheet_uuids[s.key]}") '
               f'(property "Sheetname" "{s.title}" (at {x} {y-0.7} 0) (effects (font (size 1.27 1.27)) (justify left bottom))) '
               f'(property "Sheetfile" "{s.key}.kicad_sch" (at {x} {y+40.6} 0) (effects (font (size 1.27 1.27)) (justify left top))) '
               f'(instances (project "{PROJECT}" (path "/{ROOT_UUID}" (page "{i+2}")))))')
notes=["Power: 12 V battery -> 5 V / 3.8 V (LTE) / 3.3 V / 1.8 V","All inter-sheet signals use global labels; power uses power symbols.",
       "Antennas: 4x U.FL (LoRa, HaLow, GNSS, LTE), 50 ohm CPWG on L1 over L2 GND."]
body="\n".join(txt)+"\n"+"\n".join(f'(text "{n}" (exclude_from_sim no) (at 20 {180+i*6} 0) (effects (font (size 1.5 1.5)) (justify left bottom)) (uuid "{U("rt",i)}"))' for i,n in enumerate(notes))
body+=f'\n(text "Capsule slave board Rev B" (exclude_from_sim no) (at 20 35 0) (effects (font (size 3 3) (thickness 0.6) (bold yes)) (justify left bottom)) (uuid "{U("rtt")}"))'
open(f"{OUT}/slave_board.kicad_sch","w").write(sheet_file(root,"(lib_symbols)",body,1,ROOT_UUID,is_root=True))
open(f"{OUT}/Capsule.kicad_sym","w").write(CL.lib_file())
print("\n".join(report) or "no issues"); print(len(report))
