# HaLow breakout v2: design brief for an AI engineer

Project: Capsule (acoustic sensing capsule, senior design capstone). Owner: Vazha Saginadze.
Board: `Capsule_HW_v3/halow_v2/capsule_halow_v2.kicad_pro` (KiCad 10).
Brief written: 20 Dec 2026, from the files saved 19 Dec 2026 23:40 UTC (board) and 23:32 UTC (schematic).
Fabrication: JLCPCB. Assembly: by hand, by the owner. **Nothing has been ordered.**

---

## 0. How to use this file

### What to send to the AI

1. This file (it sits in `halow_v2/`).
2. **The whole `Capsule_HW_v3` folder**, not only `halow_v2/`. Reasons:
   - `halow_v2` loads its "Capsule" symbol and footprint library from `../lib/` (`fp-lib-table`, `sym-lib-table`, both via `${KIPRJMOD}/../lib`). Without `lib/` the FGH100M symbol, footprint and 3D model links break.
   - The blocking item HL-1 is a change on `main_v3/`.
3. Quectel **FGH100M Hardware Design v1.0** (PDF). It is the source for every [Datasheet] item about the module.
4. Optional: Hirose U.FL-R-SMT-1 drawing, JLCPCB 4-layer stackup page (JLC04161H-7628).

### Opening prompt to paste

> You are a senior PCB and RF engineer working in KiCad 10. Read `halow_v2/AI_BRIEF_HaLow_v2.md` completely before you open or edit anything. Your job is to improve and finish the HaLow breakout v2 so it can be ordered from JLCPCB, and to fix main v3's HaLow socket J6 to match it (item HL-1). Work on a copy of the folder, never on the originals, and close nothing the owner has open. Do not change anything listed in section 3 ("Fixed") unless you first explain why and the owner agrees. Never invent a pin-out, land pattern, part number or datasheet value: if you cannot confirm it in a manufacturer document, mark it OPEN and tell the owner. A clean DRC/ERC is necessary but proves little; section 10 lists the checks that count. For every change, state the reason ("why"). The owner is learning, especially high-speed and RF design, so explain your findings like a teacher: plain words, define each term the first time, no assumed expertise. At the end, return the table described in section 11.

### Labels used below

- **BLOCKER**: the hardware cannot work or can be damaged. **MUST**: fix before ordering. **SHOULD**: clear improvement. **NICE**: polish.
- **[Datasheet]**: from the Quectel FGH100M Hardware Design v1.0. **[Measured]**: read or calculated from the project files. **[Assumed]**: an input to a calculation that was not measured. **[Verify]**: not confirmed; check it.
- Coordinates are KiCad page coordinates in mm, exactly as stored in the `.kicad_pcb` file (x right, y down).

---

## 1. What this board is, and where it fits

- **The system.** Capsule is a low-power acoustic sensor that is dropped in a forest to detect and locate sounds (illegal logging, hunting) for wildlife and national-park protection. Several "slave" capsules record 10 s audio clips (48 kHz, 16-bit, about 0.96 MB each) and send them to a "master" capsule, which locates the source by time difference of arrival. Target spacing is about 300 m in semi-dense forest.
- **This board's job.** It carries the **Quectel FGH100MABMD** Wi-Fi HaLow module (IEEE 802.11ah, 850–950 MHz). HaLow carries the audio clips from slave to master; the owner's goal is at least 3–5 Mbit/s. LoRa (a separate breakout) carries only short control messages.
- **Normally off.** The main board switches this board's 3.3 V supply on only when there is audio to send, so standby current matters.
- **Host.** An STM32U385RGT6Q on the main board (main v3) talks to the module over **SPI**. The module is always the SPI slave.
- **Construction.** Each radio is a small breakout that plugs into the main board through a 2.54 mm 2-row header (male header on the breakout's bottom, socket on the main board's top). Antenna: board U.FL → SMA bulkhead pigtail → low-cost 915 MHz whip.

---

## 2. Status on 20 Dec 2026

| Item | State |
|---|---|
| Schematic | Complete. ERC: **0 errors**, 1 warning ("Symbol FGH100M doesn't match copy in library Capsule"). See HL-7. |
| Layout | Complete, all nets routed. DRC (zones refilled, schematic parity on): **0 errors**, 4 warnings, all `net_conflict` parity on pins that are deliberately unconnected (J1 pin 11, U2 pins 9, 27, 37). |
| Pin map | All 40 module pins checked against the Quectel pin table and land pattern figure (pads 0.7 × 0.7 mm, 1.1 mm pitch). [Measured] |
| RF line | Calculated 49.2–51.2 Ω for the JLC stackup. No change needed (section 7.1). |
| Fabrication files in `fab/` | **Out of date** (17 Dec 2026, before every change in this brief). Regenerate (HL-2). |
| Main board socket J6 | **Does not match this board's new header pinout.** BLOCKER (HL-1). |

