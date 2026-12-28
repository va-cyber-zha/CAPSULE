# Capsule HW v3 — design rules, stack-up and critical points, board by board

One file, as requested: what rule was used, why, and what you must not break if you edit a board.
All four boards and the panel share one stack-up and one set of fabrication limits so that they can be ordered together.

## 1. Common to every board

### 1.1 Stack-up: JLCPCB JLC04161H-7628, 4 layers, 1.6 mm, ENIG

| Layer | Copper | Use | Dielectric below |
|---|---|---|---|
| L1 `F.Cu` | 35 µm | parts, converters, RF lines, short signals | 7628 prepreg **0.2104 mm**, εr ≈ 4.4 |
| L2 `In1.Cu` | 15 µm | **solid GND plane, no tracks** | core 1.065 mm |
| L3 `In2.Cu` | 15 µm | supply plane: +3V3 (main), +3V3_HALOW, VBAT_LTE with GND (LTE). **LoRa v2.1 (21 Dec): solid GND** | 7628 prepreg 0.2104 mm |
| L4 `B.Cu` | 35 µm | slow signals, ground pour | — |

Why this stack-up: it is JLC's standard, no-surcharge 4-layer build, and the thin 0.21 mm prepreg puts the ground plane close under L1. That gives a 50 Ω microstrip at a practical 0.35 mm width and keeps every signal's return current directly underneath it.

Why ENIG: flat pads for the three LGA/LCC radio modules and the 0.5 mm-pitch MCU, and it stays solderable if hand assembly takes several sessions.

### 1.2 Fabrication limits (JLC standard 4-layer, no surcharge)

| Rule | Value used | No-surcharge limit from the brief | Where the minimum occurs |
|---|---|---|---|
| Track width | 0.15 mm general, 0.13 mm in the MCU fan-out | 0.127 mm | 111 mm of 0.13 mm track at U1 |
| Clearance | 0.13 mm (default class), 0.20 mm to supply nets | 0.127 mm | MCU fan-out |
| Via | 0.30 mm drill / 0.60 mm pad, annular ring 0.15 mm | 0.3 mm drill, 0.15 mm ring | everywhere; HaLow keeps three 0.5/0.8 vias |
| Copper to board edge | 0.30 mm | 0.30 mm | — |
| Hole to hole | 0.25 mm | — | — |
| Silk text | 0.8 mm high, 0.15 mm line | — | — |

Why not tighter: 0.3 mm drills avoid the small-via surcharge and are robust; 0.13 mm clearance is needed only where a track passes a via between two MCU pins.

### 1.3 Rules that apply on every board

1. **L2 stays one unbroken ground polygon.** Never route on it. Every layer change of a fast signal has a ground via nearby. (Main board: one island, 0 tracks, measured.)
2. **Supplies are tracks or pours on L1/L4 plus the L3 plane; decoupling capacitors get their own via to L2.**
3. **Antenna paths are 50 Ω.** See each board. Do not put vias, test pads or silk on an RF line; do not move the ground vias that fence it.
4. **Header on the breakout bottom, socket on the main top, pin 1 to pin 1.** The pin-out in section 5.1 of the brief is the contract. `docs/header_contract.csv` proves it pad by pad.
5. **Hand assembly:** all parts on the top side except the breakout headers. Passives 0603 or larger on the main board. Solder the modules first (hot air or hot plate), then small parts, then connectors.

---

## 2. Main board v3 (100 x 100 mm)

### 2.1 Floor plan and why
- **Top-left 53 x 47 mm: power.** Battery in at the edge, then fuse → reverse-polarity diode → TVS + 100 µF → 0 Ω link → the two 12 V converters side by side. Keeps the noisy, high-current loop in one corner, far from the crystal and the sensor, and never under a breakout.
- **Right half: MCU under the LoRa breakout**, between sockets J6 (HaLow, top) and J5 (LoRa, below it). The MCU is turned 90° compared with v2 so that the HaLow pins face J6, the LoRa pins face J5 and the microphone pins face J4. This is what made a two-signal-layer routing possible.
- **Left: socket J7 for LTE** next to the LTE converter, so the 2 A path is short.
- **Bottom edge: SWD, RESET, BOOT, mic header, GNSS connector** — all reachable with the three breakouts fitted.
- **Right edge: SHT40 on its own island** between two routed slots, no copper pour, no vias: the board cannot heat it and air can reach it.

