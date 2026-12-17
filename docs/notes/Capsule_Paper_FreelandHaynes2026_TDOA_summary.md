# Paper summary: Freeland-Haynes et al. 2026, "A fully automated framework for acoustic identification and localization of terrestrial wildlife at scale" (Communications Biology 9:975, doi 10.1038/s42003-026-09949-5)

## What it is
- 61 GPS-AudioMoth recorders (36 on a 50 m 6×6 grid + 25 at the centres of the squares), 6.25 ha forest in Pennsylvania; plus a 3×3 / 50 m loudspeaker test.
- No radio network at all. Each node records to SD on its own; the cards are collected and everything runs offline in Python (OpenSoundscape v0.10.2). Code: github.com/louisfh/loca_manuscript.

## Timing ("communication" = GPS only)
- GPS add-on feeds NMEA RMC (absolute time) + PPS into the AudioMoth. Firmware logs, for every PPS edge, the UTC time and the sample count/offset into a metadata file.
- In post-processing, each file is resampled to exactly 48 000 samples per GPS second, which removes both clock offset and sample-rate drift. Only occasional GPS fixes needed.
- SD write latency can overflow the audio buffer; they detect overflows during resampling (none happened).
- Recorder positions measured with RTK GNSS to ~20 cm; position error carries straight into the location error.

## Pipeline
1. Sync and resample (above).
2. CNN (ResNet50, ImageNet weights) on 4 s spectrogram windows, threshold logit 0 → 1/0 detection per window per recorder.
3. Candidate sets: every detecting recorder becomes a reference; the set = it + all detecting recorders within max_receiver_dist (150 m). Sets overlap on purpose.
4. TDOA vs reference only (n−1 values): GCC with PHAT weighting, species bandpass, lag limited to max_receiver_dist / c. Drop pairs with cross-correlation < cc_threshold (0.01).
5. Location: closed-form Bancroft (GPS) algorithm, needs ≥ min_n_receivers = 4 (2-D). Reject if RMS of TDOA residuals × c > 5 m (residual_rms_threshold 0.0146 s).
6. DBSCAN (eps 5 m, minPts 3) across all set estimates of the same class and window; cluster means = sources. Also separates several simultaneous singers.

## Results
- Loudspeaker: 99 % of estimates within 5 m, mean error 1.14 m; recall only 34 % of windows with ≥ 1 s of song; speaker at the array edge never localized (edge effect).
- Forest: spatial pattern matches expert spot-mapping (Ripley's cross-K above 99 % / 93 % of null sims).

## Relevance to Capsule
- Supports GNSS on every capsule: PPS + sample counting gives sub-ms sync without any radio timing.
- Same chain fits the master: per-slave GNSS-timestamped snippet → GCC-PHAT → Bancroft → residual gate → DBSCAN over the 3 masters' estimates.
- Their accuracy needs 50 m spacing and ≥ 4 receivers; at 300 m only loud sources (chainsaw, gunshot) will reach 4 capsules. Expect low recall and edge effects at the grid boundary.
- Plan for: PPS timer-capture of ADC sample index, metadata per second, buffer-overflow flag, surveyed capsule positions.
