# Capsule slave hardware: review findings and full work instructions for an AI designer

Reviewed: 17 Dec 2026. Project: `slave_board_breakouts_v2_routed / slave board breakouts v2 / capsule_main_v2` (KiCad 10).
Owner: Vazha Saginadze. Fabrication: JLCPCB, hand-assembled.

## 0. How to use this file

Give the AI model all of these together:

1. This file.
2. The whole `slave board breakouts v2` folder (main board).
3. The `Capsule_Comms_Breakouts` folder (old breakouts: LoRa, HaLow V0.0.3, LTE, `lib/`, `README.md`).
4. Datasheets: Quectel FGH100M Hardware Design v1.0, SIMCom A7672X Hardware Design V1.04, the Ai-Thinker **Ra-01SH** specification (not Ra-01SH-P, see L-2), ST STM32U385xx DS14830, TI TPS54302, TPS22917, TLV62569.

### Opening prompt to paste

> You are a senior PCB engineer working in KiCad 10. Read `Capsule_Main_v2_Review_and_AI_Brief.md` completely before editing anything. Deliver four finished KiCad projects (main board v3, LoRa breakout v2, HaLow breakout v2, LTE breakout v2) plus one JLCPCB panel, following the brief. Work in the order given in section 9. Never invent a pin-out, land pattern or part number: if you cannot confirm it in a manufacturer document, stop on that item, mark it OPEN and tell me. A clean DRC/ERC is necessary but does not prove the design is right; section 10 lists the checks that count. Work on copies, never overwrite the originals. At the end give me the completed table from section 11.

### Labels

- **BLOCKER**: the hardware cannot work, or can be damaged. **MUST**: fix before ordering. **SHOULD**: clear improvement. **NICE**: polish.
- **[Measured]** read or calculated from the project files. **[Datasheet]** from a manufacturer document. **[Target]** an engineering target chosen for this brief, not a datasheet limit. **[Verify]** not confirmed; the AI must check it.
- Coordinates are in mm from the main board's top-left corner, x right, y down. To get KiCad page coordinates add (34.325, 30.65).

## 1. Verdict

The main board is a tidy schematic with a complete but autorouted layout. It should **not** be ordered yet. The breakout boards that match it **do not exist yet**.

| # | Finding | Level |
|---|---|---|
| A-1 | No v2 LoRa, HaLow or LTE breakout exists. The folder holds only the main board. | BLOCKER |
| A-2 | The finished HaLow V0.0.3 board has power and GND swapped relative to socket J6. Plugging it in shorts +3V3_HALOW to GND. | BLOCKER |
| A-3 | With the existing outlines, all three breakouts overlap each other on this main board. | BLOCKER |
| P-1 | The 12 V surge protector clamps at 24.4 V; the converters behind it are rated 19 V absolute maximum. | BLOCKER |
| P-2 | Both 12 V converter switch nodes are long, thin and pass through vias. | MUST |
| P-3 | The converter IC ground pins have no ground via within 2 mm. | MUST |
| P-4 | The LTE converter is specified for 20-68 uF output, but the LTE module needs at least 300 uF. | MUST |
| P-6 | The radio power switches have no inrush control and no output discharge. | MUST |
| M-1 | The 32.768 kHz crystal sits 7 mm away, on 12 mm traces with two vias each, and NRST runs between its pads. | MUST |
| B-1 | 89 of 101 parts have no manufacturer or LCSC part number. | MUST |

DRC and ERC were re-run on 17 Dec 2026 with KiCad 10.0.4: 0 violations, 0 unconnected, parity clean. None of the findings above can be seen by DRC or ERC.

## 2. What is already correct: do not change without a reason

- Architecture: 12 V battery to 5 V to 3.3 V; a separate LTE rail; USB-C powers the logic on its own; each radio rail is switched by the MCU.
- D3 + D5 diode-OR USB and the 5 V buck. This fixes the older back-feed problem; keep it.
- Feedback values calculate correctly: 5.07 V, 3.76 V, 3.31 V. [Measured]
- VBAT_SENSE: 15 V gives 2.70 V at PA2. Divider drain is about 10 uA at 12 V.
- Level translators U12/U13: direction pins are right (clock and THSEL out, data and WAKE in).
- USB-C: 5.1 k on CC1 and CC2, USBLC6 close to the connector, connector edge lines up with the board edge.
- SWD header pin order matches the 10-pin ARM Cortex layout.
- Stackup JLC04161H-7628, 1.6 mm, ENIG. L2 is one unbroken GND plane with no tracks on it.
- Schematic style: one sheet, dashed blocks, net labels, power symbols, a "Why:" note per block. The owner requires this style.

## 3. Fixed requirements