---

## 3. Fixed: do not change without the owner's agreement

| Topic | Requirement | Why |
|---|---|---|
| Module | Quectel FGH100MABMD (LCSC C23509203), SPI mode. | Already bought; chosen for open drivers and LCSC stock. |
| Board outline | 44.00 × 38.00 mm, x 100–144, y 100–138, chamfered corners. | Fits the main v3 floorplan beside the other breakouts. JLC prices every board under 100 × 100 mm the same, so shrinking saves nothing. |
| Header J1 position | Pin 1 at (108.95, 105.75); 2 × 9, 2.54 mm; male header PZ254V-12-18P (C492426) on the **bottom** (B.Cu, rotated 180°). | Must land exactly on main v3 socket J6 (section 4.2). |
| Mounting holes | H1 (141.00, 135.00), H2 (141.15, 102.85); M2, 2.2 mm NPTH. | Must line up with main v3 standoff holes. The capsule is airdropped, so the header alone cannot hold the board. |
| J1 pinout | As in section 4.1. Changed by the owner on 19 Dec 2026. **This is now the contract; main v3 follows it.** | Owner's decision. |
| Stackup | 4 layers, 1.6 mm, JLC04161H-7628, 1 oz outer / 0.5 oz inner, ENIG, tented vias, impedance control ordered. | The 50 Ω RF line was calculated for it (section 7.1). |
| Layer use | In1 and In2 are both solid GND planes with no tracks. | Every signal on either outer layer has an unbroken ground directly beneath it. |
| JLC limits | Standard 4-layer capability, no surcharge: track/space ≥ 0.127 mm, drill ≥ 0.3 mm, via annular ring ≥ 0.15 mm, copper to edge ≥ 0.3 mm. Encoded in `capsule_halow_v2.kicad_dru`. | Cost. |
| Part sizes | Resistors and capacitors 0603 or larger. 0402 only on the RF path (R15, C12, C13, D1). | Hand soldering. RF parts stay small to keep the 50 Ω line uniform. |
| Assembly order | Bottom side first, top side second; module last; **one reflow only** for the module. | [Datasheet] limits the module to one reflow; it must be fitted after the other side. |
| Schematic style | One sheet. Blocks in dashed rectangles. Net labels and power-port symbols instead of long wires. A "Why:" note per block. | Owner's required style. |
| Documentation | Every design decision states its reason. | Owner's requirement. |

---

## 4. The header: the contract with main v3

### 4.1 J1 pinout (frozen)

Main-board MCU pin numbers are U1 pins on main v3 [Measured]. Port names are from an older brief and must be confirmed in STM32CubeMX [Verify].

| J1 pin | Net | Module pin | Main v3 MCU (U1 pin) |
|---|---|---|---|
| 1, 2 | +3V3_HALOW | (supply, see 5.1) | from load switch U7 |
| 3, 4, 6, 8, 14, 16, 18 | GND | | |
| 5 | HALOW_CS | 20 | 27 (PB10) |
| 7 | HALOW_MOSI | 23 | 36 (PB15), through 33 Ω R63 |
| 9 | HALOW_SCK | 24 | 34 (PB13), through 33 Ω R62 |
| 10 | HALOW_MISO | 25 (via R5 22 Ω) | 35 (PB14) |
| 11 | not connected | | |
| 12 | HALOW_INT | 26 | 37 (PC6) |
| 13 | HALOW_BUSY | 10 | 40 (PC9) |
| 15 | HALOW_RESET_N | 8 | 38 (PC7) |
| 17 | HALOW_WAKE | 6 | 39 (PC8) |

The main board also drives HALOW_EN from U1 pin 41 into load switch U7 (TPS22917). EN does not go to this board.

### 4.2 Mechanical mating [Measured]

- Main v3 J6 is `PinSocket_2x09_P2.54mm_Vertical` on F.Cu, pin 1 at (163.00, 113.80) on the main board's page.
- **HaLow page coordinates + (54.05, 8.05) = main page coordinates.** The breakout sits component-side up above the main board (no mirroring). In main coordinates its outline is x 154.05–198.05, y 108.05–146.05.
- H1 and H2 map to (195.05, 143.05) and (195.20, 110.90) on main. Confirm that main v3 has M2 holes there [Verify].
- An earlier check found only low parts under the breakout and roughly 11 mm between boards with a standard socket. Re-check with the exact socket and header [Verify].

### 4.3 HL-1 BLOCKER: main v3 J6 still has the old pinout

Main v3 J6 (file dated 17 Dec 2026) is wired to the old order. When the boards are mated:

