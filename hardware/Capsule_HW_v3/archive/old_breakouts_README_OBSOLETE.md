# OBSOLETE - DO NOT PLUG THESE OLD BREAKOUTS INTO MAIN v2/v3

This is the README of the superseded rev A / V0.0.3 communication boards, kept for reference only.
The HaLow V0.0.3 header has supply and ground swapped relative to main-board socket J6 and would short +3V3_HALOW to GND.
Use only lora_v2, halow_v2 and lte_v2 from Capsule_HW_v3.

---

# Capsule – communication breakout boards, rev A (KiCad 10)

Four plug-in boards, one KiCad 10 project each. All four have a complete schematic and a PCB with every part placed. Nothing is routed: there are no tracks or vias, only the ratsnest.

| Folder | Board | Size | Header to main board | Fitted on |
|---|---|---|---|---|
| `GNSS/`  | u-blox MAX-M10S + TPS22917 load switch | 36 × 24 mm | 2×05, 2.54 mm | every capsule |
| `LoRa/`  | SX1262 + 32 MHz TCXO + Johanson IPD + SKY66423-11 FEM + harmonic filter (868 MHz, +27 dBm) | 44 × 30 mm | 2×08, 2.54 mm | every capsule |
| `HaLow/` | Quectel FGH100M (SPI) + TPS63001 3.3 V buck-boost | 44 × 38 mm | 2×09, 2.54 mm | every capsule |
| `LTE/`   | SIMCom A7672E + TPS61022 3.82 V boost + 2× TXS0104E + nano-SIM | 52 × 50 mm | 2×10, 2.54 mm | masters only |

- `lib/Capsule_RF.kicad_sym` and `lib/Capsule_RF.pretty`: project library. Symbols: SX1262, SKY66423-11, 0900FM15K0039, TCXO, FGH100M, A7672E. Footprints: FGH100M LGA-40, Johanson IPD, A7672E LCC/LGA-124. Every other part uses KiCad 10's stock libraries.
- `docs/`: schematic PDFs, BOM CSVs, top and bottom placement PDFs and PNGs.
- `*/reports/`: ERC and DRC output from `kicad-cli`.
- `generator/`: the Python scripts that produced these files. They are only for reference; edit the KiCad files directly.

## Check status (kicad-cli 10.0.8)

| Board | ERC | DRC errors | DRC warnings | Schematic ↔ PCB parity | Unconnected (ratsnest, expected) |
|---|---|---|---|---|---|
| GNSS  | 0 / 0 | 0 | 1 (silk clipped by mask) | clean | 39 |
| LoRa  | 0 / 0 | 0 | 1 (silk clipped by mask) | clean | 106 |
| HaLow | 0 / 0 | 0 | 0 | clean | 87 |
| LTE   | 0 / 0 | 0 | 1 (silk clipped by mask) | clean | 158 |

The schematic netlist was also checked pin by pin against an independent connectivity model. Every net matches.

## Schematic style

Each board is a single A3 sheet, divided into blocks with dashed rectangles. Each block has a short note saying why the circuit is built that way.

Signals connect through net labels on short pin stubs. RF chains and decoupling are drawn as real wires.

Values that come from a reference design name their source next to them (for example "EVB ref" on the LoRa FEM).

## PCB set-up

- **Stack-up:** 4 layers. F.Cu signal, In1 solid GND zone, In2 free, B.Cu signal + GND pour. The zones are placed and filled.
- **Design rules** (in the .kicad_pro, JLCPCB 4-layer capability): clearance 0.127 mm, minimum track 0.127 mm, vias 0.6/0.3 mm, copper to edge 0.3 mm.
- **Net classes:** `RF` is 0.35 mm wide with 0.2 mm clearance; recompute the 50 Ω width for the stack-up you order. `PWR` is 0.8 mm. Both are assigned by net name.
- **Header J1** is on the **bottom** side, so its pins point down into a socket on the main board. Reference designators are on F.Fab/B.Fab, so the silkscreen stays clean.
- **RF parts** sit on a straight line from the module's RF pad to a U.FL at the board edge. Shunt parts are beside that line.

## Mating data for the main board