### 2.2 Net classes
| Class | Nets | Track | Clearance | Why |
|---|---|---|---|---|
| Power | +12V, battery input, switch nodes, +5V, VBAT_LTE, +3V3_BUCK, VBUS | 0.8 mm nominal, 1.0–1.5 mm used | 0.20 mm | current and a little extra spacing to the 12 V nets |
| USB | USB D+/D- | 0.20 mm | 0.13 mm | full-speed only |
| Default | everything else | 0.15 mm | 0.13 mm | |

### 2.3 Critical points — do not disturb
| Item | What is there | Why it matters |
|---|---|---|
| Converters U2, U3 (TPS54302) | Input capacitor 0.6 mm from VIN and GND pins; switch node on L1 only, no vias, 3.0 mm from pin to inductor pad; 3 ground vias within 2 mm of the GND pin; FB resistors beside the IC, away from the inductor | The switch node jumps 0–12 V at 400 kHz. A long or via-laden node radiates into the radios |
| TVS D2 (24.4 V clamp) vs 30 V converters | — | The old 19 V parts could die before the TVS clamped |
| EN divider 510 k / 100 k | Start 7.15 V, stop 5.93 V | Keeps EN under 5.5 V and gives a low-battery cut-off; re-size it for your battery |
| 0 Ω links JP1–JP5 | In series with +12V, VBAT_LTE, +3V3, +3V3_LORA, +3V3_HALOW; feedback is taken **before** each link | Lift a link to insert an ammeter without upsetting regulation |
| LTE rail | 3.78 V, 44 µF at the converter, bulk on the breakout | Marginal in the worst case — read section 5.4 of the review report |
| Load switches U6–U8 | CT = 1 nF, QOD tied to VOUT | Soft turn-on (about 0.12 A instead of about 3 A) and a clean discharge when a radio is switched off |
| Crystal Y1 | 2.4 mm from pins 3/4, L1 only, no vias, routing keep-out, 2 x 8.2 pF | A 32 kHz oscillator runs on nanoamps. Firmware must set LSE drive to medium-high |
| MCU SMPS (L4, C33, C34) | Beside pins 28–31; VDD11 link under the chip on L1 | Small loop for the core supply |
| MCU fan-out | Four staggered via rows (two inside, two outside the pad ring), 0.13 mm necks, bottom-layer escape lanes | Leaves gaps in the L2 plane wide enough that it is not cut. Do not add vias between the rows |
| SHT40 island | Slots above and below, four 0.2 mm tracks, tracks join the sensor pads from outside the body | Self-heating becomes a position error |
| USB-C pads | D+ pads joined on the connector side, D- pads on the board side | The two pairs interleave on the connector |
| Ground stitching | 339 ground vias, 5 mm grid plus one beside converter and capacitor ground pads | Return path for layer changes |

### 2.4 Known compromises
Switch-node width 0.9 mm instead of 1.5 mm; C12 3.0 mm from the GND pin of U4; USB not routed as a pair; MCU 100 nF capacitors 2.5–3 mm from their pins; 15 harmless fan-out leftovers flagged by DRC as warnings.

---

## 3. LoRa breakout v2.1 (36 x 30 mm, Ra-01SH) — re-laid out 21 Dec 2026

Full write-up: `lora_v2/REVISION_2026-12-21.md`. The header pin-out, the outline and the two M2 holes did not change, so main v3 needs no change.

