# EarDrop – Technical BOM rev 0.1 (28 Sep 2026)

Full workbook: `EarDrop_Technical_BOM_v0.1.xlsx` (Capstone_Project folder). FX 1 USD = 2.615 GEL.

## Selected parts
| Subsystem | Part | Price (USD) | Note |
|---|---|---|---|
| MCU | STM32U575CIT6 (LQFP-48, 2 MB / 786 KB, ADF+MDF) ×2 | 9.60 ea (Mouser) | alt STM32U545CET6 |
| Mics | TDK T5838 ×2 (+1 breakout) | 2.67 ea | AAD wake 20 µA; 1.8 V → TXU0204 translator + TPS7A0218 LDO |
| GNSS | u-blox MAX-M10S + passive 25 mm patch | 10.86 (LCSC) | 30 ns PPS, 32 µA backup |
| LoRa | Ebyte E22-900M22S (SX1262) ×2 + 868 FPC antenna | 6.60 (LCSC) | base station: Heltec WiFi LoRa 32 V3 |
| Flash | W25Q128JVSIQ 16 MB | 2.58 | OTA slots, models, clips |
| Shock | H3LIS331DL ±400 g | ~11 (est.) | alt ADXL372 ($19.83) |
| Env / arm | SHT40, DRV5032 Hall switch | ~2 | seal-leak detect, magnetic arm |
| Power | 1S2P LiFePO4 18650 1800 mAh, BQ25170 (VSET 82 kΩ), TPS63900 3.3 V, TPS22917 load switches, MAX17260 gauge | — | gauge optional |
| Dev | NUCLEO-U575ZI-Q, ATGM336H (PPS), breakout PCB | — | |

## Budget
- Full BOM incl. 5 % contingency: ~933 GEL (over 800 GEL mainly from shipping ~56 USD and filament).
- Lean build (uni 3D printer/filament, no MAX17260, lab consumables): ~790 GEL.
- Keep each parcel < 300 GEL (Georgian duty-free limit): split JLCPCB / LCSC / Mouser-DigiKey / AliExpress.

## Power estimate (datasheet-based, to be measured)
- AAD wake mode: ~0.18 mA avg → ~650 days on 2.75 Ah usable.
- Continuous DSP listening: ~2.6 mA avg → ~44 days.

## Watch items
- T5838 out of stock at Mouser until Jan 2027; DigiKey/JLC (C7230692) had stock.
- Several LCSC lines have <100 pcs stock – check on order day.
- LiFePO4 protection needs LiFePO4-specific thresholds (not DW01).
- EU868 duty-cycle/ERP limits; confirm with GNCC.