| Pin | This board (J1) | Main v3 J6 now | Result |
|---|---|---|---|
| 5 | HALOW_CS | NC | Module never selected (R10 holds CS high). |
| 7 | HALOW_MOSI | HALOW_SCK | Clock and data swapped. |
| 9 | HALOW_SCK | HALOW_MOSI | Clock and data swapped. |
| 11 | NC | HALOW_CS | MCU chip-select goes nowhere. |
| 13 | HALOW_BUSY | HALOW_RESET_N | Two outputs (MCU and module) tied together. |
| 14 | GND | HALOW_WAKE | **MCU output shorted to GND whenever WAKE is driven high.** |
| 15 | HALOW_RESET_N | HALOW_BUSY | MCU pin is an input, so R11 holds the module in reset forever. |
| 17 | HALOW_WAKE | GND | Module wake input tied low permanently. |

Pins 1–4, 6, 8, 10, 12, 16 and 18 already agree.

**Fix (on `main_v3/`):** rewire J6 to: 1, 2 = +3V3_HALOW; 3, 4, 6, 8, 14, 16, 18 = GND; 5 = HALOW_CS; 7 = HALOW_MOSI; 9 = HALOW_SCK; 10 = HALOW_MISO; 11 = NC; 12 = HALOW_INT; 13 = HALOW_BUSY; 15 = HALOW_RESET_N; 17 = HALOW_WAKE. Re-route the main board traces, re-run main DRC/ERC, then produce a pad-by-pad table proving every J1 pad lands on the same net at J6 (check 10.3). Update main v3 test points and silkscreen labels if they name pins.

---

## 5. Circuit: what each part does and why

### 5.1 Power

- **Source (main v3):** TLV62569 3.3 V converter (2 A) → TPS22917 load switch U7 (CT = 1 nF, so the rail rises in about 1.6 ms with low inrush) → JP5 0 Ω → C20 10 µF → J6 pins 1, 2.
- **On this board:** +3V3_HALOW enters at J1 pins 1, 2. C6 47 µF (1206) is the input bulk capacitor.
- **Three 0 Ω links** split the supply into the module's three rails:

| Link | Rail net | Module pin | Local capacitors |
|---|---|---|---|
| R30 | HALOW_VBAT | 17 | C4 10 µF, C9 1 µF, C8 100 nF |
| R31 | HALOW_VFEM | 4 (RF front-end) | C5 10 µF, C10 100 nF |
| R32 | HALOW_VDDIO | 22 (I/O) | C7 1 µF, C11 100 nF |

  Why: lifting one link and inserting an ammeter measures that rail's current separately for the battery budget. The Quectel guide shows the same three resistors.
- **Rule:** VDD_IO must never exceed VBAT [Datasheet]. Never remove R30 while R32 is fitted.
- **Module supply limits [Datasheet]:** VBAT and VDD_FEM 3.0–3.6 V (3.3 V typical); VDD_IO 1.8–3.6 V. The supply must be able to deliver at least 0.5 A. No strict power-on sequence, apart from VDD_IO ≤ VBAT.
- **Currents [Datasheet], 915 MHz:**
  - TX 1 MHz MCS0: 120 mA on VDD_FEM + 58 mA on VBAT (the highest case), 21 dBm out.
  - RX 1 MHz MCS0: 5 mA + 27 mA.

### 5.2 SPI (the module's SDIO pins in SPI mode) [Datasheet]

| Module pin | SDIO name | SPI use | Pull resistor |
|---|---|---|---|
| 24 | SDIO_CLK | SCK | R26 10 k to VDDIO, **DNP** (SPI mode 0 idles low) |
| 23 | SDIO_CMD | MOSI | R6 10 k to VDDIO |
| 25 | SDIO_DATA0 | MISO | R7 10 k to VDDIO; R5 22 Ω series toward J1 |
| 26 | SDIO_DATA1 | INT (interrupt to host) | R8 10 k to VDDIO |
| 20 | SDIO_DATA3 | CS | R10 10 k to VDDIO |
| 19 | SDIO_DATA2 | (SPI-mode strap) | R9 **47 k** to VDDIO (required in SPI mode) |

Host requirements [Datasheet]:
- level-triggered interrupt
- full-duplex SPI
- DMA. Up to 25 Mbps at a 50 MHz clock; without DMA the rate drops sharply (example given: about 2 Mbps with an 8-byte DMA buffer).

On the main board, 33 Ω series resistors sit at the MCU end of SCK and MOSI (R62, R63). Do not add more on this board.

### 5.3 Control pins [Datasheet unless noted]

- **RESET_N (pin 8):** active low. R11 **100 k** to GND keeps the module in reset until the MCU drives it high. It was changed from 10 k on purpose: 10 k wastes 0.33 mA for as long as RESET_N is held high, which may exceed the module's own sleep current. The guide gives no value. [Measured]
- **WAKEUP_IN (pin 6):** used for power-saving mode, so it comes from an MCU output. R12 **100 k** to GND, for the same reason as R11. The guide says that if power-saving mode is *not* used, pull it up to VBAT with 10 k.
- **BUSY (pin 10):** module output to an MCU input. R16 10 k to GND, as the guide asks.

