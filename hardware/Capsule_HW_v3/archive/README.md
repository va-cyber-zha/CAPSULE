# archive — nothing in here is needed to build or order the boards

- `generator_v2_OBSOLETE/` — the Python generator that produced capsule_main_v2. It no longer matches anything. Do not run it.
- `toolchain_v3/` — the scripts that produced the v3 schematics and layouts on 2026-12-17 (schematic generator, grid router, panel builder, checks).
  They are kept only so that the work can be audited. **The KiCad files are the source of truth from now on: edit them directly.**
  Re-running these scripts would overwrite manual edits, and the paths inside them point at the workspace they were written in.
- `old_breakouts_README_OBSOLETE.md` — README of the superseded communication boards, marked obsolete.
  The original files on your PC were not modified; mark or move them yourself.
