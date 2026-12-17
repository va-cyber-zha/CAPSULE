import sys
sys.path.insert(0,'/home/claude/work/proj/generator')
from sexp import parse
def q(s): return s[1:-1] if s.startswith('"') else s
def get(l,k): return [x for x in l if isinstance(x,list) and x[0]==k]
def load(path='/tmp/net.net'):
    d=parse(open(path).read())
    comps={}
    for c in get(get(d,'components')[0],'comp'):
        ref=q(get(c,'ref')[0][1]); 
        ts=get(c,'tstamps'); sp=get(c,'sheetpath')
        comps[ref]=dict(value=q(get(c,'value')[0][1]),fp=q(get(c,'footprint')[0][1]),
            tstamp=q(ts[0][1]) if ts else None,
            sheetpath=q(get(sp[0],'tstamps')[0][1]) if sp else "/",
            fields={q(get(f,'name')[0][1]):(q(f[2]) if len(f)>2 else "") for f in get(get(c,'fields')[0],'field')} if get(c,'fields') else {})
    nets={}
    for n in get(get(d,'nets')[0],'net'):
        name=q(get(n,'name')[0][1])
        nets[name]=[(q(get(x,'ref')[0][1]),q(get(x,'pin')[0][1])) for x in get(n,'node')]
    return comps,nets
if __name__=="__main__":
    c,n=load(); print(c['U1']); print([k for k in n if not k.startswith('unconnected')]); print(sum(k.startswith('unconnected') for k in n))