- **Circuit:** module, 100 nF (C2) straight across pin 3 (3.3 V) and pin 2 (GND), 10 µF (C1) and the 47 µF footprint (C3, not fitted) at the header, 100 k pull-up on NSS (R1), 33 Ω on MISO at the module (R2), header. Test pads on DIO2 (high while transmitting) and DIO3.
- **Removed:** R3, R4 (0 Ω to header pins 15/16) and the TXEN/RXEN test pads. In the module, TXEN is the same node as DIO2 and RXEN goes to an unfitted resistor (Ai-Thinker spec V1.1 page 12). Driving TXEN could only fight DIO2. Pins 5, 11 of the module and 15, 16 of the header are no-connect.
- **Module turned 180°:** the SPI pins (SCK, MISO, MOSI, NSS, BUSY) now face the header. Pin 1 (ANT, the silk triangle) is at the top-right corner.
- **Layers:** L2 and L3 are both solid GND (the HaLow method). The 3.3 V feed is a 0.5 mm track on L4 plus short 0.3–0.4 mm tracks on L1.
- **Antenna (50 Ω):** the antenna connects to the **IPEX socket on the module**. Pad 1 (ANT) has no copper and a keep-out on all four layers.
- **Rules:** 0.2 mm signals with 0.2 mm clearance, 0.4–0.5 mm supply, 0.6/0.3 mm vias, at most one layer change per signal, a GND via within about 1 mm of every SPI layer change, 56 stitching vias, no tracks or vias under the module.
- **Critical:** keep copper away from pad 1; never transmit without an antenna; firmware: `SetDio2AsRfSwitchCtrl` on, no TCXO, DC-DC regulator mode (the 15 µH inductor is inside the module; LDO also works).

## 4. HaLow breakout v2 (44 x 38 mm, FGH100MABMD)

- **Starting point:** a copy of V0.0.3. The RF section was **not touched**.
- **What changed:** header pins 1, 2 = +3V3, 3, 4 = GND, 5 NC (the old board would have shorted the supply); regulator removed; pull-downs added on BUSY, GPIO1–9 and JTAG; DATA2 pull-up 47 k.
- **Antenna (50 Ω):** coplanar line with ground on both sides, 0.30 mm wide, 0.20 mm gap, about 14 mm, over solid L2, ground vias along both sides, pi network (0 Ω fitted, shunts open), U.FL. Estimated impedance about 52 Ω. This geometry was reviewed earlier and kept.
- **Supply:** module needs 3.0–3.6 V and 0.5 A; 1 µF + 100 nF at each supply pin, 2 x 10 µF + 47 µF bulk.
- **Critical:** **one reflow only, peak 246 °C** (printed on the board). Keep 3 mm between the module and other parts. The module stays in reset (10 k pull-down) until the MCU releases it.

## 5. LTE breakout v2 (50 x 52 mm with an 8 x 8 mm corner notch, A7672E)

- **Supply:** VBAT_LTE 3.4–4.2 V, 2 A bursts. Pours on L1 and L3 from the header to pins 55–57; 330 µF polymer + 3 x 22 µF + 1 µF, 100 nF, 33 pF, 10 pF with the smallest closest to the pins; TVS with 5 V stand-off.
- **Antenna (50 Ω):** microstrip **0.35 mm** on L1 over L2 (calculated 51 Ω), **7.5 mm** long (limit 20 mm), no vias, ground pour kept 0.57 mm away on both sides so the line stays a microstrip, ground-via fence, pi network, ESD footprint, U.FL. GNSS and Bluetooth antenna pads are left open with no copper.
- **Logic:** all module pins are 1.8 V. Two TXS0104E translate to 3.3 V, supplied from the module's own 1.8 V output (50 mA max).
- **PWRKEY / RESET:** NPN open-collector drivers, 47 k base pull-downs, no capacitors — the modem cannot start by accident.
- **SIM:** 22 Ω series, ESD array at the holder, holder at the board edge.
- **Footprint:** outer pads centred at ±12.0 mm, confirmed against SIMCom Hardware Design V1.04.
- **Critical:** every ground pad has its own via to L2 and there is a via array under the module for heat. USB_BOOT must not be low at power-up — it is only on the debug header.

## 6. Panel (96 x 92 mm)

HaLow and LoRa in the top row, LTE below, 5 mm rails left and right, 2 mm routed slots, 3 mm tabs with 0.5 mm mouse-bite holes at least 3.7 mm from any pad, three tooling holes and three fiducials on the rails. Same stack-up as above. JLC bills it as three designs in one panel.

## 7. Ordering settings (when you decide to order — nothing has been ordered)

4 layers · 1.6 mm · stack-up **JLC04161H-7628** · ENIG · outer copper 1 oz, inner 0.5 oz · via covering: tented · min hole 0.3 mm · no impedance-control option needed · remove order number: your choice · panel: "Panel by Customer", different designs: 3.
