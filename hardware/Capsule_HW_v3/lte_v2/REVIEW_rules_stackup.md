# Capsule LTE v2.1 (A7672E): schematic recheck, board rules, stackup

Reviewed 28 Dec 2026, on the files saved 28 Dec 2026 14:21 (Tbilisi time) in `hardware/Capsule_HW_v3/lte_v2`.

**Labels:**
- **BLOCKER**: the hardware won't work.
- **MUST**: fix before ordering.
- **SHOULD**: a clear improvement.
- **NICE**: polish.
- **[Verify]**: not confirmed yet.

## 1. Summary

- **Schematic: correct against the SIMCom A7672X Hardware Design V1.04.**
  - ERC: 0 errors / 0 warnings.
  - The pin numbers and the footprint pads match SIMCom Fig. 2 and Fig. 4.
- **One BLOCKER is on the main board, not here.** Main v3 socket J7 still has the old order on pins 11/12/15/16, so the UART would not work.
- **Board: the re-layout from the 21 Dec plan has not been done yet.**
  - All 131 DRC items come from that, from 2 unplaced test points, or from silkscreen size.
  - Two items are new findings for the re-layout: USB width (90 Ω) and solder paste under the module.
- **Stackup: keep JLC04161H-7628.** Reasons in section 4.
- **Rules: set** (section 5). A backup of the three files is in `.mcp-backups/*.20261228-pre-rules`.

## 2. Findings

| # | Label | What | Why it matters | Fix |
|---|---|---|---|---|
| 1 | BLOCKER (main v3) | Main J7 still has pin 11 LTE_TXD, 12 LTE_RXD, 15 LTE_DTR, 16 LTE_RI. LTE J1 now has 11 RI, 12 DTR, 15 TXD, 16 RXD. | The MCU's UART RX would listen to RI, and its UART TX would drive DTR. The module's TXD would meet the MCU's DTR output, so two outputs fight. No AT commands would get through. | In `main_v3`, swap the labels on J7 pins 11↔15 and 12↔16. Update `docs/header_contract.csv`. |
| 2 | MUST | The board is not synced after the J1 pin 15/16 swap. DRC parity says pad 15 is RXD but the schematic says TXD. Old tracks are still there: removed LED nets `LTE_LED_A/K`, `LTE_NET_B`, and the old translator lanes. | They cause 23 shorts, 23 solder-mask bridges and 20 unconnected items. | F8 (Update PCB from Schematic), delete the old tracks, re-route as the 21 Dec plan says. |
| 3 | MUST | TP4 and TP5 sit at (0, 0), outside the board. | They are new parts that were never placed. | Place them: TP4 on the 1V8 track near pin 15, TP5 at (141.4, 107.2). |
| 4 | MUST | L3 (`In2`) still has a VBAT_LTE pour (y 100.5 to 112.4). | Both inner layers are meant to be solid GND. A power pour on L3 cuts the return path of every B.Cu signal above it. | Delete that zone. The new rule "L2/L3: GND only" flags it. |
| 5 | MUST | 59 VBAT_LTE track pieces are 0.8 mm wide. | 0.8 mm is only just enough for heating. 2 A for 30 mm drops 37 mV at 0.8 mm and 10 mV at 3 mm. SIMCom asks for ≥ 3 mm, mainly for low inductance during the 2 A bursts. | Use the pours from the plan. Any neck ≥ 1.0 mm. |
| 6 | MUST (new) | USB DP/DM are 0.2 mm wide with a 0.15 mm gap, about 103 Ω differential. | SIMCom asks for 90 Ω ±10 %. | Route as a pair, 0.27 mm wide with a 0.15 mm gap (about 90 Ω), over solid GND. |
| 7 | MUST (new) | The 20 centre GND pads of the A7672E (2.1 × 2.1 mm) get 100 % solder paste. SIMCom Fig. 5 prints only about 58 % (4 windows of 0.8 mm). | Too much solder under a flat (LGA) module lifts it, which opens the edge joints or bridges the small LGA pads. | Footprint: paste margin −0.25 mm on pads 69–88. That gives a 1.6 × 1.6 mm opening, the same 2.56 mm² as SIMCom's four windows. Then update the footprint on the board. Order a 0.12 mm stencil (SIMCom: ≥ 0.12 and < 0.15 mm). |
| 8 | SHOULD | D3 (RF ESD diode) is not fitted (DNP). | The capsule is airdropped with an external whip on a pigtail, and static enters through the antenna. SIMCom suggests a bidirectional ESD diode on the RF line (PESD0402-03, CE0201S05G01R). | Pick an LCSC part under about 0.3 pF and fit it. |
| 9 | SHOULD | The USB nets are called `LTE_USB_DP`/`LTE_USB_DM`. | KiCad only recognises a differential pair (two lines routed together) when the names end in `_P/_N` or `+/-`. Without that, the pair router and the pair-gap check don't work. | Rename to `LTE_USB_D_P` / `LTE_USB_D_N`, then change the two USB_90R net-class patterns to match. |
| 10 | SHOULD [Verify] | STATUS when the module is off. | U4 gets its power from the module's own 1.8 V, so it goes high-impedance when the module is off. Its output then floats, or reads high if the internal 10 kΩ pull-up stays active. SIMCom also says STATUS stays low while USB is connected. | MCU: enable the pull-down on the STATUS pin. On main v3, STATUS reaches PC2 only if R78 is fitted. Check on the bench what it reads with the module off. |
| 11 | NICE | No ESD on J3 (VBUS/DP/DM). | J3 is a bench debug header only. | Optional: an ESD diode under 1 pF near J3 (SIMCom: ESD73011N, WS05DUCFM). |
| 12 | NICE | U3/U4 footprints differ from the KiCad library copy. | Usually a local edit. | Check them, then update from the library or keep the local copy. |
| 13 | NICE | 37 silkscreen texts are 0.8–0.9 mm high. JLC lists 1.0 mm as its minimum. | They may print blurry. | Enlarge where there is room; otherwise accept the warning. |
| 14 | NICE | C8 (1 µF), C9 (100 nF) and C17 (33 pF) are 0402. | Your hand-assembly rule is 0603 where possible. | 0603 is fine for these three. Keep 0402 for the RF parts and the 33 pF / 10 pF at the VBAT pins. |