| Topic | Requirement |
|---|---|
| MCU | STM32U385RGT6Q, LQFP-64 SMPS (C45338544). All 47 GPIO are in use. |
| LoRa | Ai-Thinker **Ra-01SH** (C2764087). Control and alert messages only, no audio. |
| HaLow | Quectel **FGH100MABMD** (C23509203), SPI mode. Sends audio. Normally off. |
| LTE | SIMCom **A7672E LASE** (C6116733). LTE Cat 1 + GSM. |
| GNSS | External module on J8. Not on these boards. |
| Mic | External, 1.8 V, on J4. One microphone, 48 kHz / 16 bit, 10 s clips (0.96 MB each). |
| Battery | 12 V nominal, chemistry not decided. Assume 9 to 15 V at the connector. |
| Construction | Breakouts plug into the main board with 2.54 mm 2-row headers (header on breakout bottom, socket on main top). |
| Antennas | U.FL/IPEX to SMA bulkhead pigtails. |
| Assembly | By hand. Passives 0603 or larger where possible; 0402 only where RF or module decoupling needs it. |
| Fab | JLCPCB 4-layer, no-surcharge limits: 0.127 mm track/space, 0.3 mm drill, 0.15 mm annular ring, 0.3 mm copper to edge. |
| Breakout panel | LoRa + HaLow + LTE on one panel with break-off tabs. Same stackup, thickness, finish and colour on all. |
| Schematic | One sheet per board, dashed rectangles, net labels, a "Why:" note per block. |

## 4. Findings and instructions: system and mechanical

**A-1 (BLOCKER). Breakouts v2 are missing.**
The old breakouts carry parts the new main board made obsolete: a 3.3 V converter on HaLow, a 3.8 V boost on LTE, and a discrete SX1262 design on LoRa. Create three new KiCad projects as specified in sections 6 to 8.

**A-2 (BLOCKER). HaLow header polarity conflict.** [Measured, pad by pad in mating position]

| Pin | HaLow V0.0.3 board | Main board J6 | Result |
|---|---|---|---|
| 1, 2 | GND | +3V3_HALOW | Supply shorted to GND through the breakout |
| 3, 4 | VBAT | GND | Breakout supply input grounded |
| 5 | HALOW_EN | not connected | Breakout regulator never enabled |

The same clash exists between the V0.0.3 board and the breakout `README.md`, which says 1/2 = VBAT.
- The main board pin-out (section 5) is the only valid one. Redo the HaLow breakout to match it.
- Print `v2 ONLY` next to J6 on the main board and `FITS MAIN v3 ONLY` on every new breakout.
- Update `README.md` and mark the old boards `OBSOLETE - DO NOT PLUG INTO MAIN v2/v3`.

The LoRa and LTE rev A headers have no supply/GND conflict with the main board, but those boards are still superseded.

**A-3 (BLOCKER). Breakouts collide.** [Measured with rev A outlines]

| Board | x range | y range |
|---|---|---|
| HaLow 44 x 38 | 89.0 to 133.0 | 4.2 to 42.2 |
| LoRa 44 x 30 | 89.0 to 133.0 | 33.9 to 63.9 |
| LTE 52 x 50 | 52.4 to 102.4 | 27.5 to 79.5 |
| Main board | 0 to 100 | 0 to 80 |

- HaLow and LoRa overlap by 8.3 mm in y. LTE overlaps both by 13.4 mm in x.
- LTE would also sit on top of sockets J5 and J6, most of the MCU, L2, U6 and hole H4.
- HaLow and LoRa hang 33 mm past the board edge with no support. There are no breakout standoff holes at all.

Instructions:
1. Draw each breakout outline, its U.FL, its SIM opening and its standoff holes on `User.Drawings` of the main board **before** placing parts.
2. Keep every breakout fully inside the main board outline, with at least 1 mm between neighbours. [Target]
3. Add M2 holes matching the breakout holes: at least two per breakout, placed away from the header so the board cannot rock. Reason: the capsule may be airdropped, so header friction alone is not enough.
4. Keep tall parts out from under breakouts. A standard socket gives roughly 8.5 mm; confirm with the exact socket and header chosen.
5. Keep SWD, USB, RESET, BOOT, battery, mic, GNSS and SIM reachable with all breakouts fitted.

Starting floorplan (checked: no overlap with rev A outlines, main board 100 x 100 mm):

| Board | Body x | Body y | Header pin 1 |
|---|---|---|---|
| HaLow 44 x 38 | 54 to 98 | 2 to 40 | (60.00, 7.84) |
| LoRa 44 x 30 | 54 to 98 | 42 to 72 | (60.00, 48.11) |
| LTE 52 x 50 | 1 to 53 | 49 to 99 | (7.00, 62.57) |

This leaves the top-left 53 x 47 mm for battery input, converters and USB, and the bottom-right 46 x 27 mm for MCU, SWD and buttons. Both areas stay uncovered. The LTE M2 hole at (4, 96) lands on a corner M3 position, so move one of them. Recalculate everything from the real v2 outlines, which can be smaller because parts are removed.

