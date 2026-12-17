# Capsule – LTE, HaLow and LoRa modules and antennas on LCSC (checked 10 and 12 Dec 2026)

Stock and 1+ prices read live from lcsc.com; they change daily.

## Decisions (Vazha, 12 Dec 2026)
- Ordered from LCSC: **Ra-01SH (C2764087)**, **A7672E LASE (C6116733)**, **FGH100MABMD (C23509203)**. Shipping to the Georgian forwarder's Shenzhen warehouse by SF Standard Express.
- LTE module: SIMCom A7672E (LASE). LCSC lists no datasheet; use SIMCom's A7672X Series Hardware Design (V1.03 in the project, V1.04 exists with a GNSS current table). Check SIMCom's suffix table that LASE has the features rev B relies on, and that the C6116733 footprint matches the board.
- Audio is NOT sent over LoRa. LoRa carries only short messages (alerts, pings, commands). This supersedes the "FSK 125 kbit/s for audio" line in the 1 Nov comms architecture summary.
- LoRa link at 300 m semi-dense forest (paper estimate, 12 Dec): Ra-01SH +22 dBm, antenna on trunk at ~3 m, SF9 gives ~30 dB worst-case margin (path loss 129 dB - 11 dB trunk gain, 0 dBi antennas, 3 dB cable loss, SX1262 sensitivity -124 dBm SF7 / -137 dBm SF12 from Semtech, SF9 interpolated). Ground-level antenna at SF7 gives only 14 dB. 20-byte packet airtime: SF7 57 ms, SF9 185 ms, SF12 1.3 s. Needs a field test (RSSI/SNR at 0 m and 3 m, summer foliage and after rain).

## LTE (requirement: Cat 1 + GSM 900/1800, Georgia B3 + B20)
| Module | LCSC # | Stock | 1+ price | Notes |
|---|---|---|---|---|
| SIMCom A7672E (LASE) | C6116733 | 716 (12 Dec) | $10.42 | Selected. |
| SIMCom A7672E-FASE | C5370391 | 1,179 | $13.18 | Other variant of the same module. |
| SIMCom A7670E-FASE | C7435296 | 684 | $10.76 | 24x24 mm; verify pin compatibility. |
| SIMCom A7670E-LASE / -LASA / -LASC | C5362211 / C49260456 / C46467016 | 46 / 11 / 7 | $9.69 / $6.24 / $7.26 | Low stock. |
| Quectel EG915N-EU | C5356837 | 190 | $9.71 | LTE B1/3/7/8/20 + GSM 900/1800, 23.6 x 19.9 mm LGA. Only Quectel EU Cat 1 on LCSC. |

Not suitable / not available: EG915U-EU (not on LCSC); China-band Quectel parts (EG800G-CN, EG810M-CN, EC200T/D-CN, no B20); EG800Q (NA only); EG912U-GL (0 stock); SIM7080G (no 2G); SIM7070G / SIM7000E (LTE-M/NB-IoT not confirmed in Georgia); BG95 (only third-party boards, $97+). "Other suppliers" stock = 37-39 business-day lead time.

## Wi-Fi HaLow
| Module | LCSC # | Stock | Price | Notes |
|---|---|---|---|---|
| Quectel FGH100MABMD | C23509203 | 14 | $15.38 (1+), $13.00 (10+) | Selected. Morse Micro MM6108, FCC variant, 21 dBm, 1-8 MHz channels, SPI. The variant the HaLow breakout is designed for. |
| Quectel FGH100MHAAMD (FGH100M-H) | C53961956 | 0 | $8.26 | Newer FGH100M-H, 902-928 MHz, up to 27 dBm, FCC. Out of stock; pin compatibility not verified. |

Not on LCSC: FGH100MAAMD (CE variant), Morse Micro MM6108/MM8108 bare chips, TaiXin TX-AH / TXW8301, Newracom NRC7292.

