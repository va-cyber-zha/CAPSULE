# Capsule HaLow breakout v2 (Quectel FGH100MABMD, SPI). PCB starts from a copy of V0.0.3; RF section unchanged.
from dsl import *
PROJECT="capsule_halow_v2"; TITLE="Capsule HaLow breakout v2 (FGH100MABMD, SPI)"; DATE="2026-12-17"; REV="v2"; PAPER="A3"
COMMENT="FITS MAIN v3 ONLY. Switched 3.3 V comes from the main board; regulator of V0.0.3 removed"
G="Capsule";P4="0402"
sym("J1",G,"Conn_02x09","to main J6 (2x09)","Connector_PinHeader_2.54mm:PinHeader_2x09_P2.54mm_Vertical","PZ254V-12-18P","XFCN","C492426","2.54 mm 2x9 pin header, fitted on the BOTTOM side")
sym("U2",G,"FGH100M","FGH100MABMD","Capsule:Quectel_FGH100M_LGA-40_13x13mm","FGH100MABMD","Quectel","C23509203","Wi-Fi HaLow, 3.0-3.6 V, >=0.5 A; ONE reflow, max 246 C")
V="+3V3_HALOW"
con(V,"J1.1","J1.2","U2.17","U2.22","U2.4");con("GND","J1.3","J1.4","J1.6","J1.8","J1.16","J1.17","J1.18",*[f"U2.{p}" for p in(1,2,3,5,7,18,21,31,38,39)])
C("C4","10u",V,pkg="0805");C("C5","10u",V,pkg="0805");C("C6","47u",V,pkg="1206");C("C7","1u",V,pkg=P4);C("C8","100n",V,pkg=P4);C("C9","1u",V,pkg=P4);C("C10","100n",V,pkg=P4);C("C11","100n",V,pkg=P4)
con("HALOW_SCK","J1.7","U2.24");R("R26","10k",V,"HALOW_SCK",pkg=P4,dnp=True)
con("HALOW_MOSI","J1.9","U2.23");R("R6","10k",V,"HALOW_MOSI",pkg=P4)
con("HALOW_MISO","J1.10");R("R5","22R","HALOW_MISO","HALOW_SPI_MISO",pkg=P4);con("HALOW_SPI_MISO","U2.25");R("R7","10k",V,"HALOW_SPI_MISO",pkg=P4)
con("HALOW_CS","J1.11","U2.20");R("R10","10k",V,"HALOW_CS",pkg=P4)
con("HALOW_INT","J1.12","U2.26");R("R8","10k",V,"HALOW_INT",pkg=P4)
con("HALOW_RESET_N","J1.13","U2.8");R("R11","10k","HALOW_RESET_N","GND",pkg=P4)
con("HALOW_WAKE","J1.14","U2.6");R("R12","10k","HALOW_WAKE","GND",pkg=P4)
con("HALOW_BUSY","J1.15","U2.10");R("R16","10k","HALOW_BUSY","GND",pkg=P4)
con("HALOW_D2","U2.19");R("R9","47k",V,"HALOW_D2",pkg=P4)
for i,(pin,r) in enumerate(zip((11,12,13,14,15,16,30,29,28),range(17,26)),1): con(f"HALOW_GPIO{i}",f"U2.{pin}");R(f"R{r}","10k",f"HALOW_GPIO{i}","GND",pkg=P4)
for n,pin,r,tp in[("HALOW_TDO",32,"R13","TP1"),("HALOW_TMS",33,"R27","TP2"),("HALOW_TDI",34,"R28","TP3"),("HALOW_TRST",35,None,"TP4"),("HALOW_TCK",36,"R29","TP5")]:
    con(n,f"U2.{pin}")
    if r: R(r,"10k",n,"GND",pkg=P4)
    sym(tp,"Connector","TestPoint",n[6:],"TestPoint:TestPoint_Pad_D1.0mm",rating="bare pad",nobom=True);con(n,tp+".1")
con("HALOW_RF","U2.40");R("R15","0R","HALOW_RF","HALOW_ANT",pkg=P4);C("C12","10p","HALOW_RF",pkg=P4,dnp=True);C("C13","10p","HALOW_ANT",pkg=P4,dnp=True)
sym("D1","Device","D_TVS","ESD <0.05pF DNP","Diode_SMD:D_0402_1005Metric",rating="optional RF ESD, Cj < 0.05 pF, not fitted",dnp=True);con("HALOW_ANT","D1.1");con("GND","D1.2")
sym("J2","Connector","Conn_Coaxial","U.FL","Connector_Coaxial:U.FL_Hirose_U.FL-R-SMT-1_Vertical","U.FL-R-SMT-1(80)","Hirose","C88374","50 ohm U.FL receptacle");con("HALOW_ANT","J2.1");con("GND","J2.2")
flags(["GND",V])
POWER_SYM={"GND":"power:GND",V:G+":+3V3_HALOW"}
finish(globals())
def layout(A,place,row,block,pinpos):
    T=lambda x,y,t,s=1.5:A.texts.append((t,x,y,s))
    place(A,"#FLG01",380,285,0);place(A,"#FLG02",395,285,180)
    block(A,"Header to main board J6 (bottom side). v2: 1,2 = +3V3_HALOW; 3,4 = GND; 5 NC",10,15,95,110);place(A,"J1",52,62)
    T(12,105,"Why: pin-out = main v3 J6 (H-1). V0.0.3 had GND/VBAT swapped.")
    block(A,"FGH100MABMD (SPI slave). VBAT, VDD_FEM, VDD_IO all on +3V3_HALOW (HD v1.0 Table 6)",100,15,410,150);place(A,"U2",200,82)
    row(A,["C4","C5","C6","C7","C8","C9","C10","C11"],290,45);T(285,62,"C8,C9->pin 17 VBAT  C10->pin 4 VDD_FEM  C7,C11->pin 22 VDD_IO  C4-C6 bulk")
    row(A,["R6","R7","R8","R10","R9","R26"],290,85,dx=14);T(285,102,"SPI pull-ups (R9 = 47k on DATA2 in SPI mode; R26 footprint only)")
    row(A,["R11","R12","R16"],290,125,dx=14);T(285,142,"Pull-downs: module stays in reset until the MCU drives RESET_N")
    T(102,146,"Why: Quectel HD v1.0: 24=SCK 23=MOSI 25=MISO 26=INT 20=CS. Pins 9,27,37 RESERVED = open. One reflow cycle only, peak <= 246 C.")
    block(A,"Unused GPIO1-9 pulled down with 10k (HD v1.0 note 3); JTAG pulled down + test pads",10,155,300,215)
    row(A,[f"R{r}" for r in range(17,26)],25,180,dx=13);row(A,["R13","R27","R28","R29"],160,180,dx=13);T(160,200,"TRST: 10k pull-down is inside the module (no external part)");row(A,["TP1","TP2","TP3","TP4","TP5"],232,185,dx=13)
    block(A,"MISO series resistor (SCK/MOSI resistors are on the main board)",10,220,150,265);place(A,"R5",60,243,90)
    block(A,"RF: pi network (0R series, shunts not fitted), ESD footprint, U.FL. Layout unchanged from V0.0.3",305,155,410,265)
    place(A,"R15",345,185,90);place(A,"C12",325,210);place(A,"C13",365,210);place(A,"D1",382,212,270);place(A,"J2",395,188)