**A-4 (SHOULD). Board shape.** Earlier notes asked for a triangular board to suit the capsule. This one is rectangular. Keep the rectangle unless the owner supplies an enclosure drawing. Do not guess one.

**A-5 (SHOULD). Generator scripts.** The schematic and PCB came from Python scripts in `generator/`. Edit the KiCad files directly, then move `generator/` to `archive/` with a note that it no longer matches. Reason: running it again would erase the new work.

## 5. Main board v3: instructions

### 5.1 Socket pin-outs (the contract between boards)

Every breakout must match this pin for pin. Bold marks a change from the current file.

**LoRa J5, 2x08**

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | +3V3_LORA | 2 | +3V3_LORA |
| 3 | GND | 4 | GND |
| 5 | +3V3_LORA | 6 | GND |
| 7 | LORA_SCK (PA5) | 8 | LORA_MOSI (PA7) |
| 9 | LORA_MISO (PA6) | 10 | LORA_NSS (PA4) |
| 11 | LORA_NRST (PB0) | 12 | LORA_BUSY (PA15) |
| 13 | LORA_DIO1 (PB8) | 14 | GND |
| 15 | spare, **bring to a test pad** | 16 | spare, **bring to a test pad** |

**HaLow J6, 2x09**

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | +3V3_HALOW | 2 | +3V3_HALOW |
| 3 | GND | 4 | GND |
| 5 | NC | 6 | GND |
| 7 | HALOW_SCK (PB13) | 8 | GND |
| 9 | HALOW_MOSI (PB15) | 10 | HALOW_MISO (PB14) |
| 11 | HALOW_CS (PB10) | 12 | HALOW_INT (PC6) |
| 13 | HALOW_RESET_N (PC7) | 14 | HALOW_WAKE (PC8) |
| 15 | HALOW_BUSY (PC9) | 16 | GND |
| 17 | GND | 18 | GND |

**LTE J7, 2x10**

| Pin | Net | Pin | Net |
|---|---|---|---|
| 1 | VBAT_LTE | 2 | VBAT_LTE |
| 3 | VBAT_LTE | 4 | GND |
| 5 | GND | 6 | GND |
| 7 | +3V3 | 8 | GND |
| 9 | NC | 10 | LTE_PWRKEY (PB1), high = pressed |
| 11 | LTE_TXD to MCU (PA10) | 12 | LTE_RXD from MCU (PA9) |
| 13 | LTE_RTS, NC on main | 14 | LTE_CTS, NC on main |
| 15 | LTE_DTR (PH1) | 16 | LTE_RI (PC13) |
| 17 | **LTE_STATUS, see E-3** | 18 | LTE_RESET, **test pad** |
| 19 | GND | 20 | GND |

### 5.2 Power

**P-1 (BLOCKER). Surge protection does not protect.**
D2 SMBJ15CA clamps at 24.4 V. TPS563201 (U2, U3) is rated 17 V operating and 19 V absolute maximum. [Datasheet] A spike could destroy U2 and U3 before D2 limits it. A long battery lead plugged into ceramic-only capacitors can also ring well above 12 V.
- Replace U2 and U3 with **TPS54302** (28 V operating, 30 V absolute maximum, 3 A, SOT-23-6). Its pin order is the same: 1 GND, 2 SW, 3 VIN, 4 FB, 5 EN, 6 BOOT. [Datasheet]
- It is **not** a value-for-value swap. Change these too:

| Item | 5 V converter (U2) | 3.8 V LTE converter (U3) |
|---|---|---|
| FB reference | 0.596 V | 0.596 V |
| Top / bottom resistor | 100 k / 13.3 k = 5.08 V | 100 k / 18.7 k = 3.78 V |
| Inductor | 10 uH | 6.8 to 10 uH, calculate |
| Output ceramic | 44 uF | 44 uF, plus P-4 |
| Feed-forward capacitor | 75 pF across the top resistor | start at 47 to 75 pF, verify |
| EN | divider from +12V (below) | LTE_EN from MCU (3.3 V is fine) |

- **EN trap:** TPS54302 EN is limited to 5.5 V recommended, 7 V absolute. Today R3 (100 k) ties EN to 12 V, which would push it past its rating. Use a divider, e.g. 510 k / 100 k: about 2.8 V at 17 V, turn-on near 7.5 V. Include the EN pin current from the datasheet in the final calculation. This also adds a low-battery cut-off; set the threshold once the battery type is known.
- Pick inductors with saturation current above the converter's maximum current limit, and check that the FXL0630 footprint offers the new value.
- Add a 47 to 100 uF, 35 V electrolytic or polymer capacitor at the battery input to damp hot-plug ringing.
- Confirm JLC/LCSC stock before committing. If TPS54302 is unavailable, choose another converter whose absolute maximum input is above the TVS clamp voltage. Do not just swap the TVS: a 12 V-standoff part conducts too close to a full 12 V battery.

