src=open("/home/claude/sch/gen.py").read().split("# PWR flags")[0]
g={}; exec(src,g)
S=g["S"]; N=g["N"]
COMP={s["reference"]:dict(s) for s in S}
REMAP={"U1":("Capsule","STM32U385RGT6Q","Package_QFP:LQFP-64_10x10mm_P0.5mm"),
       "U5":("Capsule","E22-900M22S","Capsule:Ebyte_E22-900M22S"),
       "U2":("Capsule","FGH100MABMD","Capsule:Quectel_FGH100M"),
       "U3":("Capsule","A7672E","Capsule:SIMCom_A7672E_LGA124")}
for r,(l,s,f) in REMAP.items(): COMP[r].update(library=l,symbol_name=s,footprint=f)
FIXFP={"U11":"Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad","J9":"Connector_JAE:JAE_SIM_Card_SF72S006",
       "U12":"Package_SO:SOIC-8_5.3x5.3mm_P1.27mm","L3":"Inductor_SMD:L_Changjiang_FXL0630","L4":"Inductor_SMD:L_0805_2012Metric"}
for r,f in FIXFP.items(): COMP[r]["footprint"]=f
for i,n in enumerate(["GND","+12V","+5V","+3V3","VBAT_LTE","VBUS","VDDA"],1):
    r=f"#FLG{i:02d}"; COMP[r]=dict(library="power",symbol_name="PWR_FLAG",reference=r,value="PWR_FLAG"); N[n].append(r+".1")
PIN2NET={p:n for n,ps in N.items() for p in ps}
POWER_SYM={"GND":"power:GND","+3V3":"power:+3V3","+5V":"power:+5V","+12V":"power:+12V","+1V8":"power:+1V8",
           "VBAT_LTE":"Capsule:VBAT_LTE","VBUS":"Capsule:VBUS","+3V3_HALOW":"Capsule:+3V3_HALOW","+3V3_GNSS":"Capsule:+3V3_GNSS","VDD_1V8_LTE":"Capsule:VDD_1V8_LTE"}
