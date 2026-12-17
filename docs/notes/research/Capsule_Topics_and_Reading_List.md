# Capsule – Topics to Understand and Reading List (25 Oct 2026)

Built from the 10.23 Comparative Review deck. Each topic says why it matters for Capsule, then trusted sources (manufacturer, standard, university, peer-reviewed). Paywalled items (ISO, IEEE) via the Ilia State library.

**Reading order:** first 6 → 5 → 8 → 9 (settles the 48 kHz question); then 4 → 3 → 1 → 2 (settles the energy question); then 10, 11, 13 (related work and methods).

---

## 1. PDM microphones and sigma-delta conversion
Why: how the T5838 turns sound into a 1-bit stream; why the board has no analog front end.
- [Understanding PDM Digital Audio](https://www.ap.com/download/understanding-pdm-digital-audio-2) — Audio Precision
- [More about PDM](https://www.ap.com/technical-library/more-about-pdm/) — Audio Precision
- [UT Austin EE 445S, Lecture 10: Data Conversion](https://users.ece.utexas.edu/~bevans/courses/rtdsp/lectures/10_Data_Conversion/index.html) — sigma-delta, oversampling

## 2. CIC decimation filters
Why: what the ADF does to turn ≈3 MHz of bits into 16/48 kHz samples (rate = PDM clock ÷ decimation).
- [Lyons – A Beginner's Guide to CIC Filters (PDF)](https://mycourses.aalto.fi/pluginfile.php/1285406/mod_folder/intro/CIC_digital_filters-Lyons.pdf)
- [Understanding Cascaded Integrator-Comb Filters (updated)](https://www.dsprelated.com/showarticle/1337.php) — Lyons, DSPRelated

## 3. STM32U3 ADF, sound activity detector (SAD), Stop modes
Why: decides whether always-on listening is cheap (AAD) or expensive (ADF in Stop 1). Deck finding: ADF runs in Stop 0/1, not Stop 2.
- [STM32U3C5 product page](https://www.st.com/en/microcontrollers-microprocessors/stm32u3c5vi.html) — reference manual (ADF, PWR chapters) and datasheet under Documentation. **Primary source.**
- [AN5795 – Sound capture with MDF on STM32U5](https://www.st.com/resource/en/application_note/an5795-sound-capture-with-multifunction-digital-filter-on-stm32u5-series-stmicroelectronics.pdf) — the ADF is a single-filter version of the same block
- [ST Community – Definitive guide to PDM mics with MDF/ADF](https://community.st.com/stm32-mcus-embedded-software-32/definitive-guide-for-interfacing-pdm-microphones-with-mdf-adf-167500)
- [AN6051 – Migrating STM32L4 → STM32U3](https://st.com/resource/en/application_note/an6051-migrating-from-stm32l4-and-stm32l4-to-stm32u3-mcus-stmicroelectronics.pdf)
- [ST Wiki – Introduction to low power with STM32](https://wiki.st.com/stm32mcu/wiki/Introduction_to_Low_power_with_STM32)
- [ST Community – Measuring and reducing current on STM32U3](https://community.st.com/stm32-mcus-60/how-to-measure-and-reduce-current-consumption-on-stm32u3xx-devices-using-power-examples-167588)

## 4. T5838 microphone: modes, AAD wake, mode-switch time
Why: LP (120 µA), HQ (310 µA), ultrasonic (500 µA) modes; AAD at ≈20 µA; ≈3.5 ms mode switch, so the onset is captured at 16 kHz.
- [T5838 datasheet DS-000383 v1.0](https://www.mouser.lt/catalog/specsheets/TDK_DS-000383-T5838-v1.0.pdf) — check the [TDK product page](https://invensense.tdk.com/products/T5838) for a newer revision
- [TDK SmartSound presentation](https://invensense.tdk.com/wp-content/uploads/2022/03/ACT2022-SmartSound-Presentation.pdf) — how AAD works

## 5. Sampling, Nyquist and aliasing
Why: the 48 kHz argument (23.6 kHz content needs > 47.2 kHz).
- [DSP First, Ch. 4 – Sampling and Aliasing](https://dspfirst.gatech.edu/chapters/04samplin/overview.html) — Georgia Tech

## 6. Lossy codecs (why the YouTube 23.6 kHz reading is suspect)
Why: YouTube audio is lossy and usually low-passed around 16–20 kHz. The analyser probably ran at the browser's 48 kHz, so 23.6 kHz sits at its 24 kHz axis limit.
- [IETF – RTP payload format for Opus](https://datatracker.ietf.org/doc/html/draft-ietf-payload-rtp-opus) — defines the bandwidths; fullband = 20 kHz
- [Opus overview](https://en.wikipedia.org/wiki/Opus_(audio_format)) — Wikipedia, orientation only

## 7. Spectrograms and STFT trade-offs
Why: window length trades time resolution against frequency resolution; you need this to turn "observed by eye" into measurements.
- [J. O. Smith – Spectral Audio Signal Processing](https://ccrma.stanford.edu/~jos/sasp/) — free Stanford CCRMA book. Start with [Classic Spectrograms](https://ccrma.stanford.edu/~jos/sasp/Classic_Spectrograms.html) and [Time-Frequency Displays](https://ccrma.stanford.edu/~jos/sasp/Time_Frequency_Displays.html)

## 8. Outdoor sound propagation: distance, air absorption, foliage
Why: sets acoustic detection range and how much high-frequency content reaches a capsule at 100–500 m.
- [ISO 9613-1 – Absorption of sound by the atmosphere](https://www.iso.org/standard/17426.html) — standard
- [IOA – Sound propagation through forests and tree belts](https://www.ioa.org.uk/node/1211)
- [Attenborough – Introduction and review of related research problems (IOA PDF)](https://www.ioa.org.uk/system/files/publications/K%20ATTENBOROUGH%20INTRODUCTION%20AND%20REVIEW%20OF%20RELATED%20RESEARCH%20PROBLEMS.pdf)
- [Sound propagation in woodland](https://oro.open.ac.uk/56924) — Open University
- [Reflection and transmission of sound by vegetation – a review](https://acoustics.ac.uk/reflection-and-transmission-of-sound-by-vegetation-a-review/)

## 9. Gunshot acoustics: muzzle blast vs supersonic shock wave
Why: the broadband high-frequency "stripe" comes mostly from the shock wave; it changes with distance and direction.
- [Maher – Acoustical characterization of gunshots, IEEE SAFE 2007 (paper)](https://exponent.montana.edu/rmaher/publications/maher_ieeesafe_0407_109-113.pdf) and [slides](https://nios.montana.edu/rmaher/publications/maher_ieeesafe_0407_prezo.pdf)
- [Maher – IEEE DSP Workshop 2006](https://www.montana.edu/rmaher/publications/maher_ieeedsp_0906_257-261.pdf)

## 10. Gunshot detection in forests, low-power devices, datasets
Why: the closest prior work to Capsule; cite it in the comparison.
- [Katsis et al. – Automated detection of gunshots in tropical forests using CNNs](https://eprints.soton.ac.uk/468267) — Ecological Indicators, open access
- [Tropical forest gunshot dataset](https://data.mendeley.com/datasets/x48cwz364j/3) — Mendeley; 8 kHz AudioMoth recordings
- [Prince et al. 2019 – Deploying acoustic detection algorithms on low-cost, open-source sensors](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC6387379/) — Sensors; gunshot detection running on the AudioMoth
- [Hill et al. 2018 – AudioMoth](https://eprints.soton.ac.uk/416402) — Methods in Ecology and Evolution
- ESC-50 environmental sound dataset (chainsaw and other classes) — search "karolpiczak ESC-50" on GitHub

## 11. Detection without AI, and how detectors are scored
Why: features (energy above background, band-energy ratios, onset/spectral flux, harmonicity) and metrics (detection rate vs false alarms per hour).
- [Stowell 2022 – Computational bioacoustics with deep learning: a review and roadmap](https://peerj.com/articles/13152) — PeerJ
- [Mesaros, Heittola, Virtanen 2016 – Metrics for sound event detection](https://www.mdpi.com/2076-3417/6/6/162) — Applied Sciences
- [DCASE – Metrics explained](https://dcase.community/challenge2017/metrics)
- [sed_eval toolbox](https://pypi.org/project/sed_eval/0.2.0)

## 12. TinyML on STM32
- [STM32 model zoo](https://stm32ai.st.com/model-zoo/) — ST; audio event detection models and deployment scripts

## 13. TDoA localization and time-delay estimation
Why: cross-correlation and GCC-PHAT; timing resolution depends on sample rate and signal bandwidth. This is the real argument for or against 48 kHz in localisation.
- [Rhinehart et al. 2020 – Acoustic localization of terrestrial wildlife](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC7381569/) — Ecology and Evolution; best single overview
- Knapp and Carter 1976, *The generalized correlation method for estimation of time delay*, IEEE Trans. ASSP — original GCC-PHAT paper (IEEE Xplore)

## 14. GNSS timing (time pulse, sample-counter latch)
- [u-blox MAX-M10S datasheet](https://content.u-blox.com/sites/default/files/MAX-M10S_DataSheet_UBX-20035208.pdf)
- [MAX-M10S integration manual](https://www.mouser.lt/pdfDocs/MAX-M10S_IntegrationManual_UBX-20053088-2.pdf) — timepulse and power-save sections

## 15. LoRa: regulation, airtime, forest range
- [ETSI EN 300 220-2 V3.1.1](https://www.etsi.org/deliver/etsi_en\300200_300299\30022002\03.01.01_60\en_30022002v030101p.pdf) — duty cycle and power per sub-band
- [SX1262 – Recommendations for best performance](https://cdn.sparkfun.com/assets/f/f/b/4/2/SX1262_AN-Recommendations_for_Best_Performance.pdf) — Semtech app note, SparkFun mirror
- [Semtech LoRa calculator](https://forum.lora-developers.semtech.com/t/lora-calculator-online-and-standalone/1553) — airtime
- [LoRa physical layer evaluation for point-to-point links](https://arxiv.org/pdf/1909.08300) — arXiv
- [Characterizing foliage influence on LoRaWAN path loss](https://openaccess.uoc.edu/bitstream/10609/148567/1/Characterizing_Foliage_Influence_on_LoRaWAN_Pathlo.pdf)
- Callebaut and Van der Perre, IEEE IoT Journal 2020 — the forest path-loss model behind the range numbers (IEEE Xplore)

## 16. Clip storage: NOR vs SPI NAND
Why: the 16 MB → 128 MB proposal; NAND needs ECC and bad-block management.
- [Winbond W25N01GV datasheet](https://www.mouser.com/catalog/specsheets/Winbond%20Electronics%20Corporation_08-25-2025_W25N01GV.pdf)
- [Winbond W25N product page](https://winbond.com/hq/product/code-storage-flash/qspi-nand/w25n-gv/)

## 17. Comparison method (seminar guidance)
Why: the G3 / Stukach table needs a source for every important cell, like-for-like rows (acoustic range ≠ radio range), and "unknown" instead of "probably".
- Seminar 1 – Conducting Effective Research (EE490A, Week 5), slides 8–9 and 13
