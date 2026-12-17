# Capsule – slave board Rev B (all-in-one), EasyEDA Pro schematic – 3 Dec 2026

EasyEDA project: "slave pcb" (id 9794359d…a0c7), page P1, folder C:\Users\vazha\OneDrive\Documents\EasyEDA-Pro\projects\slave pcb. Built via the EasyEDA MCP bridge. All parts are LCSC-linked library parts.

## Part choices
| Function | Part | LCSC | Why |
|---|---|---|---|
| MCU | STM32U385RGT6Q (LQFP64, SMPS) | C45338544 | U3C5RIT6Q is not in the EasyEDA/LCSC library; U385RG is the same LQFP64 SMPS family (47 GPIO), fit-check doc says it is enough for a slave |
| Wi-Fi HaLow | Quectel FGH100MABMD | C23509203 | user's pick; SPI on the SDIO pins |
| LoRa | Ebyte E22-900M22S (SX1262 + TCXO, 22 dBm) | C411293 | cheapest stocked SX1262 module (~$4.6), no RF matching to design, already used in EarDrop rev A |
| GNSS | u-blox MAX-M10S-00B | C4153167 | module recommended earlier in the project |
| LTE Cat-1 + GSM | SIMCom A7672E | C3040901 | earlier LTE decision (bands B1/3/5/7/8/20 + GSM 900/1800 for Georgia) |
| 12 V -> 5 V, 12 V -> 3.8 V (LTE) | TPS563201DDCR x2 | C116592 | 3 A, 4.5-17 V in |
| 5 V -> 3.3 V | TLV62569DBVR | C141836 | 2 A |
| 3.3 V -> 1.8 V (mic) | TPS7A0518PDBVR | C2862322 | |
| GNSS / HaLow power switches | TPS22917DBVR x2 | C2681320 | |
| LTE 1.8 V UART translator | TXB0104PWR | C60708 | |
| Mic translators | SN74LVC2T45DCUR x2 | C15741 | |
| Flash / T+RH | W25Q128JVSIQ / SHT40-AD1B-R2 | C97521 / C2909890 | |
| Antennas | U.FL-R-SMT x4 | C88374 | LoRa, HaLow, GNSS, LTE |

## Feedback values
- 5 V: 56 k / 10 k -> 0.768 x 6.6 = 5.07 V, L 4.7 uH (FXL0630-4R7-M)
- 3.8 V LTE: 39 k / 10 k -> 3.76 V, L 3.3 uH, bulk 330 uF + 2 x 22 uF + 100n/33p/10p
- 3.3 V: 100 k / 22.1 k -> 3.31 V, L 2.2 uH
- VBAT sense 1 M / 220 k (15 V -> 2.7 V)

## MCU pin map (Rev B)

| Interface | Pins |
|---|---|
| LoRa SPI1 | PA5 SCK, PA6 MISO, PA7 MOSI, PA4 NSS, PB0 NRST, PA15 BUSY, PB8 DIO1, PA0 RXEN (TXEN driven by DIO2) |
| HaLow SPI2 | PB13 SCK, PB14 MISO (DATA0), PB15 MOSI (CMD), PB10 CS (DATA3), PC6 INT (DATA1), PC7 RESET_N, PC8 WAKE, PC9 GPIO0, PA8 power EN |
| GNSS LPUART1 | PC0 RX, PC1 TX, PA1 PPS, PC2 EXTINT, PC3 power EN, PH0 RESET_N |
| LTE USART1 | PA9 TX, PA10 RX (via TXB0104), PH1 DTR, PC13 RI, PB1 PWRKEY (via NPN) |
| Mic ADF1 | PB3 CLK, PB4 DATA, PB2 WAKE, PB5 THSEL (via 2 x LVC2T45, 1.8 V header H2) |
| Flash SPI3 | PC10/PC11/PC12, PD2 CS |
| I2C1 | PB6/PB7 |
| USB | PA11/PA12 |
| SWD | PA13/PA14 |
| Other | PA2 VBAT sense, PA3 LED, PH3 BOOT0, PC14/15 LSE |

All 47 GPIO are used.

## EasyEDA build status (3 Dec)
- All nets are wired: power, MCU, USB, flash, mic, LoRa, HaLow, GNSS, LTE and SIM.
- Clean-up for the user:
  1. Delete the 19 DNP duplicates: C7, C11, C15, C18, C20, C22, C24, C38, C41, C45, C47, R3, R6, R8, R10, R12, R16, R21, R23.
  2. Change the sheet frame from A4 to A1.
  3. Re-run ERC and read the PIN2PAD error.
- The KiCad version below is now the main design.

## Check before ordering
1. HaLow BUSY/GPIO0 and the VDD_FEM supply: confirm against the Quectel FGH100M hardware design guide (VDD_FEM is fed from the switched 3.3 V here).
2. MAX-M10S VIO_SEL is left open for 3.3 V I/O. A passive antenna goes on RF_IN (no LNA bias); add bias if an active antenna is used.
3. LTE runs from the 12 V battery only (no LTE on USB power).
4. C1 330 uF polarity: pin 1 is assumed +.
5. Swap U1 to STM32U3C5RIT6Q if you want the 2 MB / 640 KB part (same package; check the symbol).

---

# KiCad 10 version – Rev B, clean hierarchy + 4-layer PCB (3 Dec 2026)

Project: C:\Users\vazha\OneDrive\Documents\KiCad\10.0\projects\slave board\slave_board\ (slave_board.kicad_pro / .kicad_sch / .kicad_pcb). Same circuit and MCU pin map as the EasyEDA Rev B above. The earlier flat A0 sheet is kept in backup_revB_flat/.