### 5.4 Unused pins [Datasheet]

- GPIO1–GPIO9 (pins 11–16, 30, 29, 28): each pulled to GND with 10 k (R17–R22, R23–R25). The guide requires this; without it VDD_IO has leakage current.
- RESERVED pins 9, 27, 37: left open, as required.

### 5.5 JTAG test port (pins 32–36) [Datasheet]

- TDO 32, TMS 33, TDI 34, TRST 35, TCK 36. The guide says the port is "for module testing". It does not go to the main board.
- External 10 k pull-downs on TDO, TMS, TDI and TCK (R13, R27, R28, R29), as the guide asks. TRST has a 10 k pull-down inside the module, so it has none outside.
- Brought out to bare test pads TP1–TP5 (1.0 mm, excluded from BOM and placement files), because the LGA pads cannot be probed once the module is soldered.

### 5.6 RF chain [Datasheet: π-match + ESD, series part 0 Ω, ESD below 0.05 pF]

Pin 40 → **C12** (shunt to GND, DNP) → **R15** 0 Ω 0402 (series) → **C13** (shunt, DNP) + **D1** ESD diode (DNP, under 0.05 pF) → **J2** Hirose U.FL-R-SMT-1 (C88374).

- C12 and C13 show "10p DNP" only as placeholders. Real values come from measuring the actual antenna and pigtail with a vector network analyser (VNA). Until then, fit nothing there.

### 5.7 Complete parts list [Measured from the board file]

| Ref | Value | Package | Side | LCSC | Function |
|---|---|---|---|---|---|
| U2 | FGH100MABMD | Quectel LGA-40, 13 × 13 mm | Top | C23509203 | HaLow module, at (130.75, 120.37), rotated 180° |
| J1 | PZ254V-12-18P | 2 × 9 header, 2.54 mm, THT | Bottom | C492426 | To main v3 J6 |
| J2 | U.FL-R-SMT-1(80) | U.FL | Top | C88374 | Antenna connector |
| R30, R31, R32 | 0 Ω | 0603 | Top | C21189 | Rail links VBAT, VFEM, VDDIO |
| C6 | 47 µF | 1206 | Bottom | C96123 | +3V3_HALOW input bulk |
| C4, C5 | 10 µF | 0805 | Bottom | C15850 | VBAT, VFEM bulk |
| C7, C9 | 1 µF | 0603 | Bottom | C15849 | VDDIO, VBAT |
| C8 | 100 nF | 0603 | Bottom | C1591 | VBAT, nearest to pin 17 |
| C10, C11 | 100 nF | 0603 | Top | C1591 | VFEM, VDDIO |
| R6, R7, R8, R10 | 10 k | 0603 | R6–R8 bottom, R10 top | C25804 | SPI pull-ups to VDDIO |
| R26 | 10 k, DNP | 0603 | Bottom | C25804 | SCK pull-up, not fitted |
| R9 | 47 k | 0603 | Top | C25819 | DATA2 SPI-mode strap |
| R5 | 22 Ω | 0603 | Bottom | C23345 | MISO series |
| R11, R12 | 100 k | 0603 | Bottom | C25803 | RESET_N, WAKE pull-downs |
| R16 | 10 k | 0603 | Bottom | C25804 | BUSY pull-down |
| R17–R22 | 10 k | 0603 | Bottom | C25804 | GPIO1–6 pull-downs |
| R23–R25 | 10 k | 0603 | Top | C25804 | GPIO7–9 pull-downs |
| R13, R27, R28, R29 | 10 k | 0603 | Bottom | C25804 | JTAG pull-downs |
| R15 | 0 Ω | 0402 | Top | C17168 | RF series |
| C12, C13 | 10 pF placeholder, DNP | 0402 | Top | (C32949) | RF shunt match |
| D1 | ESD < 0.05 pF, DNP | 0402 | Top | none chosen | RF ESD |
| TP1–TP5 | TDO, TMS, TDI, TRST, TCK | 1.0 mm pad | Top | none | JTAG test pads |
| H1, H2 | M2 | 2.2 mm NPTH | | none | Mounting holes |

Every fitted part has an MPN and LCSC number in its fields. D1 (not fitted) has no part chosen yet.

---

## 6. Layout as built

### 6.1 Stackup

| Layer | In the KiCad file | JLC04161H-7628 (what will be ordered) |
|---|---|---|
| F.Cu | 35 µm | 35 µm |
| Prepreg | 0.21 mm, εr 4.4 | 0.2 mm, one sheet of 7628 (JLC lists εr 4.4 and 4.6 in different places) |
| In1.Cu | 15.2 µm, **GND plane** | 17.5 µm |
| Core | 1.06 mm | 1.065 mm |
| In2.Cu | 15.2 µm, **GND plane** | 17.5 µm |
| Prepreg | 0.21 mm | 0.2 mm |
| B.Cu | 35 µm | 35 µm |

