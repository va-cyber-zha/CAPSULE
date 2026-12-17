import re
def tokenize(s):
    return re.findall(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()]+',s)
def parse(s):
    toks=tokenize(s); pos=0
    def rd():
        nonlocal pos
        t=toks[pos]; pos+=1
        if t=='(':
            L=[]
            while toks[pos]!=')': L.append(rd())
            pos+=1; return L
        return t
    return rd()
def find_block(text,start):
    d=0;i=start
    while True:
        c=text[i]
        if c=='"':
            i+=1
            while text[i]!='"':
                if text[i]=='\\':i+=1
                i+=1
        elif c=='(':d+=1
        elif c==')':
            d-=1
            if d==0:return text[start:i+1]
        i+=1
def libsyms(text):
    i=text.index("(lib_symbols"); blk=find_block(text,i)
    out={}; j=0
    while True:
        k=blk.find("\n\t\t(symbol \"",j)
        if k<0:break
        b=find_block(blk,k+3); name=re.match(r'\(symbol "([^"]+)"',b).group(1); out[name]=b; j=k+3+len(b)
    return out
def pins(symtext):
    P=[]
    for m in re.finditer(r'\(pin (\w+) (\w+)\s*\(at ([\-\d.]+) ([\-\d.]+) ?([\-\d.]*)\)\s*\(length ([\d.]+)\)(.*?)\(number "([^"]*)"',symtext,re.S):
        typ,sty,x,y,a,l,mid,num=m.groups()
        hidden='(hide yes)' in mid.split('(name')[0]
        nm=re.search(r'\(name "([^"]*)"',mid).group(1)
        P.append(dict(type=typ,x=float(x),y=float(y),a=int(float(a or 0)),len=float(l),num=num,name=nm,hidden=hidden))
    return P
def bbox(symtext):
    xs=[];ys=[]
    for m in re.finditer(r'\(rectangle\s*\(start ([\-\d.]+) ([\-\d.]+)\)\s*\(end ([\-\d.]+) ([\-\d.]+)\)',symtext):
        a,b,c,d=map(float,m.groups()); xs+=[a,c]; ys+=[b,d]
    for p in pins(symtext): xs.append(p['x']); ys.append(p['y'])
    for m in re.finditer(r'\(xy ([\-\d.]+) ([\-\d.]+)\)',symtext): xs.append(float(m.group(1))); ys.append(float(m.group(2)))
    return min(xs),max(xs),min(ys),max(ys)
