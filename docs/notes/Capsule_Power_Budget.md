# Capsule – power budget per part (draft, 15 Nov 2026)

Shared Master/Slave power section: 12 V battery -> TPS54540BDDAR (LCSC C1850368) -> +5V (5 A). USB 5 V is ORed in for stationed units (EN pin / power mux).

## Rails
| Rail | Source | Feeds |
|---|---|---|
| +5V | TPS54540B buck from 12 V | 3.3 V buck, HaLow breakout input, LTE 3.8 V stage, LED strips (deferred), USB-C in parallel |
| +3V3 | NEW 3.3 V buck from +5V (>=1 A class; TPS63900 only ~400 mA = too tight) | MCU, SX1262, SKY66423 FEM, GNSS (switched), flash, sensors, piezo, 1.8 V LDO |
| +1V8 | LDO from +3V3 (TPS7A0518) | 2x T5838 mics, SN74LVC2T45 translators |
| HaLow 3.3 V | TPS63001 on the HaLow breakout, input from +5V | FGH100M VBAT/VDD_IO |
| LTE 3.8 V | needs its own step-down (5 V -> 3.8 V, >=2 A burst) | A7672E VBAT |

## Per-part table (3.3 V rail loads)
| Part | Supply range | Sleep | RX/idle | TX/peak |
|---|---|---|---|---|
| STM32U3C5RIT6Q | 3.3 V | ~uA (Stop) | ~5-15 mA run (budget 15) | - |
| SX1262 | 1.8-3.7 V | ~0.16 uA | ~4.6 mA | ~30 mA at +10 dBm drive into FEM (budget; unverified) |
| SKY66423-11 FEM | 2.0-4.8 V (abs max 5.5) | 1 uA | 5 mA | 280 mA at +27 dBm, 48 mA quiescent |
| MAX-M10S | 2.7-3.6 V | switched off | ~10 mA tracking | ~25-30 mA acquisition (recheck) |
| W25Q128 flash | 2.7-3.6 V | ~uA | ~5 mA | ~20 mA program/erase (budget) |
| T5838 x2 (1.8 V) | 1.8 V | ~uA (AAD) | <1 mA each | - |
| H3LIS331DL / SHT40 / DRV5032FB | 1.7-3.6 / 1.1-3.6 / 1.65-5.5 V | uA or less | <1 mA total | - |
| Piezo | GPIO 3.3 V | 0 | - | ~10 mA budget |

## Breakout boards
| Part | Rail | Sleep | Typical | Peak |
|---|---|---|---|---|
| FGH100M HaLow | 3.3 V via TPS63001 (VDD_FEM spec 3.0-5.25 V, typ 5 V – open item) | TBD | TBD | ~331 mA TX at 3.3 V |
| A7672E LTE | 3.4-4.2 V (abs max 4.8 V) | measure | 540-630 mA modes | 2 A burst, 300 uF bulk |

## Worst-case sums (all at once, 90 % converter efficiency assumed)
- +3V3 total: 15 + 30 + 280 + 30 + 20 + 2 + 1 + 10 = 388 mA (add 30 % margin -> ~0.5 A)
- +5V draw of the 3.3 V buck: 0.285 A
- +5V draw of HaLow TX (0.331 A at 3.3 V): 0.243 A
- +5V draw of LTE burst (2 A at 3.8 V): 1.69 A (avg mode 0.63 A -> 0.53 A)
- +5V total, everything simultaneously, no LEDs: ~2.2 A (~11 W). TPS54540B limit 5 A -> OK with ~2.8 A left for LEDs/USB-side loads.

## Warnings / open items
- LTE breakout must NOT get 5 V directly: its TPS61022 boost goes into pass-through when Vin > 3.82 V, putting ~4.7-5 V on A7672E (abs max 4.8 V). Needs a buck stage or separate 3.8 V rail.
- FEM and FGH100M VDD_FEM supply choices unverified on the board; SKY66423 max recommended 4.8 V so it stays on 3.3 V, not 5 V.
- FGH100M current figures are TBD in the public spec; measure.
- LED strips and ML hardware deliberately not sized yet.
- Current numbers marked "budget" are my planning values, not datasheet-verified.
