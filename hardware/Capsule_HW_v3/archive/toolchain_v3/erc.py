import json,subprocess,sys,collections,os
def erc(sch,out=None,show=4):
    out=out or sch.replace('.kicad_sch','-erc.json')
    r=subprocess.run(['kicad-cli','sch','erc','--format','json','--severity-all','-o',out,sch],capture_output=True,text=True)
    d=json.load(open(out)); v=[x for s in d.get('sheets',[]) for x in s.get('violations',[])]
    c=collections.Counter((x['severity'],x['type']) for x in v); print('ERC',os.path.basename(sch),dict(c) or 'clean (0 violations)')
    seen=collections.Counter()
    for x in v:
        k=x['type']; seen[k]+=1
        if seen[k]<=show: print('  ',x['severity'],k,'|',x.get('description','')[:60],'|',' ; '.join(i.get('description','')[:50] for i in x.get('items',[])))
    return v
if __name__=="__main__": erc(sys.argv[1])
