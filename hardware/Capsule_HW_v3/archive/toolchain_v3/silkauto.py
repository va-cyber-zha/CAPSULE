import sys,json,subprocess,shutil
pcb,sch,key=sys.argv[1],sys.argv[2],sys.argv[3]
def warn(p):
    subprocess.run(['kicad-cli','pcb','drc','--format','json','--severity-all','--units','mm','-o','/tmp/_s.json',p],capture_output=True)
    d=json.load(open('/tmp/_s.json')); return sum(1 for v in d['violations'] if v['type'].startswith('silk')), sum(1 for v in d['violations'] if v['severity']=='error')
base=warn(pcb); best=(base,None); print('base',base)
for off in ((0,-1.5),(0,1.5),(-1.5,0),(1.5,0),(0,-3),(0,3),(-3,0),(3,0),(2,2),(-2,-2),(2,-2),(-2,2),(0,-4.5),(0,4.5),(4.5,0),(-4.5,0)):
    shutil.copy(pcb,'/tmp/_t.kicad_pcb'); shutil.copy(pcb.replace('.kicad_pcb','.kicad_pro'),'/tmp/_t.kicad_pro')
    subprocess.run(['python3','/home/claude/work/kit/fixsilk.py','/tmp/_t.kicad_pcb',sch,f'{key}={off[0]},{off[1]}'],capture_output=True)
    w=warn('/tmp/_t.kicad_pcb')
    if w<best[0]: best=(w,off)
    if w[0]<base[0] and w[1]<=base[1] and (w[0]==0 or w[0]<=base[0]-1) and w[0]==min(w[0],best[0][0]) and w[0]<=max(0,base[0]-int(sys.argv[4]) if len(sys.argv)>4 else 0): break
print('best',best)
if best[1]: subprocess.run(['python3','/home/claude/work/kit/fixsilk.py',pcb,sch,f'{key}={best[1][0]},{best[1][1]}'],capture_output=True)