The file's values do not affect fabrication; JLC builds the stackup chosen on the order page. HL-4 aligns the file anyway.

### 6.2 What is on each layer

- **F.Cu:** module, RF chain, most top passives, signals, the 3.3 V supply trace, GND pour ("pour GND F"), and two small GND zones "RF-G" beside the RF pin.
- **In1:** solid GND ("pour L2_GND").
- **In2:** solid GND ("pour L3_GND"). It was a +3.3 V plane until 20 Dec 2026. Why it changed: bottom-layer signals used to reference 3.3 V and top-layer signals GND. At every via where a signal changed layer, its return current had to cross between two different nets through some distant capacitor, which makes a large, radiating loop. With both inner layers GND, a GND via beside each signal via gives the return current a short path.
- **B.Cu:** J1 (through-hole), bottom passives, signals, GND pour.
- **No tracks on In1 or In2.** Keep it that way.

### 6.3 Placement summary

- **Top:** U2; the RF chain (C12, R15, C13, D1, J2) in the bottom-right corner; R9, R10; C10, C11; R23–R25; R30, R31, R32; TP1–TP5 in a row at y 133.4.
- **Bottom:**
  - C4, C8, C9 (VBAT) and C7 near the module
  - C5 just outside the module's right edge, beside the VFEM pin
  - R11, R12, R16 under the module's right edge, about 2.5 mm in from pins 8, 6, 10; vias touch their pads
  - R6–R8 and R26 in a column at x 122.75
  - R17–R22 in a row at y 110.85
  - R13, R27, R28, R29 under the JTAG test pads
  - C6 near J1
  - J1

### 6.4 RF line [Measured]

- **Grounded coplanar waveguide** on F.Cu: track 0.30 mm wide, 0.25 mm gap to the top GND pour, In1 GND 0.2–0.21 mm below, GND vias along both sides, keep-out under the U.FL. It runs straight down from pin 40 (135.15, 125.87) to the U.FL signal pad (135.15, 133.82), **7.95 mm** centre to centre, with R15 on the line.
- **Correction:** earlier notes quoted 10.74 mm. That figure double-counted a duplicate track segment on HALOW_ANT (HL-6). The real line is shorter, so the RF results in 7.1 are conservative.
- Module GND pads use **solid** zone connections (no thermal relief spokes), as the guide asks for pads beside the RF pin.

### 6.5 Power distribution

- +3V3_HALOW is one 0.6 mm F.Cu trace: J1 pins 1–2 → along the top edge at y 103.6 → down the right edge at x 142.6 → R31. Branches go to R30 (0.6 mm) and R32 (0.5 mm). It keeps 3.46 mm from H2's centre.
- After each link: VBAT 0.5 mm, VFEM 0.5 mm, VDDIO 0.3 mm.
- Why one trace and not a plane: only three points need 3.3 V, and the capacitors after each link supply the module's fast current peaks.

### 6.6 Grounding and stitching

- 133 GND vias (all 0.6 mm pad / 0.3 mm drill):
  - one beside each module GND pin
  - at each decoupling capacitor GND pad
  - beside every signal via that changes layer
  - a ring 1 mm inside the board edge at 2.5 mm pitch
  - a 3 mm grid in open areas
- Placement rules used: at least 0.45 mm from other-net copper, none under parts, at least 2.9 mm from mounting holes, at least 0.6 mm from the RF line.
- Zone settings: F.Cu, B.Cu and In1 pours use 0.4 mm thermal gap / 0.5 mm spoke; In2 uses 0.3 / 0.4 mm with 0.25 mm pad clearance.

### 6.7 Tracks, vias, rules

- Signals 0.3 mm; JTAG 0.2 mm; supplies 0.5–0.6 mm; RF 0.3 mm.
- 22 signal and power vias, all 0.6 / 0.3 mm.
- `capsule_halow_v2.kicad_dru`: minimum drill 0.3 mm, via ring 0.15 mm, hole to hole 0.25 mm, copper to edge 0.3 mm, inner clearance 0.127 mm, silkscreen text ≥ 0.8 mm high / 0.15 mm stroke.
- Board setup minimums: track and clearance 0.127 mm.
- The net classes were copied from the main board, including LTE_PWR, USB_90R and +12 V/+5 V patterns that do not exist here (HL-5).

### 6.8 Silkscreen

- J1 signal names on the top side.
- Rail labels VBAT, FEM, IO at the 0 Ω links.
- Bottom note "ONE REFLOW ONLY / PEAK 246C MAX".

---

## 7. Calculated and checked results

Recalculate anything your changes affect.

### 7.1 RF line impedance [Measured]

- **Method:** 2-D finite-difference field solver of the actual cross-section: 35 µm copper, etch taper, solder mask εr 3.8 (30 µm in the gaps, 15 µm on copper). Cross-checked against the closed-form grounded-CPW formula within about 2 %.
- **Current line (0.30 mm wide, 0.25 mm gap):**