All coordinates below are in millimetres from the breakout's **top-left corner, seen from the top**. For the socket on the main board, use KiCad's `Connector_PinSocket_2.54mm:PinSocket_2xNN_P2.54mm_Vertical`. In that footprint pin 2 is 2.54 mm to the left of pin 1, which is exactly what the flipped header gives. Place the socket's pin 1 at the main-board position matching the coordinates below.

| Board | J1 pin 1 | Pin 2 | Rows | M2 holes | Antenna U.FL |
|---|---|---|---|---|---|
| GNSS  | (6.00, 6.92) | (3.46, 6.92) | 5, +2.54 mm down | (33, 3), (33, 21) | right edge (33.6, 14.3) |
| LoRa  | (6.00, 6.11) | (3.46, 6.11) | 8 | (41, 3), (41, 27) | right edge (41.6, 16.0) |
| HaLow | (6.00, 5.84) | (3.46, 5.84) | 9 | (41, 35), (3, 35) | right edge (41.6, 8.6) |
| LTE   | (6.00, 13.57) | (3.46, 13.57) | 10 | (49, 3), (3, 47) | bottom edge (30.0, 47.0) |

Use M2 standoffs whose height matches the header + socket stack, typically 8.5 mm for a standard socket with a 2.54 mm header.

### Pin-outs

Names are the main-board net names. Directions are as seen from the MCU.

**GNSS (2×05)**

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | +3V3 (MCU rail) | 2 | GND |
| 3 | V_BCKP (always-on 3.3 V, 28 µA) | 4 | GND |
| 5 | GNSS_TXD → MCU RX (LPUART) | 6 | GNSS_RXD ← MCU TX |
| 7 | GNSS_PPS → timer capture | 8 | GNSS_EXTINT ← MCU |
| 9 | GNSS_EN ← MCU (high = on) | 10 | GNSS_RESET_N ← MCU (open drain) |

**LoRa (2×08)**

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | VBAT (FEM, ~300 mA TX) | 2 | VBAT |
| 3 | GND | 4 | GND |
| 5 | +3V3 (SX1262) | 6 | GND |
| 7 | LORA_SCK | 8 | LORA_MOSI |
| 9 | LORA_MISO | 10 | LORA_NSS |
| 11 | LORA_NRESET | 12 | LORA_BUSY |
| 13 | LORA_DIO1 (IRQ) | 14 | GND |
| 15 | FEM_CSD ← MCU | 16 | FEM_CPS ← MCU |

FEM CTX comes from SX1262 DIO2 (`SetDio2AsRfSwitchCtrl`). The TCXO is powered from DIO3 (`SetDIO3AsTcxoCtrl`, 1.8 V).

**HaLow (2×09)**

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | VBAT | 2 | VBAT |
| 3 | GND | 4 | GND |
| 5 | HALOW_EN ← MCU (high = board powered) | 6 | GND |
| 7 | HALOW_SCK | 8 | GND |
| 9 | HALOW_MOSI | 10 | HALOW_MISO |
| 11 | HALOW_CS | 12 | HALOW_INT → MCU |
| 13 | HALOW_RESET_N ← MCU (10 k pull-down on board) | 14 | HALOW_WAKE ← MCU |
| 15 | HALOW_BUSY → MCU | 16 | GND |
| 17 | GND | 18 | GND |

**LTE (2×10)**

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | VBAT | 2 | VBAT |
| 3 | VBAT | 4 | GND |
| 5 | GND | 6 | GND |
| 7 | +3V3 (translator B side) | 8 | GND |
| 9 | LTE_EN ← MCU (boost on) | 10 | LTE_PWRKEY ← MCU (high = pressed) |
| 11 | LTE_TXD → MCU RX | 12 | LTE_RXD ← MCU TX |
| 13 | LTE_RTS → MCU | 14 | LTE_CTS ← MCU |
| 15 | LTE_DTR ← MCU | 16 | LTE_RI → MCU |
| 17 | LTE_STATUS → MCU | 18 | LTE_RESET ← MCU (high = reset) |
| 19 | GND | 20 | GND |

### What the main board must supply

