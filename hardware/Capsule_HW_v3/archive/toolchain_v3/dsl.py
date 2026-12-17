# Netlist DSL + verified parts catalogue (LCSC numbers checked against the LCSC API on 2026-12-17)
import collections
S=[];N={}
FP={"0402":"_0402_1005Metric","0603":"_0603_1608Metric","0805":"_0805_2012Metric","1206":"_1206_3216Metric"}
UR="UNI-ROYAL";YG="YAGEO";SS="Samsung Electro-Mechanics"
RT={("0603","0R"):("0603WAF0000T5E",UR,"C21189"),("0603","22R"):("0603WAF220JT5E",UR,"C23345"),("0603","33R"):("0603WAF330JT5E",UR,"C23140"),("0603","100R"):("0603WAF1000T5E",UR,"C22775"),
 ("0603","1k"):("0603WAF1001T5E",UR,"C21190"),("0603","4.7k"):("0603WAF4701T5E",UR,"C23162"),("0603","5.1k"):("0603WAF5101T5E",UR,"C23186"),("0603","10k"):("0603WAF1002T5E",UR,"C25804"),
 ("0603","13.3k"):("RC0603FR-0713K3L",YG,"C185373"),("0603","18.7k"):("0603WAF1872T5E",UR,"C22893"),("0603","22k"):("0603WAF2202T5E",UR,"C31850"),("0603","47k"):("0603WAF4702T5E",UR,"C25819"),
 ("0603","100k"):("0603WAF1003T5E",UR,"C25803"),("0603","220k"):("0603WAF2203T5E",UR,"C22961"),("0603","510k"):("0603WAF5103T5E",UR,"C23192"),("0603","1M"):("0603WAF1004T5E",UR,"C22935"),
 ("0402","0R"):("0402WGF0000TCE",UR,"C17168"),("0402","22R"):("0402WGF220JTCE",UR,"C25092"),("0402","10k"):("0402WGF1002TCE",UR,"C25744"),("0402","47k"):("0402WGF4702TCE",UR,"C25792"),
 ("1206","0R"):("1206W4F0000T5E",UR,"C17888"),("0805","0R"):("0805W8F0000T5E",UR,"C17477")}
CT={("0603","100n"):("CC0603KRX7R9BB104",YG,"C14663","50V X7R 10%"),("0603","1u"):("CL10A105KB8NNNC",SS,"C15849","50V X5R 10%"),("0603","2.2u"):("CL10A225KO8NNNC",SS,"C23630","16V X5R 10%"),
 ("0603","4.7u"):("CL10A475KO8NNNC",SS,"C19666","16V X5R 10%"),("0603","10u"):("CL10A106KP8NNNC",SS,"C19702","10V X5R 10%"),("0805","10u"):("CL21A106KAYNNNE",SS,"C15850","25V X5R 10%"),
 ("0805","22u"):("CL21A226MAQNNNE",SS,"C45783","25V X5R 20%"),("1206","10u"):("CL31A106KBHNNNE",SS,"C13585","50V X5R 10%"),("1206","22u"):("CL31A226KAHNNNE",SS,"C12891","25V X5R 10%"),
 ("1206","47u"):("CL31A476MPHNNNE",SS,"C96123","10V X5R 20%"),("0603","1n"):("CL10B102KB8NNNC",SS,"C1588","50V X7R 10%"),("0603","47p"):("CL10C470JB8NNNC",SS,"C1671","50V C0G 5%"),
 ("0603","75p"):("0603CG750J500NT","FH","C1681","50V C0G 5%"),("0603","8.2p"):("GRM1885C1H8R2DA01D","Murata","C701312","50V C0G +/-0.5pF"),("0402","100n"):("CL05B104KO5NNNC",SS,"C1525","16V X7R 10%"),
 ("0402","1u"):("CL05A105KA5NQNC",SS,"C52923","25V X5R 10%"),("0402","33p"):("0402CG330J500NT","FH","C1562","50V C0G 5%"),("0402","10p"):("CL05C100JB5NNNC",SS,"C32949","50V C0G 5%")}
def sym(ref,lib,name,val,fp="",mpn="",mfr="",lcsc="",rating="",dnp=False,nobom=False,**props):
    d={"library":lib,"symbol_name":name,"reference":ref,"value":val,"dnp":dnp,"nobom":nobom}
    if fp:d["footprint"]=fp
    pr={k:v for k,v in (("MPN",mpn),("Manufacturer",mfr),("LCSC",lcsc),("Rating",rating)) if v}; pr.update(props)
    if pr: d["properties"]=pr
    S.append(d)
def con(net,*pins): N.setdefault(net,[]).extend(pins)
def R(ref,val,a,b,pkg="0603",dnp=False):
    m,f,l=RT[(pkg,val)]; sym(ref,"Device","R",val+(" DNP" if dnp else ""),"Resistor_SMD:R"+FP[pkg],m,f,l,"1% "+pkg,dnp); con(a,ref+".1"); con(b,ref+".2")
def C(ref,val,a,b="GND",pkg="0603",dnp=False):
    m,f,l,r=CT[(pkg,val)]; sym(ref,"Device","C",val+(" DNP" if dnp else ""),"Capacitor_SMD:C"+FP[pkg],m,f,l,r+" "+pkg,dnp); con(a,ref+".1"); con(b,ref+".2")
def TP(ref,net,tht=False):
    sym(ref,"Connector","TestPoint",net,"TestPoint:TestPoint_THTPad_D2.0mm_Drill1.0mm" if tht else "TestPoint:TestPoint_Pad_D1.5mm",rating="bare pad, nothing to fit",nobom=True); con(net,ref+".1")
def flags(nets):
    for i,n in enumerate(nets,1):
        r=f"#FLG{i:02d}";S.append({"library":"power","symbol_name":"PWR_FLAG","reference":r,"value":"PWR_FLAG"});con(n,r+".1")
def finish(g):
    COMP={s["reference"]:dict(s) for s in S}; assert len(COMP)==len(S),[k for k,c in collections.Counter(s["reference"] for s in S).items() if c>1]
    d=[p for p,c in collections.Counter(p for v in N.values() for p in v).items() if c>1]; assert not d,d
    g.update(COMP=COMP,N=N,PIN2NET={p:n for n,ps in N.items() for p in ps})