**P-2 (MUST). Switch nodes.** The switch node is the copper between converter pin 2 and the inductor. It jumps between 0 V and 12 V several hundred thousand times per second, so it must be small. [Measured]

| Net | Total length | Width | Vias | Pin to inductor, pad centres |
|---|---|---|---|---|
| /SW_5V | 14.7 mm | 0.4 to 0.8 mm | 2 | 6.3 mm |
| /SW_LTE | 21.7 mm | mostly 0.4 mm, 12 mm of it on B.Cu | 3 | 6.2 mm |
| Net-(U4-SW) | 7.2 mm | 0.8 mm | 0 | 7.1 mm |

/SW_LTE carries the LTE burst current through 0.4 mm copper on the bottom layer. Redraw all three:
- IC, input capacitor, inductor, output capacitors and boot capacitor on F.Cu, in one tight cluster.
- Switch node as a short F.Cu polygon, pin-to-inductor gap 3 mm or less, at least 1.5 mm wide after the pin neck-down, **zero vias**. [Target]
- Keep FB resistors within 3 mm of the FB pin, on the side away from the inductor. Today they are 5 to 7 mm away and FB_5V goes through two vias.
- Boot capacitor within 2 to 3 mm. C5 is 5.4 mm from its pin and uses two vias.
- Delete the 0.4 mm allowance for switch nodes in `capsule_main_v2.kicad_dru`. That rule is why DRC accepts this layout.

**P-3 (MUST). Converter grounding.** U2 pin 1 and U3 pin 1 have no GND via within 2 mm; each nearby capacitor has only one. [Measured]
- Place at least 3 GND vias at each converter GND pin and at least 2 at each input and output capacitor GND pad. [Target]
- Connect IC GND, input capacitor GND and output capacitor GND in one solid F.Cu area, not through thermal spokes.

**P-4 (MUST). LTE bulk capacitance.** A7672E needs at least 300 uF if the supply can deliver 2 A, otherwise at least 600 uF. [Datasheet] TPS563201 recommends 20 to 68 uF at its output. [Datasheet]
- Keep 44 uF ceramic at the converter. Put the bulk on the LTE breakout near VBAT: at least 330 uF low-ESR polymer plus ceramics, counted after DC-bias derating.
- Check control-loop stability and start-up with the full capacitance in TI WEBENCH or a SPICE model, and attach the result. If it is marginal, fix the compensation or choose a converter intended for large output capacitance.
- Slow soft-start helps: charging 344 uF to 3.8 V in 1 ms needs about 1.3 A; the 5 ms soft-start of TPS54302 needs about 0.26 A.

**P-5 (MUST). +12 V path to the LTE converter.** +12V crosses the board on a 0.8 mm B.Cu track (54 mm on B.Cu) that passes under the flash chip and cuts the bottom ground in half. Place U3 in the power corner next to U2 and the battery input. Route VBAT_LTE to J7 as a wide pour with at least 8 vias per layer change. [Target]

**P-6 (MUST). Load switches U6, U7, U8 (TPS22917).**
- CT is open, giving the fastest turn-on (about 65 us rise at 3.6 V). Charging 60 uF that fast needs roughly 2.5 A and can dip +3V3 and reset the MCU. Fit **1 nF from CT to VIN**; the rise becomes about 1.6 ms and inrush about 0.12 A.
- QOD is open, so the radio rail floats after switch-off. [Datasheet] Connect **QOD to VOUT** so the modules reset cleanly.
- Move the 1 uF input capacitors to within 2 mm of VIN. They are 4.2 mm away.

**P-7 (MUST). 3.3 V converter U4.** C12 is 4.6 mm from VIN pin 4. Put it directly across VIN and GND, within 2 mm. Increase the +3V3 vias into the L3 plane from 3 to at least 6.

**P-8 (SHOULD). Battery connector.** J1 is a 2 mm JST-PH, usually rated 2 A, the same as the fuse hold current, so the connector can overheat before the fuse trips. Use a locking, polarised connector rated 5 A or more. Print +, - and the voltage range beside it. Give F1 a real part number and derate it for outdoor heat.

**P-9 (SHOULD). Current measurement.** Put a 0 ohm link or 2-pin jumper in series with +12V, +3V3 (MCU), +3V3_LORA, +3V3_HALOW and VBAT_LTE. Reason: LTE sleep current and HaLow average current are still unknown and drive the battery choice.

### 5.3 MCU, clock and logic

**M-1 (MUST). 32.768 kHz crystal.** Y1 is 7.0 mm from pins 3 and 4, with 12.6 and 12.0 mm of track and two vias on each line. /NRST and /GNSS_EXTINT are routed between its two pads, at about (47 to 50, 50 to 54). This oscillator is very low power and easily disturbed; it may start unreliably or drift.
- Place Y1 and C36/C37 within 3 to 4 mm of pins 3 and 4, F.Cu only, no vias, no signals beneath on any layer before the ground plane, with a small GND guard. [Target]
- Choose the crystal first, then calculate: C = 2 x (CL - Cstray). The present 10 pF suits CL of about 7 to 8 pF. Check ST AN2867 for drive level.

