# EarDrop – Concept Review Rev 1 (answers to supervisor notes, 6 Oct 2026)

Deck: `EarDrop_Concept_Review_Rev1.pptx` (47 slides, slide-number field on every slide, presenter notes on every slide). Built on V0 `EarDrop_Concept_Flowcharts.pptx`.

## Proposed decisions (to confirm with supervisor)
- **Purpose:** primary = post-earthquake search-and-rescue support (locate knocking/voices, aftershock alerts); secondary = forest monitoring (chainsaw/gunshot).
- **Sensing:** add a low-g accelerometer (LIS2DW12 or ADXL362) to every capsule. The H3LIS331DL has a 15 mg/√Hz noise floor (≈6.7 %g rms, MMI V), so it cannot detect weak earthquakes. ADXL355/geophone only on a powered anchor.
- **Earthquake detection:** STA/LTA (0.5 s / 10 s, threshold 4) on each capsule + cluster coincidence (≥2 capsules within 50 ms; P wave crosses 30 m in ≤5 ms). Single-capsule triggers go to the classifier as possible knocking.
- **AI vs raw:** local inference + 23 B report ≈10–12 mJ/event; 1 s raw audio over LoRa SF7 ≈7.5 J (126 packets, 50 s airtime, then 83 min of 1 % duty-cycle silence). ≈600× difference.
- **Chips:** keep STM32U5 for this build; evaluate STM32U3C5 (YAMNet-256: 132 ms with HSP vs 280 ms on U5). STM32N6 not for the capsule (BGA, no internal flash). STM32WLE5 for ultra-lite slaves.
- **Roles:** elected master (score = 0.5·SoC + 0.2·link + 0.2·centrality + 0.1·GNSS, +1.0 if externally powered; Raft-style terms, random back-off, majority). First arrival = per-event reference only (first detector changed 9 times in 10 events in simulation).
- **Battery:** coulomb counting (MAX17260 on master, firmware energy accounting on lite slaves); handover thresholds 30 % / 15 % / 5 %. Rotation extends 3-capsule lifetime ≈260 → ≈337 days but needs GNSS on every capsule.
- **Master without battery:** preferred (base station or solar anchor); 0.25 W panel in Tbilisi ≈330 mWh/day in December vs ≈34 mWh/day master demand.
- **Slaves:** master ≈US$91, lite slave ≈US$59, ultra-lite (STM32WLE5) ≈US$30 electronics. Keep ≥2 master-capable capsules per cluster.
- **Radio:** LoRa cluster tree (SF7 in cluster, SF9 to base); no full mesh. Ground-level range (plane-earth, 0.1 m antennas): ≈160 m SF7, ≈335 m SF12; base on 2 m pole ≈0.7–1.5 km. Always-listening mesh relay ≈5.3 mA radio current (~22 days).
- **Security:** 23 B frame = header 4 B + counter 4 B + encrypted body 11 B + AES-CMAC MIC 4 B; replay counters, signed OTA, physics plausibility checks (|Δt| ≤ d/c, loudness vs timing).
- **Accuracy (3 capsules, 30 m triangle, σt = 0.5 ms):** ≈0.2 m at centre, <0.5 m inside, 7–9 m at 50 m outside.

## Next steps
Bench (mic wake latency, ADF ring-buffer current, beacon jitter, LSE drift); election/handover state machines on dev boards; ground-level range test on campus; hammer/shaker STA/LTA tests; schematic rev B (low-g accel; all 37 GPIOs used in rev A); contact Ilia State seismic monitoring centre and the Emergency Management Service.