| Prepreg h | εr | Z0 | εeff |
|---|---|---|---|
| 0.20 mm | 4.4 | 50.0 Ω | 3.334 |
| 0.20 mm | 4.6 | 49.2 Ω | 3.454 |
| 0.21 mm | 4.4 | 51.2 Ω | 3.315 |
| 0.21 mm | 4.6 | 50.3 Ω | 3.433 |

- **Width for exactly 50 Ω (mm):**

| Gap | h | εr 4.4 | εr 4.6 |
|---|---|---|---|
| 0.20 | 0.20 | 0.293 | 0.280 |
| 0.20 | 0.21 | 0.300 | 0.298 |
| 0.25 | 0.20 | 0.305 | 0.300 |
| 0.25 | 0.21 | 0.320 | 0.313 |

- **Over 850–950 MHz** (computed for the double-counted 10.74 mm length, so conservative): worst |S11| −41 dB, loss about 0.08 dB. **Conclusion: no RF change needed.**

### 7.2 Decoupling: supply pad to module pin [Measured]

| Cap | Value | Side | Distance to pin |
|---|---|---|---|
| C8 | 100 nF | Bottom | 1.19 mm (pin 17) |
| C11 | 100 nF | Top | 2.44 mm (pin 22) |
| C10 | 100 nF | Top | 2.74 mm (pin 4) |
| C9 | 1 µF | Bottom | 2.78 mm (pin 17) |
| C7 | 1 µF | Bottom | 3.23 mm (pin 22) |
| C4 | 10 µF | Bottom | 4.66 mm (pin 17) |
| C5 | 10 µF | Bottom | 4.77 mm (pin 4) |

- Every capacitor GND pad has a GND via within 1.6 mm.
- Every module GND pin has a GND via within 1.0–1.6 mm.

### 7.3 Return paths and coupling [Measured]