## Schematic
- One A0 sheet (user preference: everything on one page). Six numbered groups, each in a red frame: 1 Power, 2 MCU, 3 USB/flash/sensor/mic, 4 LoRa + HaLow, 5 LTE + SIM, 6 GNSS. Inside each group, every functional block sits in a dashed blue frame with a title.
- Short wires join adjacent pins. Net labels connect everything else by name; power symbols are used for the rails.
- The earlier 6-sheet hierarchical version is kept in backup_hierarchical/.
- Note: if KiCad is open while the project files are rewritten from outside, it can overwrite slave_board.kicad_pro and drop the net classes and rules. Close KiCad first, or check Board Setup afterwards.
- Project library Capsule.kicad_sym (registered in sym-lib-table):
  - Redrawn STM32U385RGT6Q, E22-900M22S, FGH100MABMD and A7672E, with power pins on top, stacked GND at the bottom and signals grouped by function. The A7672E's unused pins are hidden as NC.
  - Power symbols for VBAT_LTE, VBUS, +3V3_HALOW, +3V3_GNSS and VDD_1V8_LTE.
- Changes from the flat version:
  - VBAT_LTE bulk/decoupling (C1, C12–C14) moved to the LTE sheet so they sit with the module.
  - Footprint fixes:
    - U11: Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad
    - J9: Connector_JAE:JAE_SIM_Card_SF72S006
    - U12: SOIC-8_5.3x5.3mm
    - L3: FXL0630
    - L4: 0805
- Verification:
  - ERC: 0 errors, 2 harmless warnings (flash WP/HOLD tied to +3V3 next to a PWR_FLAG).
  - Exported netlist vs the intended 99-net list: 0 split, 0 merged.

## Footprints (Capsule.pretty, registered in fp-lib-table)
- Ebyte_E22-900M22S (22 pads), Quectel_FGH100M (40 pads), SIMCom_A7672E_LGA124 (124 pads).
- Pads were converted from the LCSC/EasyEDA footprint data for C411293, C23509203 and C3040901. Pin names were cross-checked against the EasyEDA symbols, and all numbers match.
- Still to do: check against the manufacturer drawings before ordering, especially the A7672E LGA centre pads.

## PCB – 4-layer JLCPCB
- Stackup JLC04161H-7628, 1.6 mm, ENIG:

  | Layer | Thickness | Role |
  |---|---|---|
  | F.Cu | 35 µm | signals + RF |
  | 7628 prepreg | 0.2104 mm, εr 4.4 | |
  | In1.Cu | 0.5 oz | solid GND |
  | core | 1.065 mm | |
  | In2.Cu | 0.5 oz | signal / power + GND fill |
  | 7628 prepreg | 0.2104 mm | |
  | B.Cu | 35 µm | signal + GND pour |

- Board rules (JLC 4-layer capability, conservative):
  - Track and clearance: min 0.1 mm.
  - Vias: min 0.4 / 0.2 mm, annular ring 0.1 mm.
  - Holes: hole-to-hole 0.25 mm; hole clearance 0.15 mm.
  - Copper to edge: 0.3 mm.
  - Silk text: min 0.8 mm.
  - Custom rules are in slave_board.kicad_dru.
- Net classes:

  | Class | Track (mm) | Clearance (mm) | Via (mm) | Nets |
  |---|---|---|---|---|
  | Default | 0.2 | 0.15 | 0.6/0.3 | everything else |
  | Power | 0.5 | 0.2 | 0.8/0.4 | 12 V, 5 V, VBUS, switch nodes |
  | Power_3V3 | 0.3 | | | 3V3 rails, 1V8, VDDA, VDD11 |
  | LTE_PWR | 1.0 | | | VBAT_LTE |
  | RF_50R | 0.35 | 0.25 | | microstrip on L1 over In1 GND – closed-form estimate, check with the JLC impedance calculator |
  | USB_90R | 0.2 | gap 0.15 | | USB data pair |

- Board size 120 × 85 mm with 4 × M3 holes.
- Floorplan:

  | Zone | Contents |
  |---|---|
  | Left column | power – battery input and protection, 5 V and 3.3 V bucks, LDO, USB-C on the left edge, mic shifters and header |
  | Centre | HaLow at top with J6, MCU with decoupling, crystal, SWD and reset, flash, SHT40, GNSS at bottom with J7 |
  | Right | LoRa top-right with J5, nano-SIM, A7672E bottom-right with J8, LTE 3.8 V buck right next to the module |

- Routed so far:
  - 4 RF feed lines (module ANT pad to U.FL, 0.35 mm, a few mm long).
  - GND fan-out via + short track on every GND pad (168 of 170).
  - GND stitching vias around the edge.
  - GND zones on all 4 layers.
- DRC: 0 errors besides 494 "unconnected" (signals not routed yet). The "dangling via" warnings go away once zones are filled (press B in pcbnew).
- Autorouting: Freerouting is not installed on the PC, so a ready Specctra file was written to output/routing/board.dsn. GND is excluded, In1 is marked as a plane, and the net-class widths are included.
  - To route: run Freerouting on it, then use KiCad File > Import > Specctra Session (or the MCP tool route_apply_ses).
- Generator scripts (Python) for the schematic and PCB are in generator/ for reference.

## Still to do before ordering
1. Route the signals (Freerouting + clean-up by hand). Route the switch nodes and VBAT_LTE by hand first, short and wide.
2. Check the SIM card insertion direction and the USB-C opening against the board edge in 3D.
3. Fill zones, then re-run DRC.
4. The same "check before ordering" list as the EasyEDA section.
