# Capsule – HaLow breakout rev A, TaiXin TX-AH-Rx00P (TXW8301) – reference schematic (22 Nov 2026)

Files: `Communication/comm boards/Capsule_Comms_Breakouts/HaLow_TXAH_RevA/` (KiCad 10, one sheet, net labels + power symbols, 9 dashed sections, design notes on sheet). Local libs `Capsule_TXAH.kicad_sym` / `Capsule_TXAH.pretty` (module footprint from TaiXin TS V7.1 fig 8-3). ERC 0/0. Not built or tested.

## Purpose
Drop-in alternative to the FGH100M HaLow breakout: same 2x09 J1 pinout (1/2 GND, 3/4 VBAT, 5 HALOW_EN, 7 SCK, 9 MOSI, 10 MISO, 11 CS, 12 INT, 13 RESET_N, 14 WAKE, 15 BUSY, rest GND).

## Key choices (why)
- Module TX-AH-R900PNR-860M (859–894 MHz, SAW, CE). R900P also fits but is indoor-only.
- Host = SPI slave on SDIO pins: SCK IOA6, MOSI IOA7, MISO IOA8, CS IOA11, INT IOA9. 22R series (EMI), 10k pull-ups MOSI/MISO/CS/INT + SD_D2 (TS 7.6).
- RESET_N → MCLR direct, 1k series, 4.7k pull-up + 1nF (≥2 ms reset, ~500 µs wake). WAKE → IOB4 (rising-edge wake, 100k pd). BUSY ← IOB0 AH_WAKEUP_MCU (100k pd).
- IOB2 MODE strap: 10k pd = STA; DNP 10k pu for AP/master.
- Power: same TPS63001 stage as FGH board; PS/SYNC = VINA (forced PWM for <30 mV ripple). VCC2 direct; VCC1/VCC0 via 600R beads; SVCC from +3V3_HALOW; VDD1V3 open (internal LDO).
- W25Q16JVSSIQ boot flash on SPI0 (fast boot after every power-up); DNP to push firmware over SPI.
- RF: C-L-C pi (C DNP, 0R), ESD DNP, U.FL. J3 debug: GND/DBG_CLK/DBG_IO/3V3 (TaiXin CK-Link order) + UART1 with 1k.
- Firmware rule: drive SCK/MOSI/CS/RESET_N/WAKE low before HALOW_EN=0 (no back-powering, HDG 2.1.4).
- Caveat: TaiXin FAQ says AH modules only interconnect with TaiXin AH modules – not with FGH100M (Morse Micro).
