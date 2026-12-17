# Capsule – Researchable Tasks for the Seminar Report (25 Oct 2026)

Based on the 10.23 Comparative Review deck and the supervisor's Seminar 1 (Conducting Effective Research).

## What the report must contain (from the seminar)
- One concrete research question from the Senior Design Project, measurable.
- At least 3 credible technical sources, at least 1 primary (peer-reviewed paper, standard, manufacturer datasheet, or original experimental report).
- At least 2 feasible approaches compared on 3 or more criteria.
- A recommendation and a verification plan (pass/fail criteria set before testing).
- A short reflection on what the seminar changed.
- Proposed format: 2–3 pages of main text excluding references, PDF. Sections: context and question; search and source evaluation; comparison; recommendation and planned tests; reflection; references.
- Rubric (10 points, 2 each): question and context; sources; comparison; verification plan and limitations; clarity, references, reflection.
- Each student submits their own reasoning, even on the same project.

Hardware available for tests: NUCLEO board (STM32U5/U3), T5838, X-NUCLEO-LPM01A power monitor, loudspeaker, LoRa dev boards.

---

## Task 1 – Sampling rate for record mode ★ recommended
- **Question:** What is the lowest sample rate that keeps the features needed to detect and time-locate a gunshot or chainsaw at 100–500 m?
- **Compare:** 16 kHz / 48 kHz / 96 kHz.
- **Criteria:** bandwidth still present at distance; TDoA timing resolution; flash per event; energy per clip; LoRa uplink size.
- **Sources:** T5838 datasheet; STM32U3 reference manual (ADF chapter); ISO 9613-1; Katsis et al. gunshot dataset; Maher (gunshot acoustics).
- **Test:** record impulses and tones at 10, 50 and 100 m at each rate; compare spectra and cross-correlation timing error.
- **Why recommended:** it is the headline change in the last deck; its evidence (YouTube clips read by eye) is the weakest; next step 1 is already the test it needs; fits 2–3 pages with hardware you have.

## Task 2 – Always-on wake strategy
- **Question:** Which listening mode gives the lowest average power while still catching a distant chainsaw?
- **Compare:** T5838 AAD; ADF SAD in Stop 1; periodic sniff; continuous 16 kHz streaming.
- **Criteria:** average power; wake latency and lost onset; quietest triggering sound (dB SPL); false wakes per night.
- **Sources:** T5838 datasheet; STM32U3 reference manual and datasheet (Stop modes, ADF); AN5795; ST low-power wiki.
- **Test:** current with X-NUCLEO-LPM01A; latency with a clap and a scope; overnight false-wake count.
- **Note:** settles the energy question the deck leaves open (120 µA "always on" vs ≈20 µA AAD).

## Task 3 – Acoustic detection range in forest
- **Question:** At what distance does a chainsaw or gunshot drop below the mic noise floor or the wake threshold?
- **Compare:** calculated model (spherical spreading + ISO 9613 absorption + foliage loss) vs field measurement.
- **Criteria:** SPL at distance; SNR; implied capsule spacing.
- **Sources:** ISO 9613-1; IOA / Attenborough forest propagation; T5838 datasheet (self-noise, AAD thresholds).
- **Test:** loudspeaker playing chainsaw sound at known distances in a forest; record at each distance.
- **Note:** also fixes the mixed "Range" row (acoustic vs radio) in the comparison table.

## Task 4 – LoRa link range: capsule on the floor vs on a trunk
- **Question:** Which mounting height and spreading factor give reliable links at the planned spacing in forest?
- **Compare:** floor vs trunk; SF7 / SF9 / SF12.
- **Criteria:** packet delivery rate; RSSI and SNR; airtime and energy per packet.
- **Sources:** SX1262 datasheet; ETSI EN 300 220-2; ITU-R P.833; Callebaut and Van der Perre 2020.
- **Test:** two LoRa boards in a mid-dense and a dense stand at fixed distances.
- **Note:** this was the "biggest risk" in the 15 Oct deck.

## Task 5 – Non-AI rules vs a tiny ML gate on the capsule
- **Question:** Can simple features flag gunshots and chainsaws as well as a tiny ML model, at lower cost?
- **Compare:** hand-crafted features (energy above background, band ratios, onset, harmonicity) vs NanoEdge / int8 CNN.
- **Criteria:** detection rate vs false alarms per hour; RAM and flash; inference time and energy.
- **Sources:** Katsis et al.; Prince et al. 2019; Stowell 2022; Mesaros et al. 2016 (metrics); STM32 model zoo.
- **Test:** evaluate on the Katsis dataset and ESC-50 on a PC, then time on the MCU.

## Task 6 – Clip storage
- **Question:** What storage meets the retention policy at the lowest power and complexity?
- **Compare:** 16 MB NOR; 128 MB SPI NAND; microSD.
- **Criteria:** capacity under the retention policy (events × clip length); standby and write current; firmware complexity (ECC, bad blocks); cost and pins.
- **Sources:** Winbond W25Q128JV and W25N01GV datasheets; STM32 OCTOSPI documentation.
- **Test:** write throughput and current on the NUCLEO.

## Task 7 – Time sync for TDoA
- **Question:** Which method keeps capsules within the 100 µs sync target at the lowest energy?
- **Compare:** GNSS time pulse latching the audio sample counter vs LoRa beacon sync.
- **Criteria:** sync error (µs); energy; complexity; behaviour under canopy.
- **Sources:** u-blox MAX-M10S datasheet and integration manual; Knapp and Carter 1976; Rhinehart et al. 2020.
- **Test:** clap at the centre of a 30 m triangle; compare arrival times.

## Task 8 – What to send over LoRa per event
- **Question:** What uplink content lets the base classify and locate events within the duty-cycle limit?
- **Compare:** report only; log-mel patch; short ADPCM clip.
- **Criteria:** airtime under the duty cycle; base classification accuracy; events per hour per capsule.
- **Sources:** Semtech airtime calculator / SX1262 docs; ETSI EN 300 220-2; Stowell 2022.
- **Test:** airtime calculation plus base-classifier accuracy on downsampled dataset clips.

---

## Team split suggestion
Tasks 1, 2 and 3 split across the three team members cover every open question in the 10.23 deck (sampling, energy, range).

Full reading list: `claude/Capsule_Topics_and_Reading_List.md`.
