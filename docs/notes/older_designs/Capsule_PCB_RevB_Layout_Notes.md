# Capsule – PCB rev B (main board + LTE plug-in board)

28 Oct 2026. KiCad 9 projects: `main/Capsule_Main`, `lte/Capsule_LTE` (routed) and `lte_unrouted/Capsule_LTE` (same board, tracks removed).

## What is in each board

**Main board (rev B).** Equilateral triangle, 146 mm side, 8 mm corner chamfers, 4 layers, 1.6 mm: F.Cu signal, In1 GND plane, In2 +3V3 plane, B.Cu signal + GND pour.
- MCU: STM32U3C5RIT6Q (LQFP-64, SMPS variant). 32.768 kHz LSE; no HSE. USB FS on PA11/PA12 runs from HSI48 + CRS.
- Audio: 2 × TDK T5838 at 1.8 V, about 104 mm apart at the two base corners. Shared PDM CLK/DATA; MK1 SELECT = GND, MK2 = VDD. MK1 WAKE drives the AAD interrupt. Two SN74LVC2T45 fixed-direction translators (1.8 V ↔ 3.3 V).
- LoRa 868 MHz: SX1262 + 32 MHz TCXO (on DIO3) + Johanson 0900FM15K0039 IPD (replaces the SX1262 discrete match) + SKY66423-11 FEM (+27 dBm PA, LNA, T/R) → harmonic filter → U.FL.
  - The FEM matching uses the Skyworks EK3 868 MHz BOM.
  - CTX is driven by SX1262 DIO2 (`SetDio2AsRfSwitchCtrl`); CSD and CPS come from the MCU with 100 k pull-downs.
  - FEM supply is taken from VBAT through a 2 A ferrite.
- GNSS: u-blox MAX-M10S on a switched 3.3 V rail (TPS22917). V_BCKP is always on. TIMEPULSE goes to PA1 (TIM2_CH2 / LPTIM1_CH2). U.FL for an external antenna, with an optional active-antenna bias (R27/L11, not fitted).
- Power:
  - 2 × 18650 LiFePO4 in parallel, on Keystone 1042 holders on the bottom.
  - 3 A PTC; R7 0 Ω / J2 battery-current measurement point (remove R7, insert X-NUCLEO-LPM01A).
  - BQ25170 charger: VSET 82 k = 3.60 V, ISET 604 Ω = 500 mA, NTC on the cells.
  - TPS63900 buck-boost 3.3 V (75 nA Iq). TPS7A0518 1.8 V for mics and translators.
  - VBAT sense divider 3.3 M / 3.3 M (0.5 µA).
- LED strips: TPS61022 boost to 5.0 V, then TPS22917 load switch (cuts the boost body-diode path when off), then SN74AHCT541 level shifter, then 6 × JST-PH SMD outputs (pin 1 +5 V, 2 DIN, 3 GND). One output per pyramid edge, each on its own timer channel (TIM1 CH1-3, TIM8 CH2-4) for DMA WS2812 driving.
- Sensors: SHT40 (seal leak / humidity), H3LIS331DL ±400 g (drop shock), DRV5032FB Hall switch (magnet arming on PC13 = WKUP2).
- Other: piezo (TIM15 CH1/CH2 antiphase), reset and boot buttons, ST-LINK-order SWD header (SMD 1×6), status LED, 16 MB W25Q128 flash on the shared SPI1 bus.
- LTE connector J6: SMD 2×8 socket. Carries VBAT ×3, GND ×5, 3V3, LTE_EN, PWRKEY, TXD, RXD, STATUS, RI, DTR.

**LTE plug-in board (rev A).** 48 × 40 mm, 4 layers.
- Quectel EG915U-EU.
- TPS61022 boost VBAT → 3.82 V / 3 A, with 220 µF polymer + 3 × 22 µF bulk, a TVS, and decoupling per Quectel (100 n / 33 p / 10 p per VBAT pin).
- PWRKEY via an NPN.
- TXS0104E (UART, DTR, STATUS) and SN74LVC1T45 (RI) translate VDD_EXT 1.8 V ↔ host 3.3 V.
- Nano-SIM with ESD and 33 pF filtering; π-network to the U.FL; NET_STATUS LED.
- 1.27 mm header for the modem's USB firmware update (bridge pins 5-6 = USB_BOOT).
- SIM filter parts (ESD + caps, U5-U8, C22/C23/C26/C27, R10) sit in one row on the bottom just below the module edge, in SIM-contact order, so their GND vias clear the module's top-side pads.
- Antenna π-network laid out in a straight line: module pad 60 -> R9 (0 Ω) -> J2, with C20/C21 shunts (not fitted by default) beside it.
- The 2×8 header is on the top side, so its holes line up pin-for-pin with main-board J6.

## MCU pin map (STM32U3C5RIT6Q)
See `mcu_pinmap.csv` (generated from the schematic). All 47 GPIOs are used. Key choices:
- MIC_WAKE on PB2 (WKUP1 + LPTIM1_CH1) and GNSS PPS on PA1 (LPTIM1_CH2). Both events are captured by the same LPTIM1 counter, which keeps running in Stop 2.
- GNSS on LPUART1 (PC0/PC1), so it can be received in Stop 2. LTE on USART2 (PA2/PA3).
- SX1262 and flash share SPI1 (PA5/PA6/PA7); the chip selects are PA4 and PC11.
- PDM on ADF1 (PB3 CCK0, PB4 SDI0). SWO is not available.

## Schematic style
Single sheet per board, blocks in dashed frames. Every signal is drawn as a wire from pin to pin; there are no net labels. Supply rails use power-port symbols. ERC: 0 errors, 0 warnings on both boards. The KiCad netlist was checked against the design netlist; it matches on every net.

## Values / items to confirm before ordering
1. SX1262 VR_PA network (L4 47 nH, C28 47 pF, C29 1 µF): confirm against the Semtech E449/E428 BOM. Not in any public document I could read.
2. EG915U-EU footprint: taken from LCSC C7471302 (126 pads, 1.1 mm perimeter pitch). Overlay it on the Quectel hardware-design drawing.
3. TCXO pin 1: tied to GND. This is correct for TG2016SMN-type parts with no Vc pin; check against the part actually bought.
4. LSE load capacitors 8.2 pF assume CL = 7 pF and about 3 pF of stray capacitance.
5. Johanson IPD (0900FM15K0039) and SKY66423 are not stocked at JLC. Order them from DigiKey/Mouser and hand-place, or consign them.
6. Board size is set by the two 18650 holders on the back. Moving the cells into the enclosure (wired) would shrink the triangle to about 110 mm.

## Layout status
| Board | Placement | Routing | DRC errors | Unconnected | Schematic parity |
|---|---|---|---|---|---|
| Main (rev B) | done | **not routed (left for hand routing)** | 0 | 285 (ratsnest) | clean |
| LTE (rev A), `lte/` | done | done | 0 | 0 | clean |
| LTE, `lte_unrouted/` | done | tracks removed | 0 | 87 (ratsnest) | clean |

Remaining DRC warnings are cosmetic only (silkscreen overlaps; one small isolated +3V3 island on In2 of the main board, which disappears once that area is routed).

**Design rules** (in the .kicad_pro, JLCPCB 4-layer capability): clearance 0.127 mm, min track 0.127 mm, vias 0.6/0.3 mm, copper-to-edge 0.3 mm.

**Net classes**, assigned by net name so the interactive router picks the width automatically:
- RF: 0.35 mm, 0.20 mm clearance. LoRa chain SX1262 -> IPD -> FEM -> filter -> J4, GNSS RF_IN -> J5, LTE antenna.
- PWR_1A: 1.0 mm. VBAT_CELL, VBAT, PTC output, LED-boost switch node; LTE VBAT / VBAT_LTE / boost switch node.
- PWR_500: 0.5 mm. VBUS, +5V_BST, +5V_LED, VBAT_FEM, buck-boost LX1/LX2.
- PWR_300: 0.3 mm. +1V8, +3V3_GNSS, VDDA, VDD11, VLXSMPS, TCXO_VCC, FEM VCC0/VCC1, VR_PA; LTE VDD_EXT, +3V3_HOST, VBUS_LTE, SIM VCC.
- Default: 0.15 mm for everything else.

**Stack-up / planes:** F.Cu signal + GND pour, In1 solid GND, In2 +3V3 plane, B.Cu signal + GND pour. Refill zones (B) after routing.

## Routing notes for the main board (suggested order)
1. **RF first, top layer only, no vias in the path.** Route SX1262 RFO/RFI -> IPD FL1 -> FEM U8 -> matching -> filter -> J4 short and direct, with GND vias along both sides. Do the same for GNSS RF_IN -> R26 -> J5. Keep In1 solid under all RF.
2. **Radio supply and support nets:** VR_PA (L4/C28/C29), TCXO_VCC/DIO3, VCC_10/VCC1_FEM, with the decoupling caps at the pins.
3. **Switchers:** U3 buck-boost (LX1/LX2 to L1, short and wide; CFG resistors right at the pins), U11 LED boost loop, U2 charger and U4 1.8 V LDO, MCU SMPS (VLXSMPS -> L2 -> VDD11).
4. **MCU escape:** fan each LQFP pin out to a via 1-2 mm from the package before long routing. The pins for the radio (PA4-PA7 SPI, PA15 BUSY, PB13 NRST, PB8 DIO1, PA0/PB1 FEM control) are on different sides of the LQFP. Run them on In2/B.Cu toward U7, and keep the SX1262's right-hand pins free for them.
5. Long buses last: LED data to U13 -> R32-R37 -> J7-J12, LTE header J6, PDM mic lines (MK1/MK2 run about 100 mm; route them on an inner layer next to GND, series resistors at the source), I2C to U16/U17/U18.

**Why left unrouted:** the main board was attempted with my own autorouter (Freerouting could not be run in this environment). It got to about 14 open nets around the MCU and radio, and the routing it did produce was not something you'd want to keep (long diagonal through-traffic under the MCU). The LTE board is small and routed clean, but it was autorouted, so give it a visual review too, especially the module VBAT path and the antenna feed.

## Layout changes made in this pass
- LED connectors J7-J12 re-spaced (five between the holder pegs, J12 to the right) to clear the 18650 holder NPTH pegs. U13 shifted right off a peg. U16, U18, J2, J3 and R7 pulled inside the board edge. Fiducials relocated.
- LTE board: SIM holder moved 2.5 mm right; SIM filter row; R9 rotated so the antenna path is straight.
- Schematic: optional parts (C36, C38, C41, L11, R27; LTE C20/C21) now carry KiCad's DNP flag, matching the BOM.

## Not produced (by request)
Gerbers, drill files, pick-and-place and STEP were **not** exported. Once the main board is routed: File -> Fabrication Outputs in KiCad, or `kicad-cli pcb export gerbers/drill/pos`.
