# usage: DESIGN=<module> python3 build_sch.py <outdir>
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),"designs"))
from schgen import *
A=Sheet("all",D.TITLE,D.PAPER); D.layout(A,place,row,block,pinpos)
placed={r for r,*_ in A.syms}; missing=set(COMP)-placed; assert not missing,sorted(missing)
report=[]; OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True)
lib,body=emit_sheet(A,f"/{ROOT_UUID}",{n:{"all"} for n in N},report)
open(f"{OUT}/{D.PROJECT}.kicad_sch","w").write(sheet_file(A,lib,body,1,ROOT_UUID,is_root=True))
print("\n".join(report[:40]) or "no layout issues"); print("issues",len(report),"symbols",len(COMP))