| Board | VBAT | +3V3 from the main board | Notes |
|---|---|---|---|
| GNSS | – | about 30 mA while acquiring, plus V_BCKP | The MCU must not drive GNSS_RXD or EXTINT high while GNSS_EN is low (back-powering). |
| LoRa | about 300 mA during TX (FEM) | SX1262: RX 5 mA, TX under 50 mA at low RFO power | +27 dBm needs VCC near 3.3 V. Expect less output on a sagging cell. |
| HaLow | about 250 mA average in TX, the module asks for 1.5 A capability | – | The board is fully off when HALOW_EN = 0. The MCU keeps the SPI and control lines low or Hi-Z then. |
| LTE | **up to about 2.6 A peaks** (2 A GSM bursts at 3.82 V) | about 1 mA (translators) | The battery path and connector need to carry 3 A peaks. EN low disconnects the output completely. |

## External antenna mounts

Every RF board has a **Hirose U.FL-R-SMT-1** at the board edge, connected to an **IPEX MHF1 → SMA female bulkhead pigtail** (RG1.13, 10–15 cm) through the enclosure wall.

- Enclosure hole: Ø 6.4 mm with a 5.8 mm D-flat (SMA ¼-36 thread). Use the O-ring/sealing washer for IP67.
- Antennas:
  - **LoRa:** 868 MHz ½-wave dipole, SMA.
  - **HaLow:** sub-GHz dipole for the licensed 850–950 MHz channel, SMA.
  - **LTE:** multi-band 700–2700 MHz, SMA.
  - **GNSS:** active L1 SMA antenna (fit R2 + L1 on the GNSS board for bias) or a passive patch.
- Keep the LoRa and HaLow antennas as far apart as the enclosure allows. Both are sub-GHz, so their coexistence has to be bench-tested.
- Check SMA vs RP-SMA when buying antennas.

## Check before ordering (open items)

1. **FGH100M variant.** Order **FGH100MABMD** (21 dBm, 1/2/4/8 MHz, 32.5 Mbit/s). FGH100MAAMD (CE) only supports 1 MHz channels at 11 dBm and 3.3 Mbit/s, which is below the 3–4 Mbit/s requirement. The footprint and pins are the same.
2. **FGH100M SPI mode.** Quectel only says "SDIO can be multiplexed into SPI; contact support". The mapping used here is CLK = SCK, CMD = MOSI, D0 = MISO, D3 = CS, D1 = INT (the Morse Micro MM6108 convention). Confirm it, and whether a strap pin is needed, with Quectel.
3. **A7672E footprint.** The pad set is LCSC/EasyEDA C6116733, with the outer lands centred at ±12.0 mm. The earlier LTE rev B notes say SIMCom Fig. 4 puts them at ±11.5 mm, but at ±11.5 mm they break clearance to the inner LGA ring in this pad set. Overlay the SIMCom drawing on both rings before ordering.
4. **Johanson IPD land pattern.** The pads are sized from the outline drawing. Ask Johanson for the layout file. If the IPD outputs are already DC-blocked, C9 (100 pF) on the LoRa board can become 0 Ω.
5. **SX1262 support values.** VR_PA choke L2 47 nH, C2 47 pF, C3 1 µF, and the TCXO coupling R1 220 Ω + C8 10 pF. Check them against the Semtech reference BOM. Also check TCXO pin 1 (tied to GND) against the part you buy.
6. **SKY66423 match.** The values are the Skyworks EVB 868 MHz BOM (Table 10). Re-tune L5, C16, L6 and C18 (PA output) and the harmonic filter with a VNA on the real board. Set SX1262 RFO for about 0 dBm at the FEM input.
7. **MAX-M10S.** Check that leaving VIO_SEL open selects 3.3 V I/O. Check the VCC_RF current limit before fitting the active-antenna bias.
8. **TPS61022 inductor** (XAL4020-102). Check its saturation current at the 2 A GSM burst with a 3.0 V input.
9. **Coexistence.** On the master, LoRa, HaLow and LTE B20 all sit within about 100 MHz of each other. The planned bench test (all three transmitting in one box) decides whether a SAW is needed. There are pads for one in LoRa R6.

## Suggested routing order

1. RF first, on the top layer only, with no vias in the path. Use 50 Ω coplanar line over the solid In1 GND, with a row of GND vias along both sides.
2. Switcher loops: TPS61022 SW → L1 → VOUT with the bulk caps; TPS63001 L1/L2; SX1262 DCC_SW → 15 µH → VREG.
3. Supplies to the module pads. On the LTE board, run VBAT_LTE ≥ 3 mm wide, or as a top + bottom pour.
4. Signals to J1 last.
