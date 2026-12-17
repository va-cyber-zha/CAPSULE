# EarDrop – Cluster & TDoA localisation: decisions and notes (28 Sep 2026)

## Decisions (rev 0.2)
1. **Hardware:** one PCB for all nodes. The master/slave role is set in firmware at arming (magnet pattern). The protocol leaves room for master re-election (stretch).
2. **Demo:** 3 capsules on a surveyed triangle with 30 m sides. 1 master (GNSS, H3LIS331DL accelerometer, drop-tested) + 2 **lite slaves** (GNSS/accelerometer/gauge not fitted).
3. **Time sync:** master GNSS PPS disciplines its clock. Slaves trim their 32 kHz crystal to the master's LoRa beacon (every 60 s, SF7). Target ≤ 100 µs between nodes (= 3.4 cm of sound travel).
4. **Listening:** localisation-ready mode (mic low-power PDM + ADF ring buffer in Stop 2) keeps pre-trigger audio for a true onset. AAD-only mode stays for detection.
5. **Radio:** SF7 inside the cluster, SF9+ master → base. TDMA superframe: beacon, slave slots, event contention slot. ≤ +14 dBm, 1 % duty in 868.0–868.6 MHz.
6. **Sources:** balloon pops + wooden clapper. Ground truth from tape-surveyed points inside and outside the triangle.
7. **Stretch goals:** piezo-buzzer acoustic self-calibration of node distances, master re-election, OTA.
8. **Budget:** lean 3-node build ≈ 1,080 ₾ incl. 5 % contingency (≈ 1,010 ₾ with a borrowed Nucleo) → request a top-up of ≈ 280 ₾.

## Key numbers
- c = 331.3 + 0.606·T m/s; 1 ms ≈ 34 cm, 100 µs ≈ 3.4 cm.
- The dominant error is node position from standalone GNSS (~1.5 m CEP) → survey the triangle.
- 3 nodes: the two hyperbolas can cross twice → resolve with the mic-pair bearing and loudness. Accuracy is best inside the triangle.
- 23-byte packet airtime: ≈ 62 ms at SF7, ≈ 206 ms at SF9.
- Autonomy estimates (to measure):
  - detect-only ≈ 650 d;
  - lite slave, localisation-ready ≈ 390 d (0.29 mA);
  - master, localisation-ready ≈ 260 d (0.44 mA);
  - continuous DSP ≈ 44 d.

## Demo metrics
- Position error inside vs outside the triangle (target ≤ 1 m inside).
- Sync error (clap at the centre).
- Detection rate.
- Sound-to-map latency.
- Energy per localised event.

## To verify on the bench
- T5838 wake-to-valid-audio latency.
- ADF ring buffer running in Stop 2, and its current (estimated at 50 µA).
- Beacon sync jitter.
- LSE drift after trimming.

Files:
- EarDrop_Technical_BOM_v0.2.xlsx (Capstone_Project folder)
- "EarDrop Design Review" slide deck (21 slides)
