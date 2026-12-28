# Capsule_HW_v3

Main board v3 and the three radio breakouts (LoRa v2, HaLow v2, LTE v2), KiCad 10, 2026-12-17. **Nothing has been ordered.**

Start here:
1. `docs/01_Review_report.md` — status of every finding, calculations, open items. Read section 2 first.
2. `docs/02_Design_rules_stackup_critical_points.md` — rules, stack-up and critical points for each board.
3. `docs/Capsule_HW_v3_viewer.html` — open in any browser (phone or desktop): assembly with exploded view, each board, copper layers, status.

Projects: open `<board>/<name>.kicad_pro`. All four use the shared library in `lib/` through `${KIPRJMOD}/../lib`, so keep the folder structure.

| Folder | Project file | Fabrication files |
|---|---|---|
| `main_v3/` | `capsule_main_v3.kicad_pro` | `main_v3/fab/` |
| `lora_v2/` | `capsule_lora_v2.kicad_pro` | `lora_v2/fab/` |
| `halow_v2/` | `capsule_halow_v2.kicad_pro` | `halow_v2/fab/` |
| `lte_v2/` | `capsule_lte_v2.kicad_pro` | `lte_v2/fab/` |
| `panel/` | `capsule_breakouts_panel.kicad_pro` (board only) | `panel/fab/` |

Each `fab/` holds `*_gerbers_JLCPCB.zip` (Gerbers + drill), `*_BOM.csv`, `*_placement.csv`, `*_schematic.pdf`, `*_pcb_layers.pdf` and a STEP model.

**The new breakouts fit main v3 only. The old rev A / V0.0.3 breakouts are OBSOLETE — do not plug them into main v2 or v3** (the old HaLow board shorts the supply).

Order settings when the open items are closed: 4 layers, 1.6 mm, JLC04161H-7628, ENIG, 1 oz outer copper, tented vias.

**21 Dec 2026 — LoRa v2.1:** the LoRa board was re-laid out (same pin-out, outline and holes; main v3 unchanged). Read `lora_v2/REVISION_2026-12-21.md`. Its old fab files are in `lora_v2/archive_pre_rev/`. The `panel/` still holds old LoRa and HaLow copies: rebuild it before ordering.