### Checked and correct

- **Module pins.**
  - Every used A7672E pin matches SIMCom Table 3.
  - Unused pins are left open, as the datasheet allows ("if unused, keep it open").
- **Footprint.**
  - The 124 pad positions and sizes match Fig. 2 and Fig. 4: edge pads 0.6 × 2.0 mm centred on the body edge, centre pads 2.1 mm on a 3.8 mm grid, LGA pads 0.9 × 1.1 mm at 1.4 mm pitch.
  - The two SIMCom forbidden areas are keep-outs at the right places (2.2 × 2.6 mm near pin 1, and 2.2 × 2.2 mm at +2.5 / +3.1 mm).
- **VBAT.**
  - Bulk capacitance: 330 µF polymer (SIMCom: ≥ 300 µF when the supply gives 2 A).
  - 3 × 22 µF plus 1 µF, 100 nF, 33 pF and 10 pF.
  - TVS SMF5.0A: 5 V stand-off, as SIMCom Table 9 asks. [Verify] its clamping voltage stays ≤ 10 V in the Littelfuse datasheet.
- **PWRKEY / RESET.** NPN open-collector drivers (4.7 kΩ base, 47 kΩ pull-down), with no capacitor above 100 nF on those pins.
- **Level shifters.**
  - Both TXS0104E: VCCA = module 1.8 V, VCCB = 3.3 V (VCCA ≤ VCCB). OE is tied to VCCA.
  - Every lane maps correctly (U3: RTS, CTS, RI, DTR; U4: STATUS, RXD, TXD).
- **SIM.** 22 Ω in series on RST/CLK/DATA, 100 nF + 33 pF on VDD, SRV05-4 at the holder. The holder contacts follow ISO 7816 (C1 VDD, C2 RST, C3 CLK, C5 GND, C7 I/O).
- **RF.** Pin 60 → R14 0 Ω → U.FL, with C18/C19 left empty for a π match. The path is about 7 mm long (SIMCom: ≤ 20 mm).
- **Test points.** SIMCom asks for USB_BOOT, VDD_1V8 and LOG_TX plus USB. These are on J3, TP4 and TP1.

### Firmware notes (from the datasheet)

