import sys,math; sys.path+=["/home/claude/pcb","/home/claude/sch"]
from fpgeo import *; from place import *; from design import COMP
def rotp(x,y,r):
    c=round(math.cos(math.radians(r)),6); s=round(math.sin(math.radians(r)),6)
    return x*c+y*s, -x*s+y*c
def box(ref):
    n=COMP[ref]["footprint"].split(":")[1] if ref in COMP else "MountingHole_3.2mm_M3"
    x0,y0,x1,y1=crtyd(n); cx,cy,r=PL[ref]
    pts=[rotp(a,b,r) for a in (x0,x1) for b in (y0,y1)]
    return (cx+min(p[0] for p in pts),cy+min(p[1] for p in pts),cx+max(p[0] for p in pts),cy+max(p[1] for p in pts))
refs=[r for r in COMP if not r.startswith("#")]
miss=[r for r in refs if r not in PL]; print("missing",miss)
for i,(x,y) in enumerate(HOLES): PL[f"H{i+1}"]=(x,y,0)
B={r:box(r) for r in PL}
bad=0
for r,(a,b,c,d) in B.items():
    if a<0 or b<0 or c>BOARD[0] or d>BOARD[1]: print("OUT",r,[round(v,2) for v in (a,b,c,d)]); bad+=1
ks=list(B)
for i,r in enumerate(ks):
    for s in ks[i+1:]:
        A=B[r];C=B[s]
        if A[0]<C[2] and A[2]>C[0] and A[1]<C[3] and A[3]>C[1]:
            print("OVL",r,s,[round(v,2) for v in A],[round(v,2) for v in C]); bad+=1
print("bad",bad)
