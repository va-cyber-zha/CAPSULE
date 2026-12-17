# Capsule – battery options and LTE module decision (updated 28 Oct 2026)

Status: decision on paper, to be confirmed by the bench tests below. Numbers marked (est.) are estimates, not measurements.

## Inputs (from the project and the user)
- GNSS: u-blox MAX-M10S on every capsule (kept). LTE is a plug-in board, 2G/GSM fallback required, not power-hungry.
- Master uplink: alerts, audio clips, check-ins once or twice a day. Heartbeats stay on LoRa.
- Master autonomy: several months, possibly longer; bigger or more batteries allowed; batteries need NOT be rechargeable.
- Current design (rev B): 2 × 18650 LiFePO4 1800 mAh in parallel, BQ25170 charger, 3 A PTC, TPS63900 3.3 V; LTE board (rev A) has EG915U-EU, TPS61022 boost to 3.82 V/3 A and about 286 µF bulk.
- Energy estimate (rev C): master 232 J/day (LTE wakes 96 J/day, est.), member 97 J/day.

## LTE module comparison (public data only)
| | EG915U-EU | A7672E |
|---|---|---|
| LTE bands | B1/3/5/7/8/20/28 | B1/3/5/7/8/20 |
| Georgia (B3, B20, 2G 900/1800 per frequencycheck.com) | covered | covered |
| Supply | 3.3–4.3 V | 3.4–4.2 V |
| Registered LTE sleep | ~1.5–1.7 mA (third-party tables, verify) | TBD in hardware guide V1.03 |
| Power-off leakage | 32–34 µA | 20 µA |
| PSM / eDRX | not confirmed | not documented in guide or sleep app note |
| LTE TX at 23 dBm | not found | 540 mA (B20), 600 mA (B1/B3) |
| GSM | peak not found | 2 A peak; GPRS 4 Tx averages 630 mA (EGSM900) |
| Built-in GNSS | none found | optional, GPS/BDS/GLONASS L1, no Galileo, 1PPS accuracy unspecified |
| Plug-in board | already designed (rev A) | would need a new board (24 × 24 mm LCC+LGA) |

Neither vendor publishes attach energy. That number decides the module and has to be measured.

## Primary (non-rechargeable) options, all 3.6 V Li-SOCl2 unless noted
| Cell | Capacity | Continuous / pulse | Temp | Self-discharge | Mass | Usable kJ (85 %) | Days at 97 / 232 / 316 J/day | Price seen |
|---|---|---|---|---|---|---|---|---|
| Ultralife UHR-ER34615 (spiral, D) | 14.5 Ah | 1.8 A / 3 A (0.1 s every 2 min) | −55…+85 °C | <2 %/yr | 108 g | 160 | 1647 / 688 / 505 | not found |
| EVE ER34615M (spiral, D) | 14.5 Ah | 2 A / 3 A | −55…+70 °C | <1 %/yr | 107 g | 160 | same | Farnell listing says "no longer manufactured" |
| Saft LSH20 (spiral, D) | 13.5 Ah (47 Wh) | 1.8 A / 4 A (0.1 s every 2 min, >3.0 V) | −60…+85 °C | <3 %/yr | ~100 g | 144 | 1483 / 620 / 455 | not found |
| Saft LSP33600 (bobbin + 20 F LIC, D) | 17 Ah | not stated / "high pulse" | −20…+70 °C | not stated | 92 g | 187 | 1931 / 807 / 593 | US$47 (Farnell, 1+) |
| EVE ER34615 (bobbin, D) | 19 Ah | 200 mA / 400 mA | −55…+85 °C | not stated (bobbin <1–3 %/yr typical) | 106 g | 209 | 2158 / 902 / 662 | about €6.6 (nkon, stock pending) |
| Panasonic CR123A (Li-MnO2) | 1.55 Ah at 3 V | 20 mA continuous | −40…+70 °C | not stated | 16 g | 14 | 147 / 61 / 45 | – |
| Reference: 2 × 18650 LFP (rev B) | 3.6 Ah at 3.2 V | – | – | – | ~90 g | 31 | 321 / 134 / 98 | – |

Energy per mass: about 645 Wh/kg for the 19 Ah bobbin D cell vs about 128 Wh/kg for an 18650 LiFePO4 cell.

Other chemistries:
- Li-FeS2 AA (Energizer L91): 1.5 V, 2.5 A continuous, 4 A pulse (2 s on / 8 s off), −40…+60 °C, 25-year shelf life. Three in series give 4.5 V, above the modules' 4.2 V maximum. Only for sub-zero sites.
- Li-MnO2 (CR123A class): too weak for LTE or +27 dBm LoRa without a large buffer.
- Hybrid layer capacitor (HLC) or lithium-ion capacitor (LIC) buffers let a bobbin cell serve pulses (vendor claim: HLC pulses up to 15 A). Supercapacitors alone: vendor sources warn of high self-discharge.
- Rechargeable NMC Li-ion: not recommended (fire risk in a sealed forest enclosure).