- PWRKEY: low ≥ 50 ms to switch on, low ≥ 2.5 s to switch off. Wait ≥ 2 s between off and on.
- Never pull PWRKEY and RESET low at the same time.
- Main J7 pins 13/14 (RTS/CTS) are not connected on the main board, so keep flow control off (`AT+IFC=0,0`).
- Never fit the USB_BOOT jumper (J3 pins 5–6) during a normal start.
- Sleep needs USB disconnected.

## 3. DRC today

DRC was run through the KiCad MCP with zones refilled and the schematic check (parity) on. It found 131 items:

| Items | Cause |
|---|---|
| 23 shorts, 23 mask bridges, 20 unconnected, 9 dangling tracks, 15 parity | Re-layout not done yet (findings 2–3) |
| 1 courtyard overlap | TP4/TP5 at (0, 0) |
| 2 library mismatches | U3/U4 (finding 12) |
| 37 silkscreen text height | Finding 13 |
| 1 footprint filter | J2 nano-SIM footprint name (harmless) |

**Limitation.** The MCP's DRC applies only the board-setup rules, not the custom rules file `.kicad_dru`. I tested this with a one-rule file, and that rule did not fire either. The file did pass the MCP's syntax check. Run DRC once in KiCad itself (Inspect → Design Rules Checker; Board Setup → Custom Rules → "Check rule syntax"). On the current, un-reworked board, expect these extra custom-rule hits:
- 59 VBAT pieces narrower than 1.0 mm
- 31 USB pieces not 0.27 mm
- the In2 VBAT pour
- 4 non-GND vias and 8 non-GND track ends under the module (LOG_RX, STATUS_1V8, NETLIGHT, RI_1V8)

The re-layout plan removes all of them.

## 4. Stackup: which JLCPCB one

**Choose JLC04161H-7628** (4 layers, 1.6 mm, 1 oz outer / 0.5 oz inner).

The **stackup** is the order and thickness of the copper and insulating layers. The **prepreg** is the thin glass-fibre layer between L1 and L2. Its thickness *h* and its εr (how strongly it slows the signal) decide how wide a track must be for a given impedance.

| JLC 1.6 mm stackup | Prepreg L1–L2 | εr | 50 Ω track width | 90 Ω USB pair (0.15 mm gap) |
|---|---|---|---|---|
| **JLC04161H-7628** | 0.2104 mm | 4.4 | 0.37 mm (0.35 mm → 51.7 Ω) | 0.27 mm |
| JLC04161H-3313 | 0.0994 mm | 4.1 | 0.175 mm | 0.17 mm |
| JLC04161H-2116 | 0.1164 mm | 4.16 | 0.21 mm | 0.19 mm |
| JLC04161H-1080 | 0.0764 mm | 3.91 | 0.14 mm | 0.14 mm |

These widths are closed-form estimates (Hammerstad–Jensen microstrip, IPC-2141 coupling) without solder mask. Solder mask lowers the impedance by about 1–2 Ω, so 0.35 mm is about 50–52 Ω. Confirm with JLC's impedance calculator if you want certainty.

**Why 7628:**
1. **The panel.** HaLow, LoRa and LTE go on one panel, and one panel has one stackup. HaLow and LoRa are already 7628.
2. **The RF pads are wide.** The module's RF pad is 0.6 mm and the U.FL centre pad is about 1 mm. A 0.35 mm line is close to those widths, so the steps in impedance are small. On 3313 the line would be 0.175 mm, and each pad would be a large capacitive bump unless you cut the L2 ground out under it.
3. **The line is short.** The RF path is 7 mm, which is 0.11 of a wavelength at 2.69 GHz (the top of band 7). Even at 51.7 Ω the reflection is very small: return loss 33 dB at 2.69 GHz and 42 dB at 880 MHz. A thinner prepreg buys nothing here.
4. **It is JLC's default 4-layer stackup**, and the board file already uses its numbers. I only changed the core εr from 4.6 to 4.43, the value of the core JLC uses (Nan Ya NP-155F). It does not affect outer-layer tracks.

A thinner prepreg would help with very fast edges or dense routing (tighter coupling, less crosstalk). This board's fastest signals are USB 2.0 debug and a 5 MHz SIM clock, so you don't need it.

**Order settings:** 4 layers · 1.6 mm · FR-4 · stackup JLC04161H-7628 · outer 1 oz / inner 0.5 oz · ENIG (required for the LGA module) · tented vias · min hole 0.3 mm · no impedance control needed · stencil 0.12 mm.

