# Capsule LTE breakout v2 (SIMCom A7672E-LASE). Boost converter of rev A removed: VBAT_LTE 3.78 V comes from the main board.
from dsl import *
PROJECT="capsule_lte_v2"; TITLE="Capsule LTE breakout v2 (A7672E-LASE)"; DATE="2026-12-17"; REV="v2"; PAPER="A3"
COMMENT="FITS MAIN v3 ONLY. Module, bulk capacitance, 1.8 V level shifting, SIM, PWRKEY/RESET drivers, USB debug"
G="Capsule";P4="0402";V="VBAT_LTE"
sym("J1",G,"Conn_02x10","to main J7 (2x10)","Connector_PinHeader_2.54mm:PinHeader_2x10_P2.54mm_Vertical","PZ254V-12-20P","XFCN","C492427","2.54 mm 2x10 pin header, fitted on the BOTTOM side")
sym("U2",G,"A7672E","A7672E-LASE","Capsule:SIMCom_A7672E_LCC-LGA-124_24x24mm","A7672E (LASE)","SIMCom","C6116733","LTE Cat 1 + GSM, VBAT 3.4-4.2 V, 2 A peaks")
GNDP=(2,17,18,29,39,45,46,54,58,59,61,62,63,64,65,*range(69,90),91,92,94)
con(V,"J1.1","J1.2","J1.3","U2.55","U2.56","U2.57");con("GND","J1.4","J1.5","J1.6","J1.8","J1.19","J1.20",*[f"U2.{p}" for p in GNDP]);con("+3V3","J1.7")
sym("C4","Device","C_Polarized","330u 6.3V polymer","Capacitor_Tantalum_SMD:CP_EIA-7343-31_Kemet-D","T520D337M006ATE045","KEMET","C600593","330 uF 6.3 V polymer tantalum, ESR 45 mohm, D case (7343)");con(V,"C4.1");con("GND","C4.2")
C("C5","22u",V,pkg="0805");C("C6","22u",V,pkg="0805");C("C7","22u",V,pkg="0805");C("C8","1u",V,pkg=P4);C("C9","100n",V,pkg=P4);C("C10","33p",V,pkg=P4);C("C11","10p",V,pkg=P4)
sym("D1","Device","D_TVS","SMF5.0A","Diode_SMD:D_SOD-123F","SMF5.0A","Slkor","C193402","5.0 V standoff: does not conduct at 4.2 V");con(V,"D1.1");con("GND","D1.2")
# level shifting 1.8 V <-> 3.3 V
con("LTE_1V8","U2.15")
TX=dict(fp="Package_SO:TSSOP-14_4.4x5mm_P0.65mm",mpn="TXS0104EPWR",mfr="Texas Instruments",lcsc="C44955",rating="4-bit auto-direction translator")
for u,ca,cb in(("U3","C12","C14"),("U4","C13","C15")):
    sym(u,"Logic_LevelTranslator","TXS0104EPW","TXS0104EPW",**TX);con("LTE_1V8",u+".1",u+".8");con("+3V3",u+".14");con("GND",u+".7");C(ca,"100n","LTE_1V8");C(cb,"100n","+3V3")
for a,up,b,jp in[("LTE_TXD_1V8","U2.9","U3.2","U3.13"),("LTE_RXD_1V8","U2.10","U3.3","U3.12"),("LTE_RTS_1V8","U2.8","U3.4","U3.11"),("LTE_CTS_1V8","U2.7","U3.5","U3.10"),
                 ("LTE_DTR_1V8","U2.3","U4.2","U4.13"),("LTE_RI_1V8","U2.4","U4.3","U4.12"),("LTE_STATUS_1V8","U2.66","U4.4","U4.11")]:
    con(a,up,b);con(a[:-4],jp)
for n,p in[("LTE_TXD",11),("LTE_RXD",12),("LTE_RTS",13),("LTE_CTS",14),("LTE_DTR",15),("LTE_RI",16),("LTE_STATUS",17)]: con(n,f"J1.{p}")
R("R8","10k","LTE_SPARE_1V8","GND");con("LTE_SPARE_1V8","U4.5")
# PWRKEY / RESET open-collector drivers, NETLIGHT LED
NPN=dict(fp="Package_TO_SOT_SMD:SOT-23",mpn="MMBT3904",mfr="JSCJ",lcsc="C20526",rating="NPN 40 V 200 mA")
for q,inp,base,out,rs,rp in[("Q1","LTE_PWRKEY","LTE_PWRKEY_B","LTE_PWRKEY_N","R4","R5"),("Q2","LTE_RESET","LTE_RESET_B","LTE_RESET_N","R6","R7")]:
    sym(q,"Transistor_BJT","MMBT3904","MMBT3904",**NPN);con(base,q+".1");con("GND",q+".2");con(out,q+".3");R(rs,"4.7k",inp,base);R(rp,"47k",base,"GND")