**M-2 (MUST). SMPS core supply.** L4 is 6.9 mm from VLXSMPS (pin 28) and C33 is 9.9 mm from VDD11 (pin 31). The VDD11 link to pin 62 runs under the chip through two vias.
- Put L4 and C33 beside pins 28 to 31, loop as small as possible, C33 ground next to pin 30. Keep C34 at pin 62 (2.7 mm now, good). Follow the ST hardware guide for the U3 SMPS package.

**M-3 (SHOULD). Decoupling.** The 100 nF capacitors are 2.4 to 3.1 mm from their pins, which is acceptable; aim for under 2 mm with a via at each GND pad. Move C31 (VDDA 1 uF) from 6.9 mm to under 3 mm. Move C35 (NRST) from 11 mm to under 5 mm; NRST is 60 mm long and runs past other signals.

**M-4 (MUST). Undefined inputs.** Add 100 k pull-downs on MIC_DATA and MIC_WAKE (U13 inputs float when no mic is plugged in) and on MIC_CLK_3V3 and MIC_THSEL_3V3 (float during reset).

**M-5 (SHOULD). Series resistors.** Add 22 to 33 ohm at the driving end of LORA_SCK/MOSI, HALOW_SCK/MOSI, FLASH_SCK and MIC_CLK. Reason: HaLow SPI can run up to 50 MHz over about 50 mm plus a connector. If the resistors are on the main board, do not repeat them for the same lines on the breakout. MISO resistors belong on the breakout.

**M-6 (SHOULD). Protection at cable connectors.** Add low-capacitance ESD protection and 100 ohm series resistors on J8 (GNSS) and J4 (mic) signals.

**M-7 (SHOULD). Programming header.** J3 is unshrouded and can be plugged in backwards. Use a keyed, shrouded 1.27 mm 10-pin header.

**M-8 (SHOULD). Temperature sensor.** U10 sits in the middle of the board. Its purpose is to correct the speed of sound, which changes by about 0.6 m/s per degree C, so self-heating becomes a location error. Move it to a board edge away from converters and radios, surround it with a routed slot, remove copper beneath it, and leave a path to outside air. Also add a 4-pin I2C header for an off-board sensor.

**M-9 (NICE).** VBUS capacitance is 4.7 uF plus 10 uF behind D3; keep the total near the 10 uF USB limit. Route USB D+/D- as a pair; D- now uses three vias and D+ none.

### 5.4 Electrical decisions the owner must confirm

- **E-1 Battery chemistry and cut-off voltage.** Default: 9 to 15 V range.
- **E-2 Board size.** Default: 100 x 100 mm rectangle.
- **E-3 LTE_STATUS.** The main board cannot see when the modem has shut down, yet cutting VBAT too early can damage the modem's flash. All GPIO are used. Default: add two 0 ohm options on PC2, fitted for GNSS_EXTINT and not fitted for LTE_STATUS. Firmware then uses AT+CPOF, waits for the shutdown message, then waits at least 5 s before LTE_EN goes low.
- **E-4 HaLow frequency licence.** FGH100MABMD is an FCC 902 to 928 MHz variant. Confirm that the Georgian permission covers it before outdoor transmission.

### 5.5 Layout rules for the new main board

1. Place in this order: connectors and breakout outlines, converters, MCU with crystal and SMPS parts, flash, the rest.
2. L1 signals and converter copper, L2 unbroken GND, L3 +3V3 with a VBAT_LTE area, L4 slow signals with GND. No tracks on L2.
3. The right third of the current board has almost no GND stitching (0 vias over x = 70 to 100 except beside U6 and U7). Add vias on a grid of about 10 mm, along the edges, and next to every signal via that changes layer. [Target]
4. L4 signals reference the +3V3 plane. Add 100 nF capacitors from +3V3 to GND where fast signals change layer.
5. Do not use the old autorouted result as a base. Examples: LTE_RXD is 117 mm, SWDIO 106 mm, FLASH_CS 44 mm with six vias. Hand-place, then route.
6. Signals must not cross the gap around the VBAT_LTE area on L3 without a nearby GND reference.

### 5.6 Schematic clean-up

- Overlapping text: C1/C2/C3 values; L2 value over its net label; D1 value; U4 EN label over +5V; L3; J5, J6 and J7 supply labels; D3 reference; U12 and U13 supply symbols; U5 +3V3 labels.
- The title-block comment runs past the frame. Shorten it.
- Parts are scattered in large empty blocks. Put each capacitor beside the IC pin it serves, and draw the converters as complete circuits.
- Note the owner pin next to each decoupling capacitor, e.g. `C25 -> U1.33`.
- Update every "Why:" note that a change makes untrue.
- Add a power tree and the J5/J6/J7 tables to the sheet.

