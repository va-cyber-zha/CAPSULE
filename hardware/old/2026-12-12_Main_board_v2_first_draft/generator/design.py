# Capsule main board v2 - design netlist (symbols S, nets N)
S=[];N={}
R0603="Resistor_SMD:R_0603_1608Metric";C0603="Capacitor_SMD:C_0603_1608Metric";C0805="Capacitor_SMD:C_0805_2012Metric"
def sym(ref,lib,name,val,fp="",lcsc="",**props):
    d={"library":lib,"symbol_name":name,"reference":ref,"value":val}
    if fp:d["footprint"]=fp
    pr={}
    if lcsc: pr["LCSC"]=lcsc
    pr.update(props)
    if pr: d["properties"]=pr
    S.append(d)
def con(net,*pins): N.setdefault(net,[]).extend(pins)
def R(ref,val,a,b,fp=R0603): sym(ref,"Device","R",val,fp); con(a,ref+".1"); con(b,ref+".2")
def C(ref,val,a,b="GND",fp=C0603,v=""):
    sym(ref,"Device","C",val+(" "+v if v else ""),fp); con(a,ref+".1"); con(b,ref+".2")
G="Capsule_Global"
# ================= POWER INPUT (12 V battery)
sym("J1","Connector_Generic","Conn_01x02","BATT 12V","Connector_JST:JST_PH_B2B-PH-K_1x02_P2.00mm_Vertical")
con("VBAT_IN","J1.1");con("GND","J1.2")
sym("F1","Device","Polyfuse","2A hold","Fuse:Fuse_1206_3216Metric");con("VBAT_IN","F1.1");con("VBAT_F","F1.2")
sym("D1","Device","D_Schottky","SS34","Diode_SMD:D_SMA");con("+12V","D1.1");con("VBAT_F","D1.2")
sym("D2","Device","D_TVS","SMBJ15CA","Diode_SMD:D_SMB");con("+12V","D2.1");con("GND","D2.2")
C("C1","10u","+12V",fp=C0805,v="25V");C("C2","10u","+12V",fp=C0805,v="25V");C("C3","100n","+12V",v="25V")
R("R1","1M","+12V","VBAT_SENSE");R("R2","220k","VBAT_SENSE","GND");C("C4","100n","VBAT_SENSE")
# 12 V -> 5 V
sym("U2","Regulator_Switching","TPS563201","TPS563201DDCR","Package_TO_SOT_SMD:SOT-23-6","C116592")
con("GND","U2.1");con("SW_5V","U2.2");con("+12V","U2.3");con("FB_5V","U2.4");con("EN_5V","U2.5");con("BST_5V","U2.6")
R("R3","100k","+12V","EN_5V");C("C5","100n","BST_5V","SW_5V")
sym("L1","Device","L","4.7u 3A","Inductor_SMD:L_Changjiang_FXL0630");con("SW_5V","L1.1");con("+5V","L1.2")
R("R4","56k","+5V","FB_5V");R("R5","10k","FB_5V","GND")
C("C6","22u","+5V",fp=C0805,v="10V");C("C7","22u","+5V",fp=C0805,v="10V")
# 12 V -> 3.8 V LTE rail, EN = LTE power switch
sym("U3","Regulator_Switching","TPS563201","TPS563201DDCR","Package_TO_SOT_SMD:SOT-23-6","C116592")
con("GND","U3.1");con("SW_LTE","U3.2");con("+12V","U3.3");con("FB_LTE","U3.4");con("LTE_EN","U3.5");con("BST_LTE","U3.6")
R("R6","100k","LTE_EN","GND");C("C8","100n","BST_LTE","SW_LTE");C("C9","10u","+12V",fp=C0805,v="25V")
sym("L2","Device","L","3.3u 3A","Inductor_SMD:L_Changjiang_FXL0630");con("SW_LTE","L2.1");con("VBAT_LTE","L2.2")
R("R7","39k","VBAT_LTE","FB_LTE");R("R8","10k","FB_LTE","GND")
C("C10","22u","VBAT_LTE",fp=C0805,v="10V");C("C11","22u","VBAT_LTE",fp=C0805,v="10V")
# USB 5 V OR-ing
sym("D3","Device","D_Schottky","SS34","Diode_SMD:D_SMA");con("+5V","D3.1");con("VBUS","D3.2")
# 5 V -> 3.3 V
sym("U4","Regulator_Switching","TLV62569DBV","TLV62569DBVR","Package_TO_SOT_SMD:SOT-23-5","C141836")
con("+5V","U4.1","U4.4");con("GND","U4.2");con("SW_3V3","U4.3");con("FB_3V3","U4.5")
C("C12","10u","+5V",fp=C0805,v="10V")
sym("L3","Device","L","2.2u 3A","Inductor_SMD:L_Changjiang_FXL0630");con("SW_3V3","L3.1");con("+3V3","L3.2")
R("R9","100k","+3V3","FB_3V3");R("R10","22.1k","FB_3V3","GND");C("C13","22u","+3V3",fp=C0805,v="10V");C("C14","22u","+3V3",fp=C0805,v="10V")
# 3.3 V -> 1.8 V (mic)
sym("U5","Regulator_Linear","TPS7A0518PDBV","TPS7A0518PDBVR","Package_TO_SOT_SMD:SOT-23-5","C2862322")
con("+3V3","U5.1","U5.3");con("GND","U5.2");con("+1V8","U5.5")
C("C15","1u","+3V3");C("C16","1u","+1V8")
# load switches for breakouts and external GNSS
def lsw(ref,en,out,rpd,cin,cout):
    sym(ref,"Power_Management","TPS22917DBV","TPS22917DBVR","Package_TO_SOT_SMD:SOT-23-6","C2681320")
    con("+3V3",ref+".1");con("GND",ref+".2");con(en,ref+".3");con(out,ref+".6")
    R(rpd,"100k",en,"GND");C(cin,"1u","+3V3");C(cout,"10u",out,fp=C0805,v="10V")
lsw("U6","LORA_EN","+3V3_LORA","R11","C17","C18")
lsw("U7","HALOW_EN","+3V3_HALOW","R12","C19","C20")
lsw("U8","GNSS_EN","+3V3_GNSS","R13","C21","C22")
# ================= USB-C (DFU + logic supply)
sym("J2","Connector","USB_C_Receptacle_USB2.0_16P","USB-C","Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal")
for p in["A1","A12","B1","B12","SH"]:con("GND","J2."+p)
for p in["A4","A9","B4","B9"]:con("VBUS","J2."+p)
con("CC1","J2.A5");con("CC2","J2.B5");con("USB_DP","J2.A6","J2.B6");con("USB_DM","J2.A7","J2.B7")
R("R14","5.1k","CC1","GND");R("R15","5.1k","CC2","GND")
sym("U9","Power_Protection","USBLC6-2SC6","USBLC6-2SC6","Package_TO_SOT_SMD:SOT-23-6")
con("USB_DP","U9.1","U9.6");con("USB_DM","U9.3","U9.4");con("VBUS","U9.5");con("GND","U9.2")
C("C23","4.7u","VBUS",fp=C0805,v="10V")
# ================= MCU
sym("U1",G,"STM32U385RGT6Q","STM32U385RGT6Q","Package_QFP:LQFP-64_10x10mm_P0.5mm","C45338544")
for p in[1,19,33,64,29,48]:con("+3V3",f"U1.{p}")
for p in[18,32,47,63,30,12]:con("GND",f"U1.{p}")
con("VDDA","U1.13")
for r in["C24","C25","C26","C27","C28"]:C(r,"100n","+3V3")
C("C29","4.7u","+3V3",fp=C0805);C("C30","4.7u","+3V3",fp=C0805)
sym("FB1","Device","FerriteBead","600R@100MHz","Inductor_SMD:L_0603_1608Metric");con("+3V3","FB1.1");con("VDDA","FB1.2")
C("C31","1u","VDDA");C("C32","100n","VDDA")
sym("L4","Device","L","2.2u","Inductor_SMD:L_0805_2012Metric");con("VLXSMPS","L4.1","U1.28");con("VDD11","L4.2","U1.31","U1.62")
C("C33","2.2u","VDD11");C("C34","2.2u","VDD11")
con("NRST","U1.7");C("C35","100n","NRST")
sym("SW1","Switch","SW_Push","RESET","Button_Switch_SMD:SW_SPST_TL3342");con("NRST","SW1.1");con("GND","SW1.2")
con("BOOT0","U1.60");R("R16","10k","BOOT0","GND")
sym("SW2","Switch","SW_Push","BOOT (DFU)","Button_Switch_SMD:SW_SPST_TL3342");con("+3V3","SW2.1");con("BOOT0_SW","SW2.2")
R("R17","1k","BOOT0_SW","BOOT0")
sym("Y1","Device","Crystal","32.768kHz","Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm");con("LSE_IN","Y1.1","U1.3");con("LSE_OUT","Y1.2","U1.4")
C("C36","10p","LSE_IN");C("C37","10p","LSE_OUT")
con("LED_DRV","U1.17");R("R18","1k","LED_DRV","LED_A")
sym("D4","Device","LED","GREEN","LED_SMD:LED_0603_1608Metric");con("GND","D4.1");con("LED_A","D4.2")
con("USB_DP","U1.45");con("USB_DM","U1.44");con("VBAT_SENSE","U1.16")
# SWD: ARM Cortex 10-pin 1.27 mm (ST-LINK V3 / J-Link)
sym("J3",G,"Conn_02x05","SWD (Cortex 10p)","Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD")
con("+3V3","J3.1");con("SWDIO","J3.2","U1.46");con("GND","J3.3","J3.5","J3.9");con("SWCLK","J3.4","U1.49");con("NRST","J3.10")
# ================= FLASH / SENSOR / MIC
con("I2C_SCL","U1.58");con("I2C_SDA","U1.59");R("R19","4.7k","+3V3","I2C_SCL");R("R20","4.7k","+3V3","I2C_SDA")
sym("U10","Sensor_Humidity","SHT4x","SHT40-AD1B","Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad","C2909890")
con("I2C_SDA","U10.1");con("I2C_SCL","U10.2");con("+3V3","U10.3");con("GND","U10.4");C("C38","100n","+3V3")
sym("U11","Memory_Flash","W25Q128JVS","W25Q128JVSIQ","Package_SO:SOIC-8_5.3x5.3mm_P1.27mm","C97521")
con("FLASH_CS","U11.1","U1.54");con("FLASH_MISO","U11.2","U1.52");con("+3V3","U11.8");con("FLASH_WP","U11.3");con("FLASH_HOLD","U11.7");R("R22","10k","+3V3","FLASH_WP");R("R23","10k","+3V3","FLASH_HOLD");con("GND","U11.4")
con("FLASH_MOSI","U11.5","U1.53");con("FLASH_SCK","U11.6","U1.51");R("R21","10k","+3V3","FLASH_CS");C("C39","100n","+3V3")
sym("U12","Logic_LevelTranslator","SN74LVC2T45DCUR","SN74LVC2T45DCUR","Package_SO:VSSOP-8_2.3x2mm_P0.5mm","C15741")
con("+3V3","U12.1","U12.5");con("MIC_CLK_3V3","U12.2","U1.55");con("MIC_THSEL_3V3","U12.3","U1.57");con("GND","U12.4")
con("MIC_THSEL","U12.6");con("MIC_CLK","U12.7");con("+1V8","U12.8");C("C40","100n","+3V3");C("C41","100n","+1V8")
sym("U13","Logic_LevelTranslator","SN74LVC2T45DCUR","SN74LVC2T45DCUR","Package_SO:VSSOP-8_2.3x2mm_P0.5mm","C15741")
con("+1V8","U13.1","U13.5");con("MIC_DATA","U13.2");con("MIC_WAKE","U13.3");con("GND","U13.4")
con("MIC_WAKE_3V3","U13.6","U1.26");con("MIC_DATA_3V3","U13.7","U1.56");con("+3V3","U13.8");C("C42","100n","+1V8");C("C43","100n","+3V3")
sym("J4","Connector_Generic","Conn_01x06","MIC (1.8V)","Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical")
con("+1V8","J4.1");con("GND","J4.2");con("MIC_CLK","J4.3");con("MIC_THSEL","J4.4");con("MIC_DATA","J4.5");con("MIC_WAKE","J4.6")
# ================= BREAKOUT SOCKETS (v2 pin-outs, power switched on this board)
# LoRa 2x08 (Ra-01SH breakout)
sym("J5",G,"Conn_02x08","LoRa breakout","Connector_PinSocket_2.54mm:PinSocket_2x08_P2.54mm_Vertical")
con("+3V3_LORA","J5.1","J5.2","J5.5");con("GND","J5.3","J5.4","J5.6","J5.14")
con("LORA_SCK","J5.7","U1.21");con("LORA_MOSI","J5.8","U1.23");con("LORA_MISO","J5.9","U1.22");con("LORA_NSS","J5.10","U1.20")
con("LORA_NRST","J5.11","U1.24");con("LORA_BUSY","J5.12","U1.50");con("LORA_DIO1","J5.13","U1.61")
con("LORA_EN","U1.14")
# HaLow 2x09 (FGH100M breakout)
sym("J6",G,"Conn_02x09","HaLow breakout","Connector_PinSocket_2.54mm:PinSocket_2x09_P2.54mm_Vertical")
con("+3V3_HALOW","J6.1","J6.2");con("GND","J6.3","J6.4","J6.6","J6.8","J6.16","J6.17","J6.18")
con("HALOW_SCK","J6.7","U1.34");con("HALOW_MOSI","J6.9","U1.36");con("HALOW_MISO","J6.10","U1.35");con("HALOW_CS","J6.11","U1.27")
con("HALOW_INT","J6.12","U1.37");con("HALOW_RESET_N","J6.13","U1.38");con("HALOW_WAKE","J6.14","U1.39");con("HALOW_BUSY","J6.15","U1.40")
con("HALOW_EN","U1.41")
# LTE 2x10 (A7672E breakout: translators, PWRKEY NPN, SIM and bulk caps on the breakout)
sym("J7",G,"Conn_02x10","LTE breakout","Connector_PinSocket_2.54mm:PinSocket_2x10_P2.54mm_Vertical")
con("VBAT_LTE","J7.1","J7.2","J7.3");con("GND","J7.4","J7.5","J7.6","J7.8","J7.19","J7.20");con("+3V3","J7.7")
con("LTE_PWRKEY","J7.10","U1.25");con("LTE_TXD","J7.11","U1.43");con("LTE_RXD","J7.12","U1.42")
con("LTE_DTR","J7.15","U1.6");con("LTE_RI","J7.16","U1.2");con("LTE_EN","U1.5")
# External GNSS module, JST-GH 6
sym("J8","Connector_Generic","Conn_01x06","GNSS ext (3.3V UART)","Connector_JST:JST_GH_SM06B-GHS-TB_1x06-1MP_P1.25mm_Horizontal")
con("+3V3_GNSS","J8.1");con("GND","J8.2");con("GNSS_TXD","J8.3","U1.8");con("GNSS_RXD","J8.4","U1.9");con("GNSS_PPS","J8.5","U1.15");con("GNSS_EXTINT","J8.6","U1.10")
con("GNSS_EN","U1.11")
# PWR flags
for i,n in enumerate(["GND","+12V","+5V","+3V3","VBAT_LTE","VDDA","VBUS","VDD11"],1):
    r=f"#FLG{i:02d}";S.append({"library":"power","symbol_name":"PWR_FLAG","reference":r,"value":"PWR_FLAG"});con(n,r+".1")
COMP={s["reference"]:dict(s) for s in S}
assert len(COMP)==len(S)
import collections
d=[p for p,c in collections.Counter(p for v in N.values() for p in v).items() if c>1]; assert not d,d
PIN2NET={p:n for n,ps in N.items() for p in ps}
POWER_SYM={"GND":"power:GND","+3V3":"power:+3V3","+5V":"power:+5V","+12V":"power:+12V","+1V8":"power:+1V8",
           "VBAT_LTE":G+":VBAT_LTE","VBUS":G+":VBUS","+3V3_HALOW":G+":+3V3_HALOW","+3V3_GNSS":G+":+3V3_GNSS","+3V3_LORA":G+":+3V3_LORA"}
