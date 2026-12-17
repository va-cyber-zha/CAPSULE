from engine import *
def row(sh,refs,x,y,dx=10.16):
    for i,r in enumerate(refs): place(sh,r,x+i*dx,y)
def block(sh,title,x0,y0,x1,y1):
    sh.rects.append((x0,y0,x1,y1)); sh.texts.append((title,x0+2,y0+5,2.0))
A=Sheet("all","Complete schematic","A1")
# ---------------- column 1: POWER
block(A,"Battery input 12 V: polyfuse, reverse-polarity Schottky, 15 V TVS, battery sense",10,15,270,75)
place(A,"J1",25,45,180); place(A,"F1",50,45,90); place(A,"D1",70,45,180)
place(A,"D2",92,52,270); row(A,["C1","C2","C3"],110,52); row(A,["R1","R2","C4"],170,52)
block(A,"12 V -> 5 V buck (TPS563201, 3 A)",10,82,270,135)
place(A,"U2",40,108); row(A,["R3","C5","L1","R4","R5","C6","C7"],95,112); place(A,"D5",200,112,180)
block(A,"12 V -> 3.8 V LTE rail (TPS563201); EN from MCU = LTE power switch",10,142,270,195)
place(A,"U3",40,168); row(A,["R6","C8","C9","L2","R7","R8","C10","C11"],95,172)
block(A,"5 V -> 3.3 V buck (TLV62569, 2 A); USB VBUS OR-ed in through D3",10,202,270,258)
place(A,"U4",40,226); x,y=pinpos("U4","3"); place(A,"L3",x+17.78,y,90)
row(A,["C12","R9","R10","C13","C14"],120,232); place(A,"D3",240,228,180)
block(A,"3.3 V -> 1.8 V LDO (microphone)",10,265,140,315)
place(A,"U5",50,288); row(A,["C15","C16"],95,292)
block(A,"Power flags",145,265,270,315)
for i,r in enumerate(["#FLG01","#FLG02","#FLG03","#FLG04","#FLG05","#FLG06","#FLG07","#FLG08"]):
    place(A,r,155+i*14,290,0 if r=="#FLG01" else 180)
block(A,"Breakout / GNSS power switches (TPS22917, MCU-controlled)",10,322,270,440)
for i,(u,r,ci,co) in enumerate([("U6","R11","C17","C18"),("U7","R12","C19","C20"),("U8","R13","C21","C22")]):
    y=350+i*32; place(A,u,70,y); place(A,r,30,y+8); place(A,ci,110,y+8); place(A,co,200,y+8)
# ---------------- column 2: MCU
block(A,"STM32U385RGT6Q (LQFP64, SMPS)",280,15,560,300)
place(A,"U1",420,155)
block(A,"VDD decoupling (100 nF at each VDD pin)",280,308,560,360)
row(A,["C24","C25","C26","C27","C28","C29","C30"],295,335)
place(A,"FB1",395,335); row(A,["C31","C32"],420,335)
block(A,"SMPS inductor + VDD11",280,368,380,420)
place(A,"L4",295,395); row(A,["C33","C34"],320,395)
block(A,"32.768 kHz LSE",385,368,560,420)
place(A,"Y1",450,385); place(A,"C36",430,405); place(A,"C37",475,405)
block(A,"Reset / BOOT0 (hold BOOT + press RESET = USB DFU)",280,428,460,490)
place(A,"C35",295,460); place(A,"SW1",320,460); place(A,"R16",350,460); place(A,"SW2",380,460); place(A,"R17",420,460,90)
block(A,"Status LED",465,428,560,490)
place(A,"R18",480,450); x,y=pinpos("R18","2"); place(A,"D4",x,y+11.43,90)
block(A,"SWD - ARM Cortex 10-pin 1.27 mm (ST-LINK V3)",280,498,560,575)
place(A,"J3",420,535)
# ---------------- column 3: peripherals
block(A,"USB-C device: DFU + 5 V logic supply",570,15,830,105)
place(A,"J2",600,60); row(A,["R14","R15"],660,80); place(A,"U9",720,62); place(A,"C23",790,62)
block(A,"SPI flash 16 MB",570,112,700,185)
place(A,"U11",615,148); row(A,["R21","R22","R23","C39"],650,148)
block(A,"Temperature / humidity (I2C)",705,112,830,185)
place(A,"U10",735,150); row(A,["R19","R20","C38"],765,150)
block(A,"Microphone interface 3.3 V <-> 1.8 V (ADF1, mic on header)",570,192,830,290)
place(A,"U12",610,235); place(A,"U13",705,235); place(A,"J4",800,235)
row(A,["C40","C41"],625,272); row(A,["C42","C43"],720,272)
block(A,"Breakout socket: LoRa (Ra-01SH) 2x08",570,298,700,375)
place(A,"J5",635,335)
block(A,"Breakout socket: HaLow (FGH100M) 2x09",705,298,830,375)
place(A,"J6",770,335)
block(A,"Breakout socket: LTE (A7672E) 2x10",570,382,700,470)
place(A,"J7",635,425)
block(A,"External GNSS module (JST-GH 6, 3.3 V UART)",705,382,830,470)
place(A,"J8",760,425)
NOTES=[
 (15,70,"Why: SS34 blocks a reversed battery; TVS clamps cable spikes; 1M/220k scales 15 V to 2.7 V for the ADC (PA2)."),
 (15,130,"Why: TPS563201 = synchronous, SOT-23-6, 4.5-17 V in, 3 A; same part as the LTE rail. D5 + D3 diode-OR the buck and USB, so USB cannot back-feed the buck."),
 (15,190,"Why: LTE needs 3.4-4.2 V and 2 A bursts. Its own buck lets the MCU cut the whole rail (PH0) after AT+CPOF. Bulk caps sit on the LTE breakout."),
 (15,253,"Why: TLV62569 runs from 2.5-5.5 V, so USB VBUS (via D3) alone powers all 3.3 V logic for DFU and bench work."),
 (15,310,"Why: low-noise LDO for the 1.8 V mic I/O."),
 (15,435,"Why: each breakout / GNSS supply is cut by the MCU, so idle radios draw nothing. Drive no signal high into an unpowered breakout."),
 (285,295,"Why: STM32U385RGT6Q = same MCU as Rev B. Pin map kept; PH0 -> LTE_EN, PA0 -> LORA_EN. USB FS DFU on PA11/PA12 (HSI48, no crystal)."),
 (285,485,"Why: BOOT0 high at reset starts the ST ROM bootloader -> USB DFU (STM32CubeProgrammer)."),
 (285,570,"Why: standard 10-pin 1.27 mm Cortex header fits ST-LINK V3 MINIE / J-Link. SWO not wired (PB3 is the mic clock)."),
 (575,100,"Why: 5.1k on CC1/CC2 = USB sink, 5 V only. USBLC6 protects D+/D- and VBUS."),
 (575,370,"v2 pin-out: 1,2,5 = +3V3_LORA (switched); 15,16 spare."),
 (710,370,"v2 pin-out: 1,2 = +3V3_HALOW (switched); 5 spare (was HALOW_EN)."),
 (575,465,"v2 pin-out: 1-3 = VBAT_LTE 3.8 V from this board; 9 spare (boost removed); 13,14,17,18 not used."),
 (710,465,"GPS module is external. 3.3 V UART on LPUART1, PPS to TIM2/LPTIM1 for time-stamping."),
]
for x,y,t in NOTES: A.texts.append((t,x,y,1.5))
SHEETLIST=[A]