con("LTE_PWRKEY","J1.10");con("LTE_RESET","J1.18");con("LTE_PWRKEY_N","U2.1");con("LTE_RESET_N","U2.16")
sym("Q3","Transistor_BJT","MMBT3904","MMBT3904",**NPN);con("LTE_NET_B","Q3.1");con("GND","Q3.2");con("LTE_LED_K","Q3.3");R("R12","4.7k","LTE_NETLIGHT","LTE_NET_B");con("LTE_NETLIGHT","U2.52")
sym("D2","Device","LED","NET green","LED_SMD:LED_0603_1608Metric","KT-0603G","Hubei KENTO","C12624","green 0603");con("LTE_LED_K","D2.1");con("LTE_LED_A","D2.2");R("R13","1k","+3V3","LTE_LED_A")
# SIM
sym("J2","Connector","SIM_Card_Shielded","nano-SIM","Connector_Card:nanoSIM_GCT_SIM8060-6-0-14-00","SIM8060-6-0-14-00-A","GCT","C6296715","nano-SIM push-pull holder")
con("SIM_VDD","J2.1","U2.30");con("SIM_RST","J2.2");con("SIM_CLK","J2.3");con("GND","J2.5","J2.SH");con("SIM_DATA","J2.7")
for r,a,b in[("R9","SIM_RST_M","SIM_RST"),("R10","SIM_CLK_M","SIM_CLK"),("R11","SIM_DATA_M","SIM_DATA")]: R(r,"22R",a,b)
con("SIM_RST_M","U2.33");con("SIM_CLK_M","U2.32");con("SIM_DATA_M","U2.31");C("C16","100n","SIM_VDD");C("C17","33p","SIM_VDD",pkg=P4)
sym("U5","Power_Protection","SRV05-4","SRV05-4","Package_TO_SOT_SMD:SOT-23-6","SRV05-4-P-T7","ProTek Devices","C85364","4-line low-cap ESD array");con("SIM_RST","U5.1");con("GND","U5.2");con("SIM_CLK","U5.3");con("SIM_DATA","U5.4");con("SIM_VDD","U5.5")
# USB / boot debug header, log UART pads
sym("J3","Connector_Generic","Conn_02x03_Odd_Even","USB/BOOT debug","Connector_PinHeader_1.27mm:PinHeader_2x03_P1.27mm_Vertical","","","","1.27 mm 2x3 header (fit only for firmware update)")
con("LTE_VBUS","J3.1","U2.24");con("GND","J3.2","J3.6");con("LTE_USB_DP","J3.3","U2.27");con("LTE_USB_DM","J3.4","U2.28");con("LTE_USB_BOOT","J3.5","U2.6")
con("LTE_LOG_TX","U2.23");con("LTE_LOG_RX","U2.22")
for tp,n in[("TP1","LTE_LOG_TX"),("TP2","LTE_LOG_RX"),("TP3",V)]: sym(tp,"Connector","TestPoint",n,"TestPoint:TestPoint_Pad_D1.5mm",rating="bare pad",nobom=True);con(n,tp+".1")
# RF
con("LTE_RF","U2.60");R("R14","0R","LTE_RF","LTE_ANT",pkg=P4);C("C18","10p","LTE_RF",pkg=P4,dnp=True);C("C19","10p","LTE_ANT",pkg=P4,dnp=True)
sym("D3","Device","D_TVS","ESD <0.2pF DNP","Diode_SMD:D_0402_1005Metric",rating="optional RF ESD footprint, not fitted",dnp=True);con("LTE_ANT","D3.1");con("GND","D3.2")
sym("J4","Connector","Conn_Coaxial","U.FL","Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical","U.FL-R-SMT-1(80)","Hirose","C88374","50 ohm U.FL receptacle");con("LTE_ANT","J4.1");con("GND","J4.2")
flags(["GND",V,"+3V3"])
POWER_SYM={"GND":"power:GND",V:G+":VBAT_LTE","+3V3":"power:+3V3"}
finish(globals())
def layout(A,place,row,block,pinpos):
    T=lambda x,y,t,s=1.5:A.texts.append((t,x,y,s))
    place(A,"#FLG01",375,280,0);place(A,"#FLG02",390,280,180);place(A,"#FLG03",403,280,180)
    block(A,"Header to main board J7 (bottom side)",10,15,95,120);place(A,"J1",52,68);T(12,116,"1-3 VBAT_LTE 3.78 V from main; 9 NC (boost removed)")
    block(A,"VBAT_LTE bulk + decoupling at pins 55-57 (smallest value closest); TVS that does not conduct at 4.2 V",100,15,300,75)
    row(A,["C4","C5","C6","C7","C8","C9","C10","C11"],115,42,dx=13);place(A,"D1",235,45,270);place(A,"TP3",260,45)
    T(102,71,"Why: A7672X HD V1.04 asks >= 300 uF when the source can give 2 A. 330 uF polymer + 66 uF ceramic; converter + 44 uF are on the main board (P-4).")
    block(A,"A7672E-LASE. All I/O is 1.8 V. GNSS_ANT (90) and BT_ANT (93) stay open",100,80,300,285);place(A,"U2",200,180)
    block(A,"Level shifting 1.8 V <-> 3.3 V (TXS0104E, VCCA from module VDD_1V8)",305,15,410,150);place(A,"U3",355,50);place(A,"U4",355,105);row(A,["C12","C14","C13","C15","R8"],318,135,dx=11)
    block(A,"PWRKEY / RESET drivers (open collector, pull-ups inside the module) + NETLIGHT LED",305,155,410,270)
    place(A,"Q1",335,180);row(A,["R4","R5"],365,182,dx=12);place(A,"Q2",335,212);row(A,["R6","R7"],365,214,dx=12);place(A,"Q3",335,246);row(A,["R12","R13"],365,246,dx=12);place(A,"D2",398,246,90)
    block(A,"nano-SIM: 22R series, ESD array at the holder",10,125,95,215);place(A,"J2",45,160);row(A,["R9","R10","R11","C16","C17"],22,198,dx=11);place(A,"U5",75,140)
    block(A,"USB / USB_BOOT debug header + log UART pads",10,220,95,285);place(A,"J3",45,250);row(A,["TP1","TP2"],75,255,dx=10)
    T(12,282,"USB_BOOT must not be low at power-up: header only.")
    block(A,"RF: 50 ohm, pi network (0R fitted), ESD footprint, U.FL",305,275,370,290)
    place(A,"R14",150,265,90);place(A,"C18",130,275);place(A,"C19",172,275);place(A,"D3",190,276,270);place(A,"J4",215,262)
