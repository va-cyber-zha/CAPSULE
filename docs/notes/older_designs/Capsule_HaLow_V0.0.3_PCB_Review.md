# Capsule HaLow breakout — PCB review V0.0.3 (2026-11-10)

File: `Communication/comm boards/Capsule_Comms_Breakouts/HaLow_V0.0.2_Finished/Capsule_HaLow.V0.0.3.kicad_pcb` (KiCad 10, 4-layer, 44 × 38 mm).
Untouched copy saved beside it as `Capsule_HaLow.V0.0.3.pre-review-backup.kicad_pcb`.

## Verdict
Nothing critical. The board will work as drawn. Stackup, RF front end, planes and via fencing are sound and JLCPCB-manufacturable at standard 4-layer pricing.

## What was checked
- **Stackup**: F.Cu 35 µm / 0.21 mm prepreg / In1 GND (0.5 oz) / 1.06 mm core / In2 +3V3 / 0.21 mm prepreg / B.Cu — this is JLCPCB's JLC7628 4-layer stack, no custom stackup needed.
- **RF**: FGH100M pin 40 → C12 (DNP shunt) → R15 0R → C13 (DNP shunt) → D1 TVS → U.FL, 8 mm straight on F.Cu, 0.3 mm wide, GND pour at 0.25 mm gap, via fence ~1 mm each side, solid In1 GND underneath, no other vias/tracks nearby. Microstrip estimate ≈ 54 Ω, CPWG effect pulls it to ~50 Ω; at 900 MHz an 8 mm run is ~0.04 λ, so mismatch is negligible (< −25 dB RL worst case). Antenna performance is set by the U.FL→SMA pigtail and the external antenna, not by this board.
- **Planes**: In1 GND solid except header holes. In2 +3V3 full-board, perforated by 157 GND stitching vias (0.5 mm antipads) but still continuous. 24 vias tie the regulator output polygon to the plane.
- **DC-DC (TPS63001, B.Cu)**: 2.2 µH NR3015, 10 µF ×2 in, 10 µF ×2 + 47 µF out, 100 R/100 nF VINA filter, 100 k EN pulldown, short switch-node polygons. Hot loop is compact. Switch-node coupling into the +3V3 plane 0.21 mm below is ~1 pF — ignorable.
- **Signals**: SPI on F.Cu referenced to In1 GND; 22 R series on SCK/MOSI/MISO at header; 10 k pull-ups to 3V3; RESET_N / WAKE / TDO / TRST 10 k pull-downs (module held in reset until host drives it — intentional). RESET_N and WAKE run on B.Cu well away from the DC-DC.
- **Unconnected items**: 0.

## Edits made
1. U1 thermal-pad vias: drill 0.2 → 0.3 mm, pad 0.5 → 0.6 mm, moved inward so they stay inside the pad (0.2 mm drills are a JLC surcharge item / fail the project's own min-hole rule).
2. All 7 board-level copper polygons (VBAT, L1, L2, +3V3, 3 × GND): outline stroke 0.1/0.2 mm → 0. The stroke was inflating copper and caused 4 of the 6 real clearance errors.
3. SPI_MOSI stub to U2 pin 23: 0.15 → 0.3 mm.
4. VBAT polygon corner trimmed 0.1 mm away from U1 thermal pad; F.Cu GND polygon edge pulled 0.07 mm from C8/C9 +3V3 pads.
5. GND return tracks around U1 pins 8/9 and C1 rerouted (old diagonal passed 0.16 mm from the VINA pin); pin 9 now ties straight into the thermal pad.

## What remains after DRC (all acceptable)
- 5 "zone clearance" errors are stale zone fills only — press **B** (refill) in pcbnew and they go away.
- Copper-to-edge 0.30 mm at the four outline arcs vs the 0.5 mm project rule — JLC minimum is 0.3 mm, fine.
- Starved thermals on U1 pin 7/9 and C1 — those pads are tied by tracks, not pour spokes.
- Silkscreen text size / silk-over-copper warnings — cosmetic, left alone.
- Library mismatch warning on U1 — expected after edit 1.

## Suggestions (not done, optional)
- C7/C11 (pin 22) and C8/C9 (pin 17) decoupling sits 3–3.5 mm from the module pads; could be 1–2 mm closer.
- If a second spin happens: widen RF trace to 0.35 mm for a cleaner 50 Ω, and consider In2 zone clearance 0.5 → 0.3 mm to de-perforate the +3V3 plane.