- No signal track crosses a void in its reference plane.
- SPI signal vias have a GND via 1.32–1.36 mm away. GND vias were later added beside the WAKE, RESET_N and BUSY vias; those were not re-measured.
- BUSY and INT run 0.475 mm apart on B.Cu, slightly under the "2 × width" rule. Both are slow signals; accepted.
- No crystal or clock source on this board (the module's 32 MHz crystal is inside its shield). SCK has a solid reference plane and 0.8 mm to its neighbour.

### 7.4 Thermal [Measured / Assumed]

- Heat in the module while transmitting: 462 mW (587 mW in minus 126 mW radiated).
- One 0.3 mm via (18 µm plating [Assumed]): 35 K/W from top copper to In1. The 10 module GND pins together: 3.5 K/W.
- Result: about 1.6 °C rise for continuous transmit. Enough.

### 7.5 3.3 V supply trace [Measured / Assumed]

| Path | Length | Resistance | Inductance |
|---|---|---|---|
| J1 → R31 (FEM) | 46.9 mm | 38.5 mΩ | 11.3 nH |
| J1 → R30 (VBAT) | 25.1 mm | 20.5 mΩ | 6.0 nH |
| J1 → R32 (VDDIO) | 17.0 mm | 13.9 mΩ | 4.1 nH |

- Drop: 4.6 mV at R31 with 120 mA; 1.5 mV at R30.
- FEM burst droop about 5 mV, assuming C5 gives about 7 µF after DC-bias derating [Assumed].
- Current capacity (IPC-2221, outer layer, 1 oz): 1.65 A for a 10 °C rise. That is 3.3 × the 0.5 A that Quectel asks the supply to deliver. The module's real peak is 178 mA.

### 7.6 Manufacturability [Measured]

- Track widths 0.2–0.6 mm.
- Vias 0.6 / 0.3 mm only, ring 0.15 mm.
- J1 holes 1.0 mm in 1.7 mm pads (ring 0.35 mm). Mounting holes 2.2 mm NPTH.
- Smallest hole-to-hole gap 0.371 mm. Smallest copper-to-edge 0.700 mm. Smallest pad: R15, 0.64 × 0.54 mm.
- **Everything is in JLC's standard (cheapest) tier.** Some vias sit in or touch passive pads: C8 (both pads), C7, C5, R6, R7, R8, R10, R26, R11, R12, R16, R13, R27, R28, R29. Leave them unfilled and uncapped; JLC fills and caps for free only on 6+ layer boards, and these are hand-soldered.

---

## 8. Known deviations, accepted on purpose

Do not "fix" these without discussing them with the owner first.

1. **3 mm keep-out around the module [Datasheet]: not met.** Several 0603 parts sit 1–2.5 mm from it. Why accepted: the space is needed, and the 3 mm rule is for soldering and rework convenience. Hot-air rework of the module will be harder.
2. **No TVS on the three supply pins** (the guide recommends one). Why accepted: the rail is regulated and switched on the main board. Optional item HL-11.
3. **R5 (MISO 22 Ω) sits near J1, not near the module's MISO pin 25,** which is the driver. Harmless at modest SPI clocks; see HL-12.
4. **BUSY/INT spacing 0.475 mm** (section 7.3).
5. **JTAG test pad pitch is 2.25 mm, not 2.54 mm.** Fine for wires, probe hooks and spring pins; see HL-9.
6. **FGH100MABMD is sold as the US/FCC version (902–928 MHz).** Owner to confirm permission for use in Georgia (HL-3).

---

## 9. Work list for the AI

| ID | Level | Task |
|---|---|---|
| HL-1 | BLOCKER | Re-map main v3 J6 to the J1 pinout (section 4.3). Route, DRC/ERC, pad-by-pad proof. |
| HL-2 | MUST | When the design is final: in KiCad, Fill All Zones, Save, then regenerate everything in `fab/`: Gerbers + drill (JLC format), BOM with LCSC numbers, placement file (bottom-side rotations checked), schematic PDF, layer PDF, STEP. The current `fab/` is from 17 Dec 2026. Exports plot the **saved** zone fills, so refill and save first. |
| HL-3 | MUST (owner) | Confirm that the FGH100MABMD frequency band is permitted under the team's licence. No board change. |
| HL-4 | SHOULD | Set the board stackup in Board Setup to JLC04161H-7628 values (0.2 mm prepreg, 17.5 µm inner copper, 1.065 mm core). Keeps KiCad's stackup table and calculator consistent. Then re-run DRC. |
| HL-5 | SHOULD | Clean up net classes: delete the main-board leftovers (LTE_PWR, USB_90R, the +12 V/+5 V/VBUS patterns). Add a class for HALOW_VBAT, HALOW_VFEM, HALOW_VDDIO, +3V3_HALOW (0.5 mm), and an RF class for HALOW_RF and HALOW_ANT (0.30 mm). Check that DRC still passes. |
| HL-6 | SHOULD | Delete the duplicate F.Cu segment on HALOW_ANT from (135.15, 130.01) to (135.15, 133.82). It lies on top of the split segments that do the same job. Re-check the RF path is still continuous. |
| HL-7 | SHOULD | ERC warning: the FGH100M symbol in the schematic differs from `lib/Capsule.kicad_sym`. Compare the two pin by pin against the Quectel pin table. Keep whichever is correct and make them match. Never accept "update from library" blindly. |
| HL-8 | SHOULD | Silkscreen: make sure the board shows its name, revision and date, and "FITS MAIN v3 ONLY" (older breakouts with a different pinout exist). Mark J1 pin 1 on both sides. Text ≥ 0.8 mm. |
| HL-9 | NICE | Only if the owner wants a pin header on the JTAG pads: respace TP1–TP5 to 2.54 mm and re-route the fan-out and pull-downs. |
| HL-10 | NICE | Add a GND test pad beside TP1–TP5 so a JTAG adapter or scope probe has a ground point. |
| HL-11 | NICE | Optional low-capacitance TVS from +3V3_HALOW to GND near J1, if it fits without breaking any rule. |
| HL-12 | NICE | Move R5 to within about 3 mm of module pin 25, if space allows without long detours. Only matters if SPI runs near its 50 MHz limit. |
| HL-13 | NICE | Where space allows, widen the BUSY–INT gap on B.Cu to ≥ 0.6 mm. |

### Do not

- Move J1, H1, H2 or the outline, or change the J1 pinout.
- Change the RF line width, gap or layer, or put a via or any other trace in it, without recalculating Z0 for the stackup and showing the numbers.
- Put tracks on In1 or In2, or split either plane.
- Give the module GND pads thermal relief spokes.
- Remove the GPIO, JTAG, BUSY, RESET_N or WAKE pull resistors, or put R11/R12 back to 10 k.
- Remove the 0 Ω rail links, or join the rails back into one net.
- Add a regulator or an enable line to this board; the main board switches the rail.
- Use passives smaller than 0603 outside the RF path.
- Fit C12, C13 or D1 without a VNA measurement.

---

## 10. Acceptance checks

| # | Check | Pass condition |
|---|---|---|
| 10.1 | ERC and DRC with zones refilled and schematic parity on | 0 errors. Warnings explained (the 4 no-connect parity warnings and the symbol-version warning are known). No new exclusions. |
| 10.2 | Module pin map | All 40 pins on the nets of section 5, checked against the Quectel pin table. |
| 10.3 | Header contract | Table of every J1 pad position and net against the main v3 J6 pad at the same place: 100 % match. |
| 10.4 | Mechanical | H1/H2 land on main v3 holes; no tall main-board part under the breakout (3D view). |
| 10.5 | RF | Z0 calculation for the exact ordered stackup: 50 Ω ± 10 %. Solid GND pads beside pin 40; GND vias along the line; nothing else routed under it. |
| 10.6 | Planes | In1 and In2 each one unbroken GND polygon, no tracks. |
| 10.7 | Return paths | Every signal via has a GND via within about 1.5 mm. |
| 10.8 | Decoupling | 100 nF caps within 3 mm of their pins (section 7.2 or better). |
| 10.9 | JLC tier | Drill ≥ 0.3 mm, ring ≥ 0.15 mm, track/space ≥ 0.127 mm, copper to edge ≥ 0.3 mm. |
| 10.10 | BOM | Every fitted part has MPN and LCSC number. Stock checked, with the date noted. |
| 10.11 | Fab outputs | Regenerated from the final saved board with zones filled. Gerber viewer screenshot of each layer looked at. |

---

## 11. What to return

1. The changed folder (zipped).
2. A table with every ID from section 9 (HL-1 to HL-13): done / done differently / not done / open, what changed, and why.
3. ERC and DRC reports with date and KiCad version.
4. Any recalculation (RF Z0, decoupling distances, header table) with method and inputs.
5. A list of every assumption and every value you could not confirm in a manufacturer document.

---

## 12. Firmware and bring-up notes

These are not layout tasks, but they explain why the hardware is the way it is. Keep them in the schematic notes.

1. **Power-up order:** HALOW_EN high → wait for the rail (about 1.6 ms with CT = 1 nF) → WAKE high → RESET_N high → wait → enter SPI mode. The exact SPI-mode entry and the timings must come from Quectel or the Morse Micro SDK; the guide says to consult technical support [Verify].
2. **Power-down (back-powering):** before HALOW_EN goes low, drive CS, MOSI, SCK, RESET_N and WAKE low, or set them to analog input. Otherwise the MCU feeds the unpowered module through its input protection diodes, and through the pull-ups to VDDIO (R6, R8, R10). If this ever proves a problem, the hardware fix is a buffer with power-off protection (for example 74LVC1G125 / 74LVC125A, "Ioff" feature) on the main board.
3. **INT must be level-triggered** [Datasheet]. STM32 EXTI interrupts are edge-only, so firmware takes the edge interrupt and then keeps servicing while the pin stays active.
4. SPI mode 0 (clock idles low), full duplex, DMA. Up to 50 MHz [Datasheet].
5. Never transmit without an antenna connected.
6. **Bench order:**
   1. Visual check.
   2. Resistance from +3V3_HALOW and each rail to GND.
   3. Plug in with the rail off.
   4. Switch the rail on with a current-limited supply on the main board.
   5. Measure each rail through its 0 Ω link position.

---

## 13. Assembly notes [Datasheet where marked]

1. Bottom side first: C4–C9 (except C10, C11), R5–R8, R11, R12, R16, R13, R27–R29, R17–R22, C6, C5.
2. Then the top side: passives first, RF parts, J2.
3. The module last.
4. J1 (through-hole) by soldering iron at the end.
5. **Module limits [Datasheet]:**
   - One reflow only. Peak 235–246 °C; 246 °C is the absolute maximum.
   - Stencil 0.15–0.18 mm.
   - MSL 3: solder within 168 hours of opening the vacuum bag. If exceeded, bake 8 h at 120 ± 5 °C and solder within 24 h.
6. The parts listed in 7.6 have vias in or touching their pads. Solder can wick into a via and starve the joint, so add a little extra solder and inspect those joints.

---

## 14. Folder map

| Path | What it is |
|---|---|
| `capsule_halow_v2.kicad_pro / .kicad_sch / .kicad_pcb` | The design. |
| `capsule_halow_v2.kicad_dru` | JLC custom rules. |
| `fp-lib-table`, `sym-lib-table` | Point to `../lib/` (shared Capsule library). |
| `fab/` | Fabrication outputs, **stale** (17 Dec 2026). |
| `capsule_halow_v2-drc.json`, `-erc.json`, `-drc_on_PC.json`, `_drc_violations.json` | Old reports; ignore and re-run. |
| `_pre_0603_backup/`, `_layout_backups/`, `capsule_halow_v2-backups/`, `.mcp-backups/`, `_edit_check/` | Backups and scratch from earlier edits. Not design inputs. |
| `../main_v3/` | Main board (HL-1). |
| `../docs/` | Review report and design-rule notes for the whole v3 set, dated 17 Dec 2026, **older than this brief.** Where they disagree, this brief wins for the HaLow board. |

---

## 15. Not verified, or assumed

- SPI-mode entry sequence and timing (Quectel / Morse Micro SDK).
- Antenna match values (need VNA with the real antenna and pigtail).
- Main v3 standoff hole positions under H1/H2, and the real stack height.
- Band permission for FGH100MABMD in Georgia.
- C5 effective capacitance under DC bias (about 7 µF assumed) and 18 µm via plating, used in 7.4 and 7.5.
- STM32 port names in 4.1 (pin numbers are measured; port names are from an older brief).
- Part stock and prices were not re-checked for this brief.