## Ranking for the master (and, since hardware is identical, for members)
1. Ultralife UHR-ER34615 (or an equivalent spiral D cell): no buffer needed, 3 A pulses, current datasheet (2025). About 690 days at 232 J/day, about 500 days at 316 J/day.
2. Saft LSP33600: most energy and a built-in 20 F LIC (a 0.6 V window supplies about 6 s at 2 A, est.), but −20 °C lower limit and about US$47.
3. Saft LSH20: premium, 4 A pulse, widest temperature range; slightly less energy.
4. EVE ER34615 bobbin + external LIC/supercap: cheapest and most energy, but needs a designed buffer and has passivation/voltage-delay risk after storage; its 200 mA continuous limit rules out long LoRa transmissions at +27 dBm (SF12 clips last 144 s) without a spiral cell or a larger buffer.
Keep rechargeable LiFePO4 for bench and prototype work; design the battery connection so either pack fits.

## Design implications
1. Registered LTE sleep (~1.6 mA at 3.82 V) costs about 528 J/day. Cut modem power between sessions with a load switch rated 2.5 A or better. Instant alerts need a registered modem, only viable on the largest primary pack. A powered-off modem adds roughly 5–15 s attach delay (est.).
2. Primary cell on the board: the BQ25170 charger must not charge a lithium primary (explosion risk). Do not populate it for primary builds; feed USB 5 V into the 3.3 V rail through an ideal-diode OR instead.
3. Cell voltage under load (closed-circuit 3.0–3.4 V on the Ultralife) can fall below the modem's 3.3 V minimum, so keep the TPS61022 boost to 3.82 V; its input range covers it.
4. Passivation: bobbin cells can show a voltage delay on the first pulse after storage; spiral cells and HLC/LIC hybrids avoid it. Test first-pulse behaviour after a few weeks of storage.
5. Fuel gauge: Li-SOCl2 voltage is flat, so the MAX17260 cannot estimate state of charge well; use coulomb counting in firmware plus a low-voltage alarm. HLC cells show an end-of-life voltage plateau.
6. Shipping: a D cell holds about 5 g lithium, above the 1 g per cell exemption, so it ships as UN3090 (Class 9); passenger aircraft are forbidden (2015 Tadiran notice, verify current IATA/ADR). Farnell flags the cell as a hazardous item. Expect ground/cargo shipping with extra transit time, and check with the distributor before ordering for Georgia.
7. Correction to the earlier note on the 3 A PTC: a 2 A GSM burst lasts about 0.6 ms per 4.6 ms frame, so the PTC and cell see roughly 1 A RMS, and the 286 µF bulk smooths it. The risk is low. What to verify instead is the cell's peak-pulse capability (needs a spiral or hybrid cell) and a sensible input capacitor on the boost.
8. Lock modem bands to B3/B20 and EGSM900/DCS1800 by AT command (verify support) to cut scan time.

## Decision
- GNSS: MAX-M10S, unchanged.
- LTE module: EG915U-EU on the existing plug-in board; A7672E bought only as a comparison board and fallback. Energy differences between the modules are tens of J/day, small against a primary D cell.
- Case A, rechargeable pack (several months): 4 × 18650 LFP or 2 × 32700 LFP, modem powered off between sessions.
- Case B, primary pack (a year or more): one spiral D cell (UHR-ER34615 or equivalent), or LSP33600 if budget and temperature allow. With this much energy the module choice rests on attach reliability, bring-up and sourcing.
- Revisit the module choice if the A7672E uses at least 20 % less energy per session, or the EG915U-EU fails attach reliability on Georgian SIMs.

## Bench tests
1. Both modules, same SIM, same site: profile current at VBAT (PPK2 or Otii); time to registered, joules per session, peak current and droop; cold and warm attach; 300 B alert; 20–40 KB clip; forced GSM-only; 10 repeats each.
2. One spiral D cell (and one LSP33600 if affordable): pulse test with the LTE board, first-pulse voltage after a few weeks of storage, behaviour at about 0 °C and at 50 °C.
3. One 32700 LFP sample: measured capacity versus label.

## Sources
- SIMCom A7672X/A7670X Hardware Design V1.03 (project upload); SIMCom SIM7672X sleep mode application note V1.00
- Telekom IoT hardware page for EG915U-EU; Quectel EG915U spec V1.2; Quectel forum threads on EG91xU PSM
- Ultralife TDS UHR-ER34615; EVE ER34615M datasheet (TI E2E copy); Saft LSH20 datasheet; Saft LSP33600 at Farnell; EVE ER34615 at nkon and jiepei; Panasonic CR123A datasheet; Energizer L91 datasheet
- Tadiran articles on Li-SOCl2 with hybrid layer capacitor; Tadiran transport regulations notice (2015)
- Frequencycheck.com (Georgia bands); Sensors 2025, 25, 7373 (low-light PV harvesting)
