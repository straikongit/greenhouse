# greenhouse — new project (structure prepared 2026-12-09)

This directory is a fresh KiCad project copied from `../fan/` (design state at
commit `3c97301` / `30a5761`). The `fan/` directory is left untouched as the
reference baseline.

## Contents

| File | Provenance | Change made |
|---|---|---|
| `greenhouse.kicad_pro` | copy of `fan/fan.kicad_pro` | internal `meta.filename` and top-level sheet name set to `greenhouse` |
| `greenhouse.kicad_sch` | copy of `fan/fan.kicad_sch` | none |
| `greenhouse.kicad_pcb` | copy of `fan/fan.kicad_pcb` | none (still 45×35 mm routed fan-controller board) |
| `greenhouse.kicad_sym` | copy of `symbols/fan_qwen4.kicad_sym` (identical to the registered lib in `~/.pi/kicad-symbols/`, verified by diff) | none |
| `sym-lib-table` | new | lib name kept as `fan_qwen4` (schematic lib_ids depend on it); uri points at the local `greenhouse.kicad_sym` so the project is self-contained |

Not copied: `fan.kicad_prl` (local UI state), `.history/`, `~*.lck` lock files.
`greenhouse.kicad_prl` in this directory was generated fresh (default settings) by
the `kicad-cli` verification run, not copied from `fan/`.

## Not done yet (implementation starts in a new thread)

- No features implemented: no rescale to 90×60 mm, no new symbols, no schematic or
  PCB edits. The copied board is the old 45×35 fan controller as-is.
- All design decisions live in `../HANDOUT.md` (Phase 0 closed; Phases 1–6 open).
- First verification in the implementation thread: open the project in KiCad and
  confirm the `fan_qwen4` symbol library resolves via the local `sym-lib-table`.
- Verification note (measured 2026-12-09): `kicad-cli sch erc` reports "Failed to
  load schematic" identically on this copy AND on the untouched `fan/` baseline —
  an environment quirk of the CLI on this machine, not copy corruption. Copy
  integrity was instead confirmed by SHA-256 (sch, pcb, sym identical to source)
  and a diff of the .kicad_pro (only the two intended filename/name edits).
  Use the Konnect toolset (`run_erc`) or the KiCad GUI for schematic checks.