# Capsule – slave main board rev A (prototype), 16 Nov 2026

KiCad 10 project: `Documents/KiCad/10.0/projects/Capsule_Slave` (built through the KiCad MCP).

## Status
| Step | State |
|---|---|
| Schematic (single A2 sheet, wires only, rails as power symbols) | done: 99 parts, 80 nets |
| ERC (kicad-cli 10.0.4) | 0 errors, 0 warnings |
| Netlist check | KiCad's connectivity graph matches the design model net for net |
| Footprints | assigned on every part |
| PCB (triangle outline, sync, placement) | **not started** – the MCP's PCB-editing tools were not available in the session (they are only announced if KiCad is already open when the MCP server starts) |

Not drawn yet: the dashed block frames and "why" notes on the sheet (the MCP has no schematic graphics tool).

## What is on the board, and why
- **Power, identical to the planned master section.** 12 V battery -> PTC fuse F1 -> series Schottky D1 (reverse-polarity protection) -> TVS D2 -> U1 TPS54540B -> +5V. U2 TPS54540B takes +5V -> +3V3. Why 3V3 from 5 V and not from 12 V: a stationed unit on USB only still gets 3.3 V.
- **USB-C** (J9, CC 5.1 k, USBLC6 ESD): VBUS reaches +5V through Schottky D4, data goes to PA11/PA12.
- **MCU** STM32U3C5RIT6Q (LQFP-64 SMPS): 2.2 µH SMPS inductor + 2 × 2.2 µF on VDD11, ferrite on VDDA, 32.768 kHz LSE, reset button, BOOT0 pull-down, SWD 1×6 and UART 1×3 headers, status LED, 12 V sense divider (1 M / 220 k).
- **Breakout sockets** per `Capsule_Comms_Breakouts/README.md` pin-outs: GNSS 2×05 (J3), LoRa 2×08 (J4), HaLow 2×09 (J5). No LTE on the slave.
- **Rails on the old "VBAT" header pins** (the breakouts were drawn for a 3.2 V cell): LoRa VBAT pins get +3V3 because the SKY66423 FEM is limited to 4.8 V; HaLow VBAT pins get +5V because its TPS63001 accepts up to 5.5 V.
- **Microphone on a 1×6 header (J10)**, not soldered on the board: +1V8, GND, CLK, THSEL, DATA, WAKE, with the 1.8 V LDO (U5) and two SN74LVC2T45 translators on the main board. Why: no verified T5838 land pattern was available, and a small mic board can sit at the enclosure's sound port.
- **SHT40** on I2C1 for the temperature/humidity speed-of-sound estimate; **W25Q128** flash on its own SPI3.
- 3 × M3 board holes and 6 × M2 standoff holes for the breakouts.
- Left out on purpose: LED strips (deferred), accelerometer, Hall switch, piezo, battery charger.

## MCU pin map
| Function | Pins |
|---|---|
| LoRa (SPI1) | PA5 SCK, PA6 MISO, PA7 MOSI, PA4 NSS, PB0 NRESET, PA15 BUSY, PB8 DIO1, PA0 FEM_CSD, PB1 FEM_CPS |
| HaLow (SPI2) | PB13 SCK, PB14 MISO, PB15 MOSI, PB10 CS, PC6 INT, PC7 RESET_N, PC8 WAKE, PC9 BUSY, PA8 EN |
| GNSS (LPUART1) | PC0 RX (GNSS TXD), PC1 TX (GNSS RXD), PA1 PPS (LPTIM1_CH2/TIM2_CH2), PC2 EXTINT, PC3 EN, PH0 RESET_N |
| Mic (ADF1) | PB3 CCK0, PB4 SDI0, PB2 WAKE (WKUP1), PB5 THSEL |
| Flash (SPI3) | PC10 SCK, PC11 MISO, PC12 MOSI, PD2 CS |
| Other | PB6/PB7 I2C1, PA11/PA12 USB, PA13/PA14 SWD, PA9/PA10 debug UART, PA2 VBAT sense, PA3 LED, PC14/15 LSE, PH3 BOOT0; PH1 and PC13 free |

## Converter values (starting point for the teammate's design)
400 kHz (RT 243 k). 5 V: 53.6 k / 10.2 k. 3.3 V: 31.6 k / 10.2 k (TI example values). L 6.8 µH, catch diode SS54, boot 100 nF, output 3 × 47 µF (5 V) and 2 × 47 µF (3.3 V). U1 EN divider 294 k / 40.2 k (on about 9.5 V, off about 8.5 V).

## Check before ordering
1. **U3 symbol** is the STM32U575RITxQ one. ST's DS15096 pin table confirmed pins 1–61 match; pins 62–64 could not be read – check them (symbol has VDD11, VSS, VDD).
2. **U1/U2 symbol** is TPS54560B (same family and pinout as TPS54540B).
3. Compensation (13 k, 4.7 nF, 47 pF) is a typical value, not calculated – run WEBENCH. The EN cut-off depends on the battery chemistry.
4. USB-only operation: +5V is about 4.6 V after D4, close to U2's 4.3–4.5 V minimum input. A power mux (e.g. TPS2116) would remove this.
5. U5 AP2112K-1.8 draws about 55 µA; swap for TPS7A05 if idle current matters. The power LED was left out for the same reason.
6. Crystal load caps 8.2 pF assume CL = 7 pF.
7. Alternate functions were confirmed in the datasheet for SPI2, SPI3, LPUART1, ADF1, PA1 and PB2; confirm the rest in CubeMX.

## Next step: PCB
Start the Claude desktop app with KiCad's PCB editor already open on Capsule_Slave (API enabled) so the MCP exposes its PCB tools, then: triangle outline, 4-layer stack-up (signal / GND / +3V3 / signal), JLCPCB rules, update from schematic, placement with the three sockets at the README mating coordinates, left unrouted for hand routing.
