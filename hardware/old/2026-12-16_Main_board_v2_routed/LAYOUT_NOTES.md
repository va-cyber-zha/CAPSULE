# Capsule main board v2 - layout notes (2026-12-12)

- Board: 100 x 80 mm, 4 layers, JLC04161H-7628, 4 x M3 holes, all parts on the top side.
- L1 signals + GND pour, L2 solid GND, L3 +3V3 plane with a VBAT_LTE island under the LTE socket, L4 signals + GND pour.
- DRC (KiCad 10.0.9): 0 violations, 0 unconnected, schematic parity clean. ERC: 0 violations.
- Routing was done by a grid autorouter (generator/pcb). Check before ordering:
  1. Socket positions J5/J6/J7 against the real breakout outlines (not available when this was laid out).
  2. Buck switch nodes /SW_5V (15 mm) and /SW_LTE (22 mm) are longer than they should be - shorten by hand.
  3. USB D+/D- are routed as two single tracks (36.0 / 37.4 mm), fine for full-speed, not a tuned pair.
- Schematic changes made during review: D5 (diode-OR on the 5 V buck output), F1 footprint 1206 -> 1812 with a >=24 V part,
  net-class patterns fixed to match the real net names, LTE_PWR minimum width 0.4 mm (neck-down at IC pins).