Regulatory note: the LCSC HaLow parts are FCC (902-928 MHz) variants. Europe's band is 863-868 MHz. Confirm the Georgian frequency licence covers the 9xx MHz channel used, or limit to lab/bench use.

## LoRa
| Module | LCSC # | Stock | 1+ price | Notes |
|---|---|---|---|---|
| Ai-Thinker Ra-01SH | C2764087 | 2,220 | $4.61 | Selected. SX1262, 803-930 MHz, +22 dBm, RX 4.2 mA, SPI, 17x16 mm SMD-16, IPEX. |
| Ai-Thinker Ra-01SH-P | C42420049 | 305 | $6.07 | SX1262 + PA/LNA, +29 dBm, peak 750 mA, RX 16 mA. Backup only if ground-level mounting is unavoidable. Check pinout vs Ra-01SH. |
| Vollgo SX1262S8S+T-X1 | C718838 | 56 | $6.95 | 868 MHz alternative. |
| Silicontra SX1262TR8-GC | C42381682 | 97 | $5.54 | 868 MHz alternative. |
| Semtech SX1262IMLTRT (bare chip) | C191341 | 29,268 | $3.23 | For the chip-down rev B design. |

Not suitable: Ra-01S (433 MHz), Vollgo SX1262S915 / S9S (915 MHz), Silicontra SX1262TR4 (433 MHz). Ebyte E22 not on LCSC.

Regulatory note: EU-style 868 MHz rules allow far less than +22/+29 dBm on most sub-bands (high power only in 869.4-869.65 MHz with a duty-cycle limit). Confirm against the Georgian licence.

## Antennas and pigtails (checked 12 Dec 2026)
All external SMA-male whips + one IPEX-to-SMA-female pigtail per radio through the enclosure wall.
| Use | Part | LCSC # | Stock | 1+ price | Notes |
|---|---|---|---|---|---|
| LoRa 868 | BAT WIRELESS BW868JWX105-10KJ | C496578 | 702 | ~$1.06 | 868 MHz rubber duck, 3 dBi, VSWR 1.8, 110 mm, SMA. |
| LoRa 868 (alt) | ZIISOR TX868-JZR-6 | C54321743 | 83 | $0.92 | 868 MHz, 3 dBi, SMA. |
| LoRa 868 (premium) | Taoglas TI.08.A.0111 | C7400444 | 0 | $16.89 | Original comms-summary choice; out of stock. |
| LTE | BAT WIRELESS BW4GJWX195-13KJ | C497022 | 800 | ~$1.47 | Datasheet: 700-2700 MHz full band, SMA male, foldable, 195 x 13 mm, 6 dBi peak. Covers B20, GSM 900, B3. |
| LTE (alt) | ZIISOR TX4G-JKS-20 | C7498766 | 7 | $1.39 | 690-960 / 1710-2700 MHz, 5 dBi, SMA, 195 mm. |
| HaLow 9xx | ZIISOR TX915-JKS-20 | C54321742 | 58 | $1.38 | 915 MHz, 3.5 dBi, 195 mm, SMA. Use only if the licence allows 9xx MHz; if HaLow runs near 868, use the LoRa antenna. |
| HaLow 9xx (alt) | Abracon AEACAC054010-S915 | C6123576 | 6 | $6.55 | 915 MHz, 2 dBi, SMA. |
| Pigtail | kinghelm KH-IPEX-SMA-W-200 | C2683345 | 80 | $1.27 | Drawing: IPEX on 1.13 mm cable to SMA female (threaded), 200 mm. 150 mm version KH-IPEX-SMA-W-150, C2683343 (44 stock). |

Checks before ordering antennas: all whips are SMA (not RP-SMA) male and the pigtail is SMA female; confirm the pigtail includes the bulkhead nut/washer; confirm each module's IPEX is generation 1 (U.FL) to match the pigtail. Seal the bulkhead with an O-ring for outdoor use.
