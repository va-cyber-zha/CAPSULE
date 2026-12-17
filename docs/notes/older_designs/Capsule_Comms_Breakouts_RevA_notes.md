# Capsule – communication breakout boards rev A (KiCad 10, 3 Nov 2026)

Files: `Capstone_Project/Capsule_Comms_Breakouts/` on Vazha's PC (and the zip `Capsule_Comms_Breakouts_revA.zip`). Four KiCad 10.0.8 projects (GNSS, LoRa, HaLow, LTE) + shared `lib/Capsule_RF`. Schematics complete; PCBs placed, **not routed**.

## Decisions (Vazha, 3 Nov)
- Each comms link is its own plug-in breakout; 2.54 mm 2-row headers, unique size per board (GNSS 2x05, LoRa 2x08, HaLow 2x09, LTE 2x10). Header on the breakout's bottom side; main board uses PinSocket_2xNN.
- Antenna: U.FL on each board edge + IPEX-to-SMA bulkhead pigtail through the enclosure wall.
- HaLow: FGH100M only, SE2435L dropped (module has its own PA on VDD_FEM).
- LoRa: chip-down like rev B (SX1262 + TCXO + Johanson 0900FM15K0039 IPD + SKY66423-11, +27 dBm).

## Boards
| Board | Size | Key parts | Power |
|---|---|---|---|
| GNSS | 36x24 | MAX-M10S, TPS22917 switch, 47 pF DC block, bias R2/L1 DNP | +3V3 switched by GNSS_EN; V_BCKP always on |
| LoRa | 44x30 | SX1262 (DC-DC, TCXO on DIO3), IPD, SKY66423 (EVB 868 MHz BOM), harmonic filter L7‖C20, C21, L8 | +3V3 for SX1262, VBAT via 2 A ferrite for FEM |
| HaLow | 44x38 | FGH100M in SPI mode (CLK/CMD=MOSI/D0=MISO/D3=CS/D1=INT), 22R series, 10k pulls | TPS63001 3.3 V buck-boost, EN from MCU (board fully off) |
| LTE | 52x50 | A7672E, TPS61022 3.82 V (536k/100k, true disconnect), 2x TXS0104E, NPN PWRKEY/RESET, nano-SIM + SRV05-4 on bottom, USB/boot 2x03 1.27 mm | VBAT up to ~2.6 A peaks |

Checks: ERC 0/0 on all four; DRC 0 errors, schematic-PCB parity clean; only "silk clipped by mask" warnings; unconnected = ratsnest (39/106/87/158).

## LTE schematic redrawn with wires (5 Nov 2026)
- Vazha asked for wires instead of net labels. `Capsule_LTE.kicad_sch` was redrawn: every signal is a wire, rails stay power symbols (GND, +3V3, VBAT, VBAT_LTE, LTE_1V8, SIM_VDD), same blocks in dashed frames. New flow: key drivers + USB/NET LED left, A7672E centre, translators / SIM / antenna middle, J1 + boost right.
- Same 55 parts, values, footprints, fields, DNP/BOM flags and symbol UUIDs; netlist connectivity identical to the label version (59 nets).
- Signal nets now carry KiCad's automatic names (e.g. `Net-(U2-RF_ANT)`), so the net-class patterns in `Capsule_LTE.kicad_pro` were updated: RF = `Net-(U2-RF_ANT)`, `Net-(J4-In)`; PWR = `VBAT`, `VBAT_LTE`, `Net-(U1-SW)`. Run Update PCB from Schematic (F8) to take the new names into the board.
- The other three breakouts still use labels.

## Findings
- FGH100MAAMD (CE) = 1 MHz, 11 dBm, 3.3 Mbit/s only; FGH100MABMD (FCC) = 21 dBm, 1–8 MHz, 32.5 Mbit/s. Design assumes ABMD (same footprint).
- FGH100M footprint: 40 pads 0.7x0.7 mm, 1.1 mm pitch, pin 1 top-left, CCW (Quectel FGH100M Hardware Design v1.0, FCC ID XMR2023FGH100M).
- A7672E: kept LCSC/EasyEDA C6116733 pad set (outer lands ±12.0 mm). Moving them to ±11.5 mm (earlier note "SIMCom Fig.4") breaks clearance to the inner LGA ring → verify against the SIMCom drawing.

## Open items before ordering
FGH100M SPI mapping/strap (Quectel); A7672E pad drawing; Johanson IPD land pattern + DC block C9; SX1262 VR_PA (47 nH/47 pF/1 µF) and TCXO coupling (220R+10pF) vs Semtech; SKY66423 match re-tune with VNA; MAX-M10S VIO_SEL and VCC_RF limit; XAL4020 saturation; LoRa/HaLow/LTE coexistence test.