If you ever do order impedance control: the community stackup files note that JLC's impedance numbers assume the FR-4 TG155 material.

## 5. Rules now set (each with its reason)

### `capsule_lte_v2.kicad_dru` (custom rules)

**JLC limits** (from JLC's capabilities page, kept slightly above JLC's minimum):
- min drill 0.3 mm (smaller holes cost extra)
- annular ring ≥ 0.15 mm (the copper ring around a hole)
- hole to hole ≥ 0.25 mm
- hole edge to other copper ≥ 0.25 mm
- copper to board edge ≥ 0.3 mm
- silkscreen text ≥ 1.0 mm high, 0.15 mm line

**L2/L3 are GND only.** No tracks or pours of any other net on the inner layers. Why: every L1 track returns its current in L2, and every L4 track in L3, 0.21 mm away. A cut in that plane makes the loop bigger, and a bigger loop means more noise.

**RF rules:**
- tracks 0.33–0.37 mm (target 0.35, about 50 Ω)
- no vias (a via adds inductance at 0.7–2.7 GHz)
- no RF tracks on B.Cu
- each RF net ≤ 20 mm (SIMCom section 4.7)

**VBAT_LTE:** track necks ≥ 1.0 mm. Use pours of ≥ 3 mm where you can (2 A bursts).

**USB:**
- tracks 0.25–0.29 mm (target 0.27 mm: 90 Ω with a 0.15 mm gap)
- other tracks ≥ 0.3 mm from the pair (less crosstalk)

**Under the A7672E (L1):** only GND tracks and vias, using the new rule area `A7672E_UNDER` (21.8 × 21.8 mm inside the edge pads). Why: the module's underside has bare pads and test points, and only solder mask separates them from top-layer copper. Signals leave the edge pads outwards. If you ever must put one signal via under the module, you can relax this rule. The project's LoRa board uses the stricter rule.

### Net classes (`.kicad_pro`)

| Class | Track | Clearance | Via | Nets |
|---|---|---|---|---|
| Default | 0.2 | 0.15 | 0.6/0.3 | everything else (pair default now 0.27/0.15) |
| RF | 0.35 | 0.35 | none (blocked) | /LTE_RF, /LTE_ANT |
| VBAT | 1.0 | 0.2 | 0.8/0.4 | VBAT_LTE |
| USB_90R (new) | 0.27 | 0.15 | 0.6/0.3 | /LTE_USB_DP, /LTE_USB_DM (pair 0.27/0.15) |
| PWR (new) | 0.3 | 0.15 | 0.6/0.3 | +3V3, /LTE_1V8, /SIM_VDD, /LTE_VBUS |

### Board setup changes

- minimum via 0.5 → 0.6 mm (the old value contradicted the 0.15 mm ring rule)
- hole clearance 0.19 → 0.25 mm
- silkscreen minimum 0.8 → 1.0 mm, and new text defaults to 1.0 / 0.15 mm
- preset track widths now include 0.27, 0.35 and 3.0 mm
- layer `In2.Sig_PWR` renamed to `In2.GND`, and its type changed to *power* (plane)

**File notes:**
- The board file keeps its Windows line endings.
- The old DRC export `capsule_lte_v2_drc_violations.json` was locked for writing, so it was moved to `.mcp-backups/…20261217`.

## Sources

- SIMCom, *A7672X Series Hardware Design V1.04* (copy in `lte_v2/archive_pre_rev/`): Table 3 and 7, Fig. 2, 4, 5, sections 3.1, 3.2, 3.4, 3.5, 4.6, 4.7
- [JLCPCB PCB capabilities](https://jlcpcb.com/capabilities/Capabilities) (prepreg εr, multilayer limits, silkscreen)
- [JLCPCB Impedance Calculator guide](https://jlcpcb.com/help/article/User-Guide-to-the-JLCPCB-Impedance-Calculator) (NP-155F prepreg data)
- [gsuberland/jlcpcb_autogenerated_stackups](https://github.com/gsuberland/jlcpcb_autogenerated_stackups) (pressed prepreg/core thicknesses for JLC04161H-xxxx)
- [TI TXS0104E datasheet](https://www.ti.com/lit/gpn/TXS0104E)
