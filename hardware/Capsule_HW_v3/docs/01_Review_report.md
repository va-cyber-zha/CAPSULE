# Capsule HW v3 — review report (section 11 of the brief)

Date of all results: **2026-12-17**. Tool: **KiCad 10.0.9** (`kicad-cli`, `pcbnew` Python API) in a Linux workspace.
Your PC has KiCad 10.0.4; the files open there without conversion.
Nothing was ordered. The originals in `Capstone_Project` and `KiCad/10.0` were only read, never written.

## 1. What is in the folder

| Folder | Content |
|---|---|
| `main_v3/` | Main board v3: schematic, PCB, project, ERC/DRC json, `fab/` (Gerbers + drill zip, BOM, placement, PDFs, STEP) |
| `lora_v2/`, `halow_v2/`, `lte_v2/` | The three breakouts, same structure |
| `panel/` | One panel with the three breakouts (96 x 92 mm), Gerbers in `panel/fab/` |
| `lib/` | Shared library `Capsule.kicad_sym`, `Capsule.pretty`, simple 3D bodies; all projects use `${KIPRJMOD}/../lib/...` |
| `docs/` | This report, the design-rules file, the HTML viewer, renders, header-contract table, measurements |
| `archive/` | Old v2 generator (obsolete), the v3 build scripts (for reference only), old breakout README marked OBSOLETE |

## 2. Result in one table

| Board | Size | ERC | DRC errors | Unconnected | DRC warnings (all explained in section 8) | Parity |
|---|---|---|---|---|---|---|
| main v3 | 100 x 100 mm, 4 layers | 0 | 0 | 0 | 17 (6 track stubs, 9 one-sided vias, 2 silk at board edge) | 3 footprint-filter notes |
| LoRa v2 | 36 x 30 mm | 0 | 0 | 0 | 0 | clean |
| HaLow v2 | 44 x 38 mm | 0 | 0 | 0 | 0 | clean |
| LTE v2 | 50 x 52 mm (8 x 8 notch) | 0 | 0 | 0 | 0 | 1 footprint-filter note |
| Panel | 96 x 92 mm | n/a | 0 | 0 | 70 (66 mouse-bite/tooling holes without courtyard, 4 pour islands on the waste rail) | n/a |

**A clean DRC does not prove the design. The items in section 7 (OPEN) must be closed before ordering.** The three that matter most:

1. **LTE supply margin (P-4, check 10).** Calculated minimum at the module during a 2 A burst is 3.43–3.49 V typical, but 3.33 V with worst-case tolerance — below the 3.4 V limit. No WEBENCH/SPICE run was possible here. Fix on the bench or change one resistor (section 5.4).
2. **STM32U385 alternate functions** were not re-checked in CubeMX (the brief's own open item). Pin numbers and supply pins were checked against DS14830 Rev 4.
3. **The main board was re-laid-out by script, not by hand.** Routing is complete and rule-clean, but nobody has looked at every track. USB D+/D- are not a matched pair (section 6).

## 3. Step-2 verification (symbols and footprints against manufacturer documents)

| Part | Document used | Result |
|---|---|---|
| TPS54302 | TI SLVSDG6C | Pin order 1 GND, 2 SW, 3 VIN, 4 FB, 5 EN, 6 BOOT confirmed; 28 V operating, 30 V abs max; Vref 0.596 V; EN thresholds 1.23/1.16 V, 0.7/1.55 µA |
| TPS22917 | TI datasheet | 1 VIN, 2 GND, 3 ON, 4 CT, 5 QOD, 6 VOUT confirmed |
| STM32U385RGT6Q | ST DS14830 Rev 4, Fig. 12 | LQFP64 SMPS pin-out confirmed pin by pin. Alternate functions NOT re-checked (OPEN) |
| Ra-01SH | Ai-Thinker "Ra-01SH Specification V1.1" (LCSC C2764087) | The PDF in your project is the Ra-01SH-P (L-2 confirmed). Pin table matches the brief. Land pattern: 16 x 17 mm, 2.0 mm pitch, first pad 1.5 mm from the end — matches the footprint. Schematic on p.12: DIO2 → 0 Ω → TX_EN → RF switch; crystal, no TCXO |
| FGH100MABMD | Quectel FGH100M Hardware Design v1.0, Fig. 2 and Fig. 18 | Footprint matches: 0.7 x 0.7 mm pads, 1.1 mm pitch, rows at ±5.5 mm. SPI pins 24/23/25/26/20. Supplies 3.0–3.6 V. JTAG TDO/TMS/TDI/TCK need external 10 k pull-downs (added), TRST has an internal one |
| A7672E | SIMCom A7672X Hardware Design V1.04, Fig. 2 and Fig. 4 | **T-3 settled for the outer row:** outer pads 0.6 x 2.0 mm centred on the 24.00 mm body line, i.e. ±12.0 mm — the library footprint is right, the older ±11.5 mm note was wrong. Pin numbering matches Fig. 2 |

Check 15 asks for an overlay **image** per module. Those images were **not produced**; the comparison above is numeric, read from the drawings. Treat check 15 as partly done and overlay the three footprints on the drawings in KiCad (Image import on a User layer) before ordering.

## 4. Findings table (every ID from the brief)

Status words: **done**, **changed differently**, **not done**, **open**.

### System and mechanical
| ID | Status | What changed | Evidence |
|---|---|---|---|
| A-1 | done | Three new breakout projects | `lora_v2/`, `halow_v2/`, `lte_v2/`; ERC/DRC json in each |
| A-2 | done | HaLow header rewired to the J6 pin-out; `J6: HaLow v2 ONLY` on main silk; `FITS MAIN v3 ONLY` on every breakout; old boards marked OBSOLETE in `archive/` (the originals on your PC were not edited) | Contract table: 18 of 18 pins match, position error 0.00 mm |
| A-3 | done | Outlines, standoff holes and sockets fixed first. Bodies: HaLow x 54–98 / y 8–46, LoRa 58–94 / 48–78, LTE 2–52 / 47–99. Gaps 1.95, 2.05 and 6.0 mm, all inside the 100 x 100 outline. Two M2 holes per breakout repeated on the main board, offset 0.00 mm | `docs/header_contract.csv`, `contract.json`; outlines on `User.Drawings` |
| A-4 | done (default kept) | Rectangle 100 x 100 mm | — |
| A-5 | changed differently | The v3 files were produced by new scripts, not by hand-editing. The old `generator/` is in `archive/generator_v2_OBSOLETE/` with a note; the v3 scripts are in `archive/toolchain_v3/` and are **not** needed again — edit the KiCad files directly from now on | `archive/README.md` |

### Main board power
| ID | Status | What changed | Evidence |
|---|---|---|---|
| P-1 | done | U2, U3 = TPS54302 (30 V abs max > 24.4 V clamp of SMBJ15CA). FB 100k/13.3k → 5.08 V; 100k/18.7k → 3.78 V. EN divider 510k/100k on U2. Feed-forward 75 pF (5 V) and 47 pF (LTE). Inductors 10 µH FXL1040. 100 µF 35 V electrolytic at the input | Section 5 calculations; BOM |
| P-2 | done, one target missed | Switch nodes are on F.Cu only, no vias. Pin-to-inductor pad gap 3.0 mm (pad centres 5.7 mm because the 10 x 10 mm inductor pads are large). Width 0.9 mm, **not** the 1.5 mm target: the node passes between the pads of the input capacitor so that the capacitor can sit 0.6 mm from the pins. Boot caps and FB parts are next to the IC. The 0.4 mm switch-node allowance was removed from the `.kicad_dru` | `acceptance_measurements.txt` rows 6 |
| P-3 | done | 3 GND vias within 2.0 mm of U2 pin 1 and of U3 pin 1; 2 or more at every input and output capacitor GND pad | rows 8 |
| P-4 | **open** | 44 µF ceramic at the converter, 330 µF polymer + 3 x 22 µF on the LTE breakout. Stability only estimated by hand, **no WEBENCH/SPICE result attached** | Section 5.4 |
| P-5 | done | U3 sits in the power corner beside U2. VBAT_LTE reaches J7 through 1.5 mm tracks and F/B pours at the socket | Render, layer images |
| P-6 | done | 1 nF from CT to VIN and QOD tied to VOUT on U6, U7, U8 | rows 11 |
| P-7 | partly | C12 is 1.1 mm from VIN of U4, but 3.0 mm from its GND pin (the two pins are on opposite sides of the SOT-23-5). Two GND vias within 2 mm of the GND pin. +3V3 has 44 vias into the L3 plane | rows 7, 8, 17 |
| P-8 | done, assumption | XT30PW-M (15 A, polarised). `+`, `-` and `BATT 9-15V` on silk. F1 = 2.6 A hold / 24 V polyfuse. Confirm the connector choice | BOM |
| P-9 | done | 0 Ω 1206 links JP1 (+12V), JP2 (VBAT_LTE), JP3 (whole +3V3 rail), JP4 (+3V3_LORA), JP5 (+3V3_HALOW). Feedback is sensed before each link | Schematic |

### MCU, clock and logic
| ID | Status | What changed | Evidence |
|---|---|---|---|
| M-1 | done | Y1 is 2.4 mm from pins 3/4, 4.7 mm of track, F.Cu only, 0 vias, routing keep-out around it. NX3215SA 7 pF with 2 x 8.2 pF. Bottom-layer fan-out tracks do pass under the crystal, behind the L2 ground plane (allowed by the wording of M-1) | rows 9 |
| M-2 | done | L4 and C33 beside pins 28–31; C34 at pin 62; the VDD11 link runs under the chip on F.Cu with no vias | Top render |
| M-3 | partly | NRST and VDDA capacitors are close. The 100 nF capacitors sit about 2.5–3 mm from their pins, outside the fan-out via ring, each with its own via — "acceptable" in the brief's words, not the 2 mm aim | Top render |
| M-4 | done | 100 k pull-downs R66–R69 | Schematic |
| M-5 | done | 33 Ω at the MCU on LORA_SCK/MOSI, HALOW_SCK/MOSI, FLASH_SCK; MISO resistors are on the breakouts | Schematic |
| M-6 | done | SRV05-4 ESD arrays and 100 Ω series on J4 (mic) and J8 (GNSS) | Schematic |
| M-7 | done | 1.27 mm 2 x 5 Cortex debug header | — |
| M-8 | done | SHT40 at the right edge between two routed slots, no copper pour and no vias on its island, four thin tracks only; 4-pin I2C header J9 (JST-SH) added | Top render |
| M-9 | partly | VBUS: 4.7 µF before D3. USB D+/D- are routed, **not as a length-matched pair** (full-speed only, 12 Mbit/s) | Section 6 |

### Decisions for the owner
| ID | Status | Note |
|---|---|---|
| E-1 | open (default used) | 9–15 V. With 510k/100k the 5 V converter starts at 7.15 V and stops at 5.93 V (typ.). Change the divider once the battery is chosen |
| E-2 | done (default) | 100 x 100 mm |
| E-3 | done (default) | PC2: R77 fitted = GNSS_EXTINT, R78 not fitted = LTE_STATUS |
| E-4 | open | FCC 902–928 MHz variant; Georgian permission not checked by me |

### BOM
| ID | Status | Note |
|---|---|---|
| B-1 | done, one line open | Every fitted part on the main, LoRa and HaLow boards has MPN, manufacturer, LCSC number and rating. LTE: the optional 1.27 mm debug header J3 has no LCSC number. Stock looked up on 2026-12-17: **STM32U385RGT6Q and USB4105-GF-A both showed 0 in stock at LCSC** — check again before ordering |

### LoRa breakout
| ID | Status | Note |
|---|---|---|
| L-1 | done | 10 µF + 100 nF at pin 3, 47 µF footprint (not fitted) |
| L-2 | done | Correct specification used; see section 3 |
| L-3 | done, closed with a manufacturer document | Spec V1.1 p.12 shows DIO2 driving the RF switch through 0 Ω, TXEN is that same node; RXEN goes to an unfitted resistor. **21 Dec: R3, R4, TP1, TP2 removed**, TXEN/RXEN and header 15/16 are no-connect. Ai-Thinker driver V0.0.4 also leaves TXEN/RXEN floating |
| L-4 | done | 100 k pull-up on NSS, 33 Ω on MISO, DIO2/DIO3 on test pads |
| L-5 | done, check on the part | ANT pad has no track and a copper keep-out. Confirm that your modules have the IPEX socket fitted |
| L-6 | done | Firmware note on the schematic (updated 21 Dec: DC-DC mode, as in the Ai-Thinker driver) |
| L-7 | done 21 Dec | Board re-laid out (v2.1): module turned 180° so SPI faces the header, L2+L3 solid GND, at most one via per signal, KiCad DRC 0/0 with schematic parity, ERC 0/0. See `lora_v2/REVISION_2026-12-21.md` |
| L-8 | open | Panel `panel/` still holds the 17 Dec LoRa copy (and an older HaLow copy). Rebuild the panel before ordering it |

### HaLow breakout
| ID | Status | Note |
|---|---|---|
| H-1 | done | Pins 1, 2 = +3V3_HALOW; 3, 4 = GND; 5 NC |
| H-2 | done | Regulator and its parts removed; C4, C5 (10 µF), C6 (47 µF) kept as bulk |
| H-3 | done | VBAT, VDD_FEM, VDD_IO on +3V3_HALOW with 1 µF/100 nF at the pins |
| H-4 | done | BUSY 10 k down; GPIO1–9 10 k down each; DATA2 47 k up; SCK pull-up footprint (not fitted); 9, 27, 37 open |
| H-5 | done | 24 SCK, 23 MOSI, 25 MISO, 26 INT, 20 CS |
| H-6 | done, one addition | RESET_N and WAKE 10 k down; JTAG on test pads. Added beyond the brief: 10 k pull-downs on TDO, TMS, TDI, TCK as the Hardware Design asks |
| H-7 | done, calculator not run | RF section copied unchanged from V0.0.3 (0.3 mm line, 0.2 mm gap, about 14 mm). My estimate is about 52 Ω (section 5.7). The JLC online calculator was **not** run |
| H-8 | done | `ONE REFLOW ONLY, PEAK 246 C` on the bottom silk and on the schematic |

### LTE breakout
| ID | Status | Note |
|---|---|---|
| T-1 | done | Boost converter removed; J1 pins 1–3 go straight to VBAT_LTE |
| T-2 | done | 1 µF, 100 nF, 33 pF, 10 pF at pins 55–57 plus 330 µF polymer and 3 x 22 µF; VBAT_LTE as pours on L1 and L3; TVS SMF5.0A (5 V stand-off) |
| T-3 | done numerically, image missing | See section 3 |
| T-4 | done | Two TXS0104E, VCCA from VDD_1V8, VCCB from +3V3 |
| T-5 | done | NPN drivers, 47 k base pull-downs, no capacitors on PWRKEY/RESET |
| T-6 | done | USB_BOOT only on the debug header |
| T-7 | done, check in hand | 22 Ω on CLK/DATA/RST, 100 nF on SIM_VDD, SRV05-4 at the holder. Holder at the bottom edge. **Which way the card slides out was not verified in 3D** |
| T-8 | done | 0.35 mm line, 7.5 mm long, pi network (0 Ω fitted, shunts not fitted), ESD footprint, U.FL. GNSS_ANT and BT_ANT open |
| T-9 | done | GND pads to L2 with vias, via array under the module |
| T-10 | done | Debug header (VBUS, D+, D-, USB_BOOT, GND) and UART log test pads |
| T-11 | done | RTS, CTS, STATUS, RESET on J1 |

## 5. Calculations

### 5.1 Feedback dividers (Vref 0.596 V for TPS54302, 0.6 V for TLV62569)
- 5 V: 0.596 x (1 + 100k/13.3k) = **5.08 V**
- LTE: 0.596 x (1 + 100k/18.7k) = **3.78 V**
- 3.3 V: 0.6 x (1 + 100k/22k) = **3.33 V** (22.1 k was replaced by 22 k, a stocked 1 % value)

### 5.2 EN threshold of U2 (510 k / 100 k, EN currents 0.7 µA and 1.55 µA)
- Start: 1.23 x 6.1 − 0.7 µA x 510 k = **7.15 V** typical (7.45 V worst case)
- Stop: 1.16 x 6.1 − 2.25 µA x 510 k = **5.93 V** typical (5.56 V worst case)
- EN pin voltage: 2.2 V at 12 V, 2.6 V at 15 V, 4.2 V at the 24.4 V clamp — below the 5.5 V recommended limit

### 5.3 Inductor ripple (10 µH, 400 kHz)
| Converter | 9 V in | 12 V in | 15 V in | 15 V in at 290 kHz (slowest part) |
|---|---|---|---|---|
| 5.08 V | 0.55 A | 0.73 A | 0.84 A | 1.16 A |
| 3.78 V | 0.55 A | 0.65 A | 0.71 A | 0.98 A |

Peak inductor current during a 2 A LTE burst is about 2.5 A. The high-side limit of the TPS54302 is 4 to 6 A. The FXL1040-100-M is listed by LCSC with 7.8 A rated and 8.5 A saturation current, 30 mΩ — above the 6 A limit. That figure comes from the distributor listing, not from the maker's datasheet.

### 5.4 LTE burst voltage (check 10)
- Path resistance converter → module, estimated: 0 Ω link 20 mΩ + main copper 10 mΩ + three header pins in parallel 7 mΩ + six ground pins 3 mΩ + breakout copper 5 mΩ = **45 mΩ → 0.09 V at 2 A**
- Effective capacitance after DC-bias derating: about **400 µF**
- Loop crossover estimated by hand from the TI equations: 3 to 5 kHz. Transient dip ≈ I / (2π · fc · C) = **0.16 to 0.27 V**
- Minimum at the module: 3.78 − 0.09 − 0.20 = **3.49 V** (fc 4 kHz), **3.43 V** (fc 3 kHz), **3.33 V** if the output is also 2.5 % low
- Verdict: **marginal. Not proven.** Options, cheapest first: (a) change the 18.7 k bottom resistor of U3 to 17.4 k → 4.02 V, still below the 4.2 V limit; (b) fit a second 330 µF; (c) run WEBENCH. Do bench step 5 (2 A pulsed load) before the modem is connected

### 5.5 Inrush
- Converter soft-start 5 ms: LTE rail 441 µF x 3.78 V / 5 ms = **0.33 A**; 5 V rail 0.05 A
- Load switches with CT = 1 nF (rise about 1.6 ms): LoRa 57 µF → **0.12 A**, HaLow 69 µF → **0.14 A**, GNSS 10 µF → 0.02 A. Without CT (65 µs) 60 µF would draw about 3 A

### 5.6 Crystal
- C = 2 x (CL − Cstray) = 2 x (7 − 2.9) = **8.2 pF**
- gm_crit = 4 · ESR · (2πf)² · (C0 + CL)² with ESR 70 kΩ, C0 1 pF = **0.76 µA/V**. The STM32U385 limits are 0.5 / 0.75 / 1.7 / 2.7 µA/V for the four LSE drive levels, so firmware must select **medium-high drive (LSEDRV = 10)**

### 5.7 50 Ω lines on JLC04161H-7628 (L1 to L2 prepreg 0.2104 mm, εr 4.4, 35 µm copper)
| Line | Geometry | Estimate |
|---|---|---|
| LTE RF_ANT | microstrip 0.35 mm, ground cleared 0.57 mm each side, 7.5 mm long, no vias | **51 Ω** (Hammerstad, with copper thickness); solder mask lowers it by about 1 Ω |
| same, other widths | 0.30 / 0.33 / 0.37 / 0.40 mm | 55.5 / 52.9 / 49.7 / 47.6 Ω |
| HaLow RF | coplanar with ground, 0.30 mm line, 0.20 mm gap, about 14 mm | 56.6 Ω for zero copper thickness; about **52 Ω** with 35 µm copper |
| LoRa | no PCB line — antenna on the module's IPEX socket | — |

These are closed-form estimates, not field-solver results, and the JLC impedance calculator was not run. All three antenna paths are designed for 50 Ω; when ordering, do **not** tick "impedance control" unless you also send JLC the target (it adds cost); for a 7 mm and a 14 mm line the ±10 % of the standard stack-up is adequate.

## 6. Assumptions and values not confirmed in a datasheet

1. Battery 9–15 V, XT30PW-M connector, 2.6 A polyfuse.
2. Board-to-board height 11 mm (8.5 mm socket + 2.5 mm header plastic) → M2 x 11 mm standoffs. Measure with the real parts.
3. Path resistances in 5.4 and the 3–5 kHz crossover are estimates.
4. FXL1040 10 µH saturation current (8.5 A) taken from the LCSC listing, not the maker's datasheet. J3 uses the generic 2 x 5 1.27 mm SMD land pattern for the Samtec FTSH-105-01-L-DV-K (keyed, shrouded) — compare with the Samtec drawing.
5. Crystal stray capacitance 2.9 pF assumed.
6. HaLow and LTE line impedances are formula estimates.
7. The TPS22917 symbol has its QOD pin typed "passive" instead of "open collector" so that ERC accepts QOD tied to VOUT. Electrically nothing changes.
8. USB D+/D- are not length-matched and take different routes. Acceptable for full-speed USB; say so if you want it redone as a pair.
9. The MCU was turned 90° from the v2 placement so that each pin group faces its connector. Pin assignments are unchanged.
10. The mic level-shifter block sits left of J4, under the LTE breakout; test points TP12/TP13 (LTE UART) are in the open power corner.
11. Hand assembly was assumed: no fiducials on the single boards (three on the panel rails), 0603 passives on the main board, 0402 only where the HaLow and LTE module layouts already used them.
12. SIM card slide direction, IPEX socket on the Ra-01SH, HaLow licence (E-4), STM32 alternate functions: not verified.
13. Signal names are printed at J1, J4, J8 and as test-point labels; J3, J5, J6, J7 have a function label and pin-1 mark only (no room under the sockets). The pin tables are on the schematic sheet.
14. 39 reference designators are hidden on the main silkscreen where they would overlap; use the assembly PDF (`F.Fab` page) for hand placement.

## 7. Acceptance checks (section 10)

| # | Check | Result |
|---|---|---|
| 1 | ERC/DRC, zones refilled | **Pass on errors** (0 everywhere). Warnings explained in section 8. No exclusions added |
| 2 | Parity | Nets, values, footprints clean. 4 `footprint_filters_mismatch` notes (F1, J8, J9 on main; SIM holder on LTE): the stock symbol's filter list does not name the chosen footprint |
| 3 | Header contract | **Pass**: 16/16, 18/18, 20/20 pins at 0.00 mm with matching nets (`header_contract.csv`). LTE pins 13/14 (RTS/CTS) are unconnected on the main board, as section 5.1 of the brief allows |
| 4 | Collision | Bodies clear by 1.95 mm or more and inside the main outline; standoff holes coincide. **Only outlines were checked numerically — there is no assembled 3D image from KiCad.** The HTML viewer shows the stack from the real renders |
| 5 | Input protection | Pass: 24.4 V clamp < 30 V abs max |
| 6 | Switch nodes | F.Cu only, 0 vias, pad gap 3.0 mm. Width 0.9 mm (target 1.5 mm not met) |
| 7 | Input capacitors | U2, U3: 0.6 mm. U4: 1.1 mm to VIN, 3.0 mm to GND (**not met on the GND side**) |
| 8 | Converter GND | U2: 3 vias, U3: 3 vias within 2 mm. U4: 2 |
| 9 | Crystal | 2.4 mm, 0 vias, nothing else on F.Cu under it |
| 10 | LTE supply | **Open** — calculation only, marginal (5.4) |
| 11 | Load switches | Pass |
| 12 | L2 plane | One polygon, 0 tracks on L2 and L3 |
| 13 | RF lines | Estimates attached (5.7); calculator not run |
| 14 | BOM | Pass except LTE J3 (optional header); stock date 2026-12-17 |
| 15 | Land patterns | Numeric comparison done; **overlay images missing** |
| 16 | Renders | Top, bottom, perspective for every board and the four copper layers of the main board are in `docs/renders/`. I looked at the top views of the main board, the LoRa board and the panel; **I did not inspect every copper-layer image** |
| 17 | JLC limits | Main: min track 0.13 mm, all vias 0.3 mm drill / 0.6 mm pad. HaLow keeps three 0.5/0.8 mm vias from V0.0.3 |

## 8. Every remaining warning

**Main board**
- 6 x `track_dangling`, 9 x `via_dangling`: leftovers of the MCU fan-out (a short stub at the end of a lane, or a fan-out via that ended up used on one layer). Removing them would break a connection because the next track starts inside that pad. Electrically harmless; the vias can serve as probe points.
- 2 x `silk_edge_clearance`: the outline of the XT30 connector overhangs the board edge by design.
- 3 x `footprint_filters_mismatch`: see check 2.

**LTE**: 1 x `footprint_filters_mismatch` (nano-SIM holder).

**Panel**: 66 x `missing_courtyard` (mouse-bite and tooling holes are bare drill footprints); 4 x `isolated_copper` (the HaLow ground pour is drawn larger than the board, so slivers land on the waste rail).

## 8a. Cross-check on your own PC (KiCad MCP server, KiCad 10.0.4)

The folder was copied to `Documents\KiCad\10.0\projects\Capsule_HW_v3` and each project was opened and checked through your KiCad MCP server, with zones refilled and schematic parity on:

| Board | ERC | DRC errors | DRC warnings on the PC |
|---|---|---|---|
| main v3 | 0 | 0 | 20 — the same 17 + 3 parity notes as above |
| LoRa v2 | 0 | 0 | 0 |
| HaLow v2 | 0 | 0 | 0 |
| LTE v2 | 0 | 0 | 3 — the SIM-holder filter note, plus 2 x `lib_footprint_mismatch` for the TSSOP-14 of U3/U4: your 10.0.4 library copy of that footprint differs slightly from the 10.0.9 one the board was built with. Harmless; "Update footprints from library" clears it |

The MCP reports are next to each board as `*-drc_on_PC.json`. The panel was not re-checked on the PC.

## 9. Panel

- 96 x 92 mm, 5 mm rails left and right, 2 mm routed slots, 3 mm tabs with 0.5 mm mouse-bite holes, three 2.0 mm tooling holes and three fiducials on the rails. Tabs were placed at least 3.7 mm from any pad.
- JLCPCB counts this as **three different designs in one panel** and charges for it; set "Different Design: 3" when quoting (rule read on jlcpcb.com on 2026-12-17: up to 10 designs with "Panel by Customer"). Compare the quote with three separate orders before deciding — for 5 pieces each the separate orders may be cheaper.

## 10. How the main board was routed (so you know what to distrust)

A commercial autorouter could not be used in this session, so the boards were routed with a small grid router written for the job (0.05 mm grid, rip-up and re-route). Converters, crystal, SMPS, sensor island, USB-C pad links and all supply tracks were placed by explicit coordinates first; the remaining signals were routed automatically with 0.15 mm tracks. Consequences: more vias than a hand layout (575 on the main board, 339 of them ground), tracks that are not always the shortest, and no pair routing. Everything obeys the board rules, but a human review of the F.Cu and B.Cu images is still worth an hour.
