# tools/ — Freerouting auto-route pipeline

Permanent, scriptable auto-routing for `greenhouse/greenhouse.kicad_pcb` (folder consolidated 2026-12-11; was `fan/fan.kicad_pcb`). Adopted 2026-12-10
after hand-routing stalled at 59 DRC errors (restore point: git `1e0b000`).

## Result state (measured 2026-12-10, project board)

- 0 DRC errors, 0 unconnected items, schematic parity pass (4 warnings =
  mounting holes H1–H4, intentional extra footprints).
- 92 cosmetic warnings: silk_overlap 21, silk_over_copper 42,
  lib_footprint_mismatch 28, lib_footprint_issues 1 (pre-existing since Phase 4).
- Widths: power nets (`/+12V_IN /+5V /+3V3 /VIN12 /VMOT /VBAT /FUSED_12V`) 0.6 mm,
  GND 0.3 mm, signals 0.2 mm. 21 vias, pad 0.6 / drill 0.3 mm.
- GND: no dedicated pour islands — Freerouting routes GND traces (0.3 mm) that
  stitch two full-connect GND pours (F.Cu + B.Cu, solid pad connection).

## Files

| File | Role |
|---|---|
| `freerouting-cli` | Freerouting CLI v2.6.0 linux-x64 native binary (bundles its own runtime; **no Java needed**). 53 MB, gitignored. |
| `fan_route.rules` | Per-class widths. Design name `fan_route` must match the DSN file stem. |
| `strip_export.py` | Strip tracks/vias/zones, shrink Edge.Cuts 0.5 mm, export DSN. |
| `import_pour.py` | Import SES (additive — input must be stripped), add GND pours, fill. |
| `reroute.sh` | Orchestrates the full pipeline + DRC gate. |

## Running

```bash
cd <project>/tools
./reroute.sh                 # output in tools/out/ (gitignored)
# review tools/out/fan_route_final-drc.json, then install:
cp out/fan_route_final.kicad_pcb ../greenhouse/greenhouse.kicad_pcb
```

Re-installing the binary (if lost — `/tmp` copies are volatile):

```bash
mkdir -p /tmp/fr && cd /tmp/fr
curl -LO https://github.com/freerouting/freerouting/releases/download/v2.6.0/freerouting-cli-2.6.0-linux-x64.tar.gz
tar xzf freerouting-cli-2.6.0-linux-x64.tar.gz
cp freerouting-cli <project>/tools/freerouting-cli && chmod +x <project>/tools/freerouting-cli
```

(Asset name may drift between releases — check the releases page for the
linux-x64 CLI asset. The binary is a native ELF, not a jar.)

## Why the pipeline looks like this (measured facts)

1. **Shrunk routing outline (0.5 mm).** Freerouting 2.6.0 does not enforce
   copper-to-edge clearance while routing (freerouting/freerouting#558, open;
   `--router.copper_to_edge_clearance_um=5000` was verified to have zero effect
   on geometry). Shrinking Edge.Cuts by 0.5 mm before DSN export forces the
   router to keep clear; the final board keeps the real outline. Safe because
   the closest pad to the edge is 0.95 mm (U1 pads 1/2). Without this, +3V3
   routed 0.334 mm from the top edge and shorted U6 pad 1.
2. **Widths via `.rules`, not the DSN.** KiCad's DSN export drops trace widths.
   Rules format: quoted class name, nets as direct arguments, widths in µm
   (`200.0` = 0.2 mm), `(circuit (use_layer F.Cu B.Cu))`. Wrong syntax is
   silently ignored (everything routes at default width).
3. **`.kicad_pro` passed to `-de`** supplies hole clearance (250 µm) and min
   track width; the DSN carries neither.
4. **GND stays in the autoroute.** Excluding it (`ignore_net_classes=PGND`)
   leaves the pours disconnected → 3 unconnected zone-island errors. Routing GND
   at 0.3 mm lets Freerouting stitch the pours; 0 unconnected.
5. **`ImportSpecctraSES` is additive** — always import into a stripped board.
6. **KiCad 10 parser rejects** `(zone_connect 2)`, `(connect_pads full)`,
   `(island_removal_mode 0)`; use `SetPadConnection(ZONE_CONNECTION_FULL)` /
   `SetIslandRemovalMode(0)` in memory. `SHAPE_POLY_SET.Append` segfaults —
   zones are text-inserted, then filled with `ZONE_FILLER`.
7. **`kicad-cli pcb drc`** must not have stdout redirected into the report;
   it writes `<board>-drc.json` next to the board. Verify `LoadBoard` is not
   `None` before trusting results (a failed load re-reads a stale JSON).

## Known limitations (open items)

- **Via size 0.6/0.3 mm**, not the handout's intended 0.8/0.4. Widening was
  tested and rejected by DRC: all vias → 55 errors; power vias only → 20;
  even a single VMOT via → 6 (board congestion). At 0.3 mm drill / 25 µm
  plating a via carries ≈1 A; the VMOT path uses multiple vias in parallel.
  If the fan draws more than ~1 A, re-place components and re-run (Option D).
- **Solid pad connections** (no thermal relief) — thermal relief starved in
  congested areas during testing. Harder to hand-solder THT pads.
- **Antenna keepout not honored** by Freerouting (in-board copper near U1
  pads 1/2 was not constrained); check before assembly if the antenna matters.
- **92 cosmetic warnings** remain (silk + lib mismatch); none affect manufacture.
- Hand-routing state preserved at git `1e0b000`; this pipeline replaces it.