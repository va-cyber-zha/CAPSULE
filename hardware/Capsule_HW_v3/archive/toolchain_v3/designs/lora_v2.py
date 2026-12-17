# Capsule LoRa breakout v2 (Ai-Thinker Ra-01SH)
from dsl import *
PROJECT="capsule_lora_v2"; TITLE="Capsule LoRa breakout v2 (Ra-01SH)"; DATE="2026-12-17"; REV="v2"; PAPER="A4"
COMMENT="FITS MAIN v3 ONLY. Module + decoupling + header; antenna on the module's IPEX socket"
G="Capsule"
sym("J1",G,"Conn_02x08","to main J5 (2x08)","Connector_PinHeader_2.54mm:PinHeader_2x08_P2.54mm_Vertical","PZ254V-12-16P","XFCN","C492425","2.54 mm 2x8 pin header, fitted on the BOTTOM side")
sym("U1",G,"Ra-01SH","Ra-01SH","Capsule:Ai-Thinker_Ra-01SH_SMD-16_17x16mm","Ra-01SH","Ai-Thinker","C2764087","SX1262, 803-930 MHz, 2.7-3.6 V, 140 mA peak")
con("+3V3_LORA","J1.1","J1.2","J1.5","U1.3");con("GND","J1.3","J1.4","J1.6","J1.14","U1.2","U1.9","U1.16")
C("C1","10u","+3V3_LORA",pkg="0805");C("C2","100n","+3V3_LORA");C("C3","47u","+3V3_LORA",pkg="1206",dnp=True)
con("LORA_SCK","J1.7","U1.12");con("LORA_MOSI","J1.8","U1.14");con("LORA_MISO","J1.9");R("R2","33R","LORA_MISO_M","LORA_MISO");con("LORA_MISO_M","U1.13")
con("LORA_NSS","J1.10","U1.15");R("R1","100k","+3V3_LORA","LORA_NSS")
con("LORA_NRST","J1.11","U1.4");con("LORA_BUSY","J1.12","U1.10");con("LORA_DIO1","J1.13","U1.6")
con("TXEN","U1.5");con("RXEN","U1.11");R("R3","0R","TXEN","LORA_SP15",dnp=True);R("R4","0R","RXEN","LORA_SP16",dnp=True);con("LORA_SP15","J1.15");con("LORA_SP16","J1.16")
con("DIO2","U1.7");con("DIO3","U1.8")
for i,n in enumerate(["TXEN","RXEN","DIO2","DIO3"],1): TP(f"TP{i}",n)
flags(["GND","+3V3_LORA"])
POWER_SYM={"GND":"power:GND","+3V3_LORA":G+":+3V3_LORA"}
finish(globals())
def layout(A,place,row,block,pinpos):
    T=lambda x,y,t,s=1.5:A.texts.append((t,x,y,s))
    place(A,"#FLG01",250,175,0);place(A,"#FLG02",270,175,180)
    block(A,"Header to main board J5 (bottom side)",10,15,90,95);place(A,"J1",50,55)
    T(12,90,"Pin-out = main v3 J5. 15/16 spare.")
    block(A,"Ra-01SH LoRa module (SX1262) + decoupling within 2 mm of pin 3",95,15,285,95);place(A,"U1",160,52);row(A,["C1","C2","C3"],215,45);row(A,["R1","R2"],215,75,dx=14)
    T(97,90,"Why: 10u+100n at pin 3 (140 mA TX peaks); C3 47u optional. R1 keeps NSS high while the MCU is in reset. R2 damps MISO.")
    block(A,"Antenna-switch options and test pads",10,100,285,150);row(A,["R3","R4"],40,125,dx=16);row(A,["TP1","TP2","TP3","TP4"],110,128,dx=22)
    T(12,146,"Why: Ai-Thinker Ra-01SH spec V1.1 p.12: DIO2 drives the RF switch inside the module through R8 = 0R; TXEN is that same node. Leave R3/R4 open and never drive TXEN from the MCU.")
    T(12,165,"Firmware: SetDio2AsRfSwitchCtrl ON; no TCXO on DIO3 (module uses a crystal); regulator mode LDO (DC-DC parts are fitted, enable only after test).\\nNever transmit without an antenna. ANT pad (pin 1) is left without copper: the antenna is the IPEX socket on the module.\\nSupply 2.7-3.6 V. FITS MAIN v3 ONLY.",1.6)