### 5.7 BOM

**B-1 (MUST).** Only the 12 main ICs have LCSC numbers. Add `MPN`, `Manufacturer`, `LCSC`, voltage rating, tolerance and dielectric to the other 89 parts. Minimum detail: X7R or X5R with voltage rating; 25 V or higher on +12V (35 V preferred), 10 V on 5 V and 3.3 V rails; 1 % feedback resistors; inductor saturation and RMS current; crystal CL and ESR; exact socket, header and standoff part numbers with stacking height.

### 5.8 Silkscreen, test and assembly

- Add pin-1 marks and signal names at J1, J3, J4, J5, J6, J7, J8; a label for D4; board name, revision and date; `v2 ONLY` at J6.
- Move references that sit on component outlines or crowd each other (R23 on U11, C41/C42, C34).
- Test points with labels: +12V, +5V, +3V3, +1V8, VDD11, VBAT_LTE, +3V3_LORA, +3V3_HALOW, +3V3_GNSS, GND (x4), NRST, BOOT0, LTE TXD/RXD, HaLow SPI.
- Three fiducials if a stencil or machine placement is used.
- DRC settings: set `missing_courtyard`, `footprint_type_mismatch` and `footprint_filters_mismatch` back to warning, and set the minimum via annular ring to 0.15 mm in Board Setup to match the custom rule.

## 6. LoRa breakout v2 (Ra-01SH)

Circuit: module, decoupling, header. No discrete RF parts.

- **L-1 (MUST). Power:** +3V3_LORA from pins 1, 2, 5 with 10 uF + 100 nF within 2 mm of module pin 3, plus a 47 uF footprint. Module range 2.7 to 3.6 V; peak about 140 mA.
- **L-2 (BLOCKER if missed). Wrong datasheet:** the project file named `Ai-Thinker Ra-01SH.pdf` is actually the **Ra-01SH-P** specification. Pins 5 and 11 differ between the two:

| Pin | Ra-01SH (use this) | Ra-01SH-P (not used) |
|---|---|---|
| 1 | ANT | ANT |
| 2, 9, 16 | GND | GND |
| 3 | 3.3 V | 3.3 V |
| 4 | RESET | RESET |
| 5 | **TXEN** | VCCPA |
| 6, 7, 8 | DIO1, DIO2, DIO3 | same |
| 10 | BUSY | BUSY |
| 11 | **RXEN** | RF_EN |
| 12, 13, 14, 15 | SCK, MISO, MOSI, NSS | same |

Get the correct specification and use its land pattern (SMD-16, module about 17 x 16 mm). [Verify]
- **L-3 (MUST). Antenna switch:** open-source driver documentation says the Ra-01SH switches its antenna internally from DIO2 and leaves TXEN/RXEN unconnected. That is not a manufacturer statement. Wire TXEN and RXEN to J1 pins 15 and 16 through **unfitted** 0 ohm resistors, and to test pads, so either case works. Confirm with Ai-Thinker.
- **L-4:** 100 k pull-up on NSS; 22 to 33 ohm on MISO; DIO2 and DIO3 to test pads only.
- **L-5 Antenna:** use the IPEX socket on the module. Leave ANT (pin 1) with no trace attached and no copper or ground fill touching it. Check that the ordered module has the IPEX socket fitted and active.
- **L-6 Firmware note for the schematic:** `SetDio2AsRfSwitchCtrl` on; no TCXO on DIO3; LDO regulator mode. Never transmit without an antenna.
- The board can be smaller than 44 x 30 mm. Keep the 2x08 header and two M2 holes.

## 7. HaLow breakout v2 (FGH100MABMD)

Start from a **copy** of `Capsule_HaLow.V0.0.3.kicad_pcb`. Its antenna section was reviewed earlier and is good; keep it unchanged.

- **H-1 (BLOCKER). Header:** rewire J1 pins 1, 2 to +3V3_HALOW, pins 3, 4 to GND, pin 5 NC. All other pins already match.
- **H-2:** remove the regulator U1 and its parts L1, C1, C2, C3, R1, R2, and the HALOW_EN net. The main board now supplies switched 3.3 V. Keep C4, C5 and C6 as bulk capacitance and place them near the module.
- **H-3 Supplies:** VBAT (pin 17), VDD_FEM (pin 4) and VDD_IO (pin 22) all on +3V3_HALOW. The v1.0 Hardware Design lists 3.0 / 3.3 / 3.6 V for VBAT and VDD_FEM. [Datasheet] This closes the older "VDD_FEM needs 5 V" question. VBAT needs 10 uF + 100 nF close to the pin and a source able to supply at least 0.5 A.
- **H-4 Pins to add or correct** [Datasheet]:

| Pin(s) | Now | Required |
|---|---|---|
| 10 BUSY | direct to header | add 10 k pull-down |
| 11 to 16, 28 to 30 (GPIO1 to 9) | unconnected | 10 k pull-down each, resistor arrays are fine |
| 19 SDIO_DATA2 | 10 k pull-up | 47 k pull-up in SPI mode |
| 20, 23, 25, 26 | 10 k pull-ups | keep |
| 24 SCK | no pull-up | add 10 k pull-up footprint |
| 32 TDO | 10 k pull-down | keep |
| 9, 27, 37 | open | keep open |

- **H-5 SPI mapping, confirmed in the Hardware Design:** 24 = SCK, 23 = MOSI, 25 = MISO, 26 = interrupt, 20 = chip select. The module is always the SPI slave.
- **H-6:** keep RESET_N and WAKEUP_IN with 10 k pull-downs, so the module stays in reset until the MCU is ready. Bring JTAG (32 to 36) to small test pads.
- **H-7 RF:** pi-network (0 ohm series, two unfitted shunts), ESD footprint under 0.05 pF, 50 ohm line, solid GND below, solid (not thermal-relief) GND pads beside the RF pin, vias along both sides. Recalculate the width with the JLC calculator. Keep at least 3 mm between the module and other components.
- **H-8:** the module allows one reflow cycle, with a maximum of 246 C. State this on the assembly drawing.
- V0.0.3 header pin 1 is at (8.95, 5.75) and its M2 holes are at (41.0, 35.0) and (41.15, 2.85), **not** the README positions. Update section 4's floorplan to match whatever you finalise.

## 8. LTE breakout v2 (A7672E)

Start from the rev A LTE schematic, which has good level shifting, SIM and key drivers. Its PCB has no tracks, so lay it out fresh.

- **T-1 (MUST):** remove the boost converter U1 (TPS61022), L1, C1, C2, C3, R1, R2, R3 and net LTE_EN. Join J1 pins 1 to 3 directly to VBAT_LTE.
- **T-2 (MUST). Supply:** 3.4 to 4.2 V at the module at all times, peak about 2 A. Near pins 55 to 57 place 1 uF, 100 nF, 33 pF and 10 pF, smallest value closest, plus the bulk from P-4. Route VBAT_LTE at least 3 mm wide, preferably as pours on two layers with many vias. Keep the TVS and choose one that does not conduct at 4.2 V.
- **T-3 (BLOCKER until checked). Footprint:** the library part has outer pads centred at +/-12.0 mm; earlier notes read +/-11.5 mm from the SIMCom drawing. One is wrong. Open the A7672X Hardware Design V1.04, figures 4 and 5, and compare pad size, pitch, position, inner pads and the forbidden copper areas. Attach an overlay image. Do not order until this is settled.
- **T-4 Logic:** all module I/O is 1.8 V. Keep both TXS0104E translators with VCCA from the module's VDD_1V8 (pin 15, 50 mA maximum) and VCCB from +3V3.
- **T-5 PWRKEY (pin 1) and RESET (pin 16):** NPN open-collector drivers, pull-ups are internal. No capacitor above 100 nF on either. Keep the 47 k base pull-downs so the modem never starts by accident.
- **T-6 USB_BOOT (pin 6):** must not be low at normal power-up. Keep it on the debug header only.
- **T-7 SIM:** 22 ohm series on CLK, DATA and RST; 100 nF on SIM_VDD; ESD array at the holder. The card must be removable with the breakout fitted, so place the opening at a board edge and check it in 3D.
- **T-8 RF_ANT (pin 60):** 50 ohm, 20 mm or less, pi-network (0 ohm fitted, shunts unfitted), ESD footprint, U.FL. GNSS_ANT (90) and BT_ANT (93) stay open with no copper attached.
- **T-9:** connect every GND pad to L2 with its own via where possible, and place a via array under the module for heat.
- **T-10:** keep the USB debug header (VBUS, D+, D-, USB_BOOT, GND) for firmware updates and the UART log test pads.
- **T-11:** keep RTS, CTS, STATUS and RESET wired to J1 even though the main board does not use them all. Hardware flow control may be needed if audio is uploaded at high baud rates.

## 9. Order of work

1. Copy all projects into a new folder, e.g. `Capsule_HW_v3/` with `main_v3`, `lora_v2`, `halow_v2`, `lte_v2`, `panel`, `lib`, `docs`. Use one shared library with `${KIPRJMOD}` relative paths. Make sure KiCad is closed while files are rewritten.
2. Verify symbols and footprints against manufacturer drawings: A7672E, Ra-01SH, FGH100M, STM32U385RGT6Q, TPS54302. Report before going further.
3. Freeze the socket tables in section 5.1.
4. Finish all four schematics. Run ERC. Check the pin-to-pin contract.
5. Freeze breakout outlines, header positions, M2 holes, U.FL and SIM openings. Then check collisions on the main board.
6. Lay out breakouts, then the main board. Route in this order: RF, converters, crystal and SMPS, supplies, SPI and USB, everything else.
7. Run the checks in section 10. Fix, repeat.
8. Build the panel: 5 mm rails, mouse-bite tabs clear of RF parts, modules, connectors and capacitors, tooling holes, fiducials. Check JLCPCB's current rule and fee for different designs in one panel.
9. Export Gerbers, drill files, BOM, placement files, schematic PDFs, STEP models and 3D images. **Do not place any order.**

## 10. Acceptance checks

| # | Check | Pass condition |
|---|---|---|
| 1 | ERC and DRC, all boards, zones refilled | 0 errors; every warning explained; no new ignored checks or exclusions |
| 2 | Schematic parity | Clean |
| 3 | Header contract | For each breakout, a table of header pad position and net against the main socket pad in the same place: 100 % match |
| 4 | Collision | No overlap between breakout bodies, sockets, M2/M3 hardware and tall parts; shown in a 3D assembly image |
| 5 | Input protection | TVS clamp voltage is below the converter's absolute maximum |
| 6 | Switch nodes | F.Cu only, 0 vias, pin to inductor 3 mm or less |
| 7 | Input capacitors | 2 mm or less from VIN and GND pins |
| 8 | Converter GND | 3 or more vias per IC GND pin |
| 9 | Crystal | 4 mm or less, 0 vias, nothing routed beneath |
| 10 | LTE supply | Stability result attached; calculated voltage at module pins stays above 3.4 V during a 2 A burst |
| 11 | Load switches | CT and QOD connected on U6, U7 and U8 |
| 12 | L2 GND plane | One polygon, no tracks |
| 13 | RF lines | 50 ohm calculation attached for the exact stackup |
| 14 | BOM | 100 % of fitted parts have MPN, LCSC number and rating; stock date noted |
| 15 | Land patterns | Overlay image against the manufacturer drawing for every module |
| 16 | Renders | Top, bottom and each copper layer, looked at and commented on |
| 17 | JLCPCB limits | Standard 4-layer capability, 0.3 mm minimum drill, no surcharge |

## 11. What to return for the next review

1. The complete `Capsule_HW_v3` folder, zipped.
2. A table with **every** finding ID from this file (A-1 to A-5, P-1 to P-9, M-1 to M-9, E-1 to E-4, B-1, L-1 to L-6, H-1 to H-8, T-1 to T-11): status (done / changed differently / not done / open), what changed, and the evidence.
3. Calculations: feedback dividers, EN threshold, inductor ripple, LTE burst voltage drop, inrush current, crystal capacitors, 50 ohm widths.
4. A list of every assumption and every value not confirmed in a datasheet.
5. ERC and DRC reports with date and KiCad version.

## 12. Bring-up order on the bench

1. Visual check, then resistance from each rail to GND before power.
2. Main board alone on a current-limited supply: 12 V, 100 mA limit. Check 5 V, 3.3 V, 1.8 V.
3. USB only. Confirm 12 V stays near 0 V, and DFU works.
4. Switch each radio rail on with **no breakout fitted** and measure at the socket pins.
5. LTE rail with a 2 A pulsed load before connecting the modem. Watch for oscillation and droop on an oscilloscope.
6. Fit breakouts one at a time, antenna connected before any transmission.
7. Firmware rule: before switching a radio off, set every line to it low or high-impedance. Otherwise the MCU feeds the module through its signal pins.

## 13. What this review did not verify

- The STM32U385 alternate functions were not re-checked pin by pin; confirm the whole pin map in STM32CubeMX.
- The A7672E, Ra-01SH and FGH100M land patterns were not overlaid on manufacturer drawings.
- Part stock and prices were not checked for this review.
- No simulation was run. Thermal and radio performance were not calculated.
- Ra-01SH antenna switching is based on third-party driver documentation.

## 14. Small glossary for the owner

- **Switch node:** the wire between a converter chip and its coil. Its voltage jumps quickly, so it behaves like a small transmitter. Short and wide is good.
- **TVS diode:** a fast voltage limiter. "Clamps at 24.4 V" means the voltage can still reach 24.4 V during a spike.
- **Absolute maximum rating:** the limit beyond which a chip may be permanently damaged, even briefly.
- **Decoupling capacitor:** a tiny local battery beside a chip. The further away it is, the slower it helps.
- **Inrush current:** the short, large current that fills empty capacitors at switch-on.
- **Via:** a plated hole joining copper layers. Each one adds resistance and inductance.
- **Ground stitching:** many vias joining ground areas so return current always has a short way home.
- **50 ohm line:** an antenna track whose width and height above ground are chosen so radio power is not reflected.
- **Land pattern (footprint):** the copper pads a part is soldered to. If it is wrong, the board is scrap.
- **DRC / ERC:** automatic checks for spacing and connection errors. They do not know whether a circuit is sensible or whether boards fit together.
