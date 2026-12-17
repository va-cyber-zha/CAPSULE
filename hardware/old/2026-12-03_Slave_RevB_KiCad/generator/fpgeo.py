import re,os
FPDIR="/home/claude/fp"
def fptext(name): return open(os.path.join(FPDIR,name+".kicad_mod")).read()
def crtyd(name):
    t=fptext(name); xs=[];ys=[]
    for m in re.finditer(r'\(fp_(?:line|rect|poly|circle|arc)(.*?)\(layer "F\.CrtYd"\)',t,re.S):
        for a,b in re.findall(r'\((?:start|end|xy|mid|center) ([\-\d.]+) ([\-\d.]+)\)',m.group(1)):
            xs.append(float(a)); ys.append(float(b))
    if not xs:
        for a,b in re.findall(r'\(pad .*?\(at ([\-\d.]+) ([\-\d.]+)',t): xs.append(float(a)); ys.append(float(b))
    return min(xs),min(ys),max(xs),max(ys)
def pads(name):
    t=fptext(name); out=[]
    for m in re.finditer(r'\(pad "([^"]*)" (\w+) (\w+)\s*\(at ([\-\d.]+) ([\-\d.]+)',t): out.append((m.group(1),float(m.group(4)),float(m.group(5))))
    return out
