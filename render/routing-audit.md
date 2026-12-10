# Routing audit — fan-qwen4 (2026-12-10)

Method: read-only file analysis of `fan/fan.kicad_pcb` (s-expression parse) + `kicad-cli` netlist/DRC + geometric resistance/island computation. Audit script: `/tmp/audit/routing_audit.py` (volatile; re-derive from this report if needed). Board state verified before auditing: **0 errors / 0 unconnected / 92 warnings / 4 parity** re-measured 2026-12-10 11:31 UTC (`fan/fan-drc.json`). Board geometry parsed: 304 segments, 21 vias, 2 zones, 32 footprints — matches HANDOUT §0.2 exactly.

## Verdict summary

| # | Check | Result |
|---|---|---|
| 1 | Netlist parity (PCB vs schematic, pin-by-pin) | **PASS** — 122/122 pin-net assignments match, 0 one-sided entries |
| 2 | Voltage drop at budget currents | **PASS with notes** — worst load drop 77.5 mV (J6.2 @ +5 V, 0.9 A); all ≤ 100 mV |
| 3 | Via audit | **FAIL (one item)** — motor path = 1 series via carrying 1–2 A vs ≈1 A figure; HANDOUT §0.4 "parallel vias" claim is wrong |
| 4 | Antenna region | **PASS** — only the intended U1 pad-1/2 feed traces in the strip; no vias, no foreign pads |
| 5 | GND integrity | **PASS** — no unanchored islands on either layer; all pockets anchored to THT GND pads |

## 1. Netlist parity

Source: `kicad-cli sch export netlist fan/fan.kicad_sch -o /tmp/fan_qwen4.net` (regenerated 11:30 UTC) vs pad→net assignments parsed from the board file.

- Schematic: 26 nets, 122 component pins. PCB: 122 pinned pads. **Diff both directions: empty.** Every netlist pin appears on the same net in the board and vice versa.
- The DRC `--schematic-parity` 4 warnings are exclusively `extra_footprint` for H1–H4 (measured from `fan-drc.json → schematic_parity`), as documented.
- This hardens, and is consistent with, the earlier `gen_index.py` pad-count check (§0.9).

## 2. Voltage-drop table

Computed: R = ρ·L/(w·t), ρ = 1.724e-8 Ω·m (annealed copper, 20 °C, documented), t = 35 µm (1 oz), per-net minimum-resistance path pad-to-pad (Dijkstra over segment graph; vias ≈ 0 Ω but counted). Currents per HANDOUT budgets: fan ≤ 1 A, mist 0.3 A, motor 1–2 A, logic 0.9 A @ 5 V; 12 V branches assumed worst-case simultaneous 3.3 A (motor 2 + fan 1 + logic 0.3) — pessimistic, logic branch never sees motor current.

Source-to-load drops (worst path per load; min width on every path = 0.6 mm on power nets):

| Net | Source | Load | R | Path | Series vias | Budget I | Drop |
|---|---|---|---|---|---|---|---|
| /VBAT | J1.1 | F1.1 | 18.6 mΩ | 22.7 mm | 0 | 3.3 A | 61.5 mV |
| /FUSED_12V | F1.2 | U6.1 | 13.1 mΩ | 16.0 mm | 0 | 3.3 A | 43.3 mV |
| /+12V_IN | U6.2 | D2.1 | 24.4 mΩ | 29.7 mm | 0 | 3.3 A | 80.6 mV |
| /+12V_IN | U6.2 | F2.1 | 16.7 mΩ | 20.3 mm | 0 | 3.3 A | 55.0 mV |
| /+12V_IN | U6.2 | U3.1 (buck) | 10.7 mΩ | 13.1 mm | 0 | 3.3 A | 35.4 mV |
| /VIN12 | D2.2 | **J2.1 (fan)** | 35.5 mΩ | 43.2 mm | **2** | 1.0 A | 35.5 mV |
| /VIN12 | D2.2 | D1.2 (flyback) | 78.0 mΩ | — | 2 | (pulse only) | n/a |
| /VMOT | F2.2 | U4.1 | 21.1 mΩ | 25.8 mm | **1** | 2.0 A | 42.3 mV |
| /+5V | U3.3 | U1.37 (DevKit) | 23.4 mΩ | 28.5 mm | 1 | 0.9 A | 21.1 mV |
| /+5V | U3.3 | J5.1 (mist) | 47.0 mΩ | 57.3 mm | 1 | 0.9 A | 42.3 mV |
| /+5V | U3.3 | J6.2 (EXP) | 86.1 mΩ | 104.9 mm | 1 | 0.9 A | 77.5 mV |
| /+3V3 | U1.1 | U4.3 | 31.7 mΩ | 38.6 mm | 1 | 0.3 A | 9.5 mV |
| /+3V3 | U1.1 | U5.1 | 39.6 mΩ | 48.3 mm | 1 | 0.3 A | 11.9 mV |
| /+3V3 | U1.1 | J3.1/J4.1/J8.1 | 54.6–74.0 mΩ | — | 1 | 0.3 A | ≤ 22.2 mV |
| /+3V3 | U1.1 | C1.1 / J6.1 | 134–139 mΩ | 105–172 mm | 1–2 | 0.3 A | ≈ 40–42 mV |

Notes:
- Worst *load* drop is 77.5 mV (J6.2 EXP header on +5 V at the full 0.9 A budget; EXP actually carries ~0.1 A → ≈ 8.6 mV). Every functional load is ≤ 55 mV. No net approaches 1 % of rail voltage.
- The 78 mV /VIN12→D1.2 figure is the flyback-diode recirculation node, not a continuous-load path; the fan tap J2.1 is 35.5 mV.
- The 12 V chain J1→F1→shunt→U3.1 totals ≈ 42 mV at 3.3 A before the module-internal shunt/fuse resistance (off-board measurement, not board geometry).
- Width audit (measured): power nets 0.6 mm, GND 0.3 mm, all 19 signal nets 0.2 mm — exactly per §0.7, no outliers.
- Limitation: min-resistance path is a lower bound on path resistance and ignores current sharing through parallel copper; true node voltages need an SPICE/ND solve. Magnitudes are small enough that the simplification does not change any verdict.

## 3. Via audit

Vias by net (measured): /VIN12 = 2, /VMOT = 1, /+5V = 1, /+3V3 = 3, /GND = 1, remainder signal. All 0.6 pad / 0.3 drill.

| Path | Series vias | Current per via | vs ≈1 A figure (§0.4) |
|---|---|---|---|
| /VBAT, /FUSED_12V, /+12V_IN | **0** | — | fine |
| /VIN12 D2.2→J2.1 (fan) | **2, in series** | 1.0 A each | at the limit |
| /VMOT F2.2→U4.1 (motor) | **1** | **1–2 A** | **exceeded at motor ≥ 1 A** |
| /+5V U3.3→loads | 1 | ≤ 0.9 A | OK |
| /+3V3 | ≤ 2 | ≤ 0.3 A | OK |

**Correction to HANDOUT §0.4/§0.7:** "the VMOT path uses parallel vias" is false as routed. `/VMOT` contains exactly one via on the entire net, at (36.52, 28.5), F→B, and it is on the critical path; the full motor current (budget 1–2 A) passes through one 0.3 mm-drill via. The §0.4 figure (~1 A at 25 µm plating) is therefore exceeded whenever the NEMA17 draws more than ~1 A. Options if motor current is expected ≥ 1 A: re-place U4/F2 to open congestion and re-run `tools/reroute.sh` with wider vias, or accept and measure at build time. The fan path's two series vias each carry the full 1 A — at the limit, acceptable, not exceeded.

## 4. Antenna region

Region audited (measured definition; HANDOUT §0.9 strip "x 45–71.9, y < 0.2" is off-board, so the in-board equivalent x 45–71.9, y 0–2.5 was used — pad 1/2 row is at y = 1.45, pad half-width 0.85 mm):

- **Tracks in strip: 2, both intended feeds** — /+3V3 B.Cu 0.6 mm ending at U1 pad 1 (45, 1.45); /GND B.Cu 0.3 mm leaving U1 pad 2 (70.4, 1.45). No other track intersects the strip.
- **Vias in strip: 0.**
- **Foreign pads in strip: 0** (only U1 pads 1 and 2).
- **Pour:** GND F.Cu fill reaches y = 0.5 mm at its closest point within x 45–71.9 (board edge at y = 0); the antenna overhang itself is off-board (y < 0) where no copper exists.

Verdict: §0.4 limitation 3 ("in-board copper near U1 pads 1/2 was not constrained") is **moot in practice** — the only copper near the feed pads is the intended feed. Residual note: the F.Cu pour comes within 0.5 mm of the board edge under the antenna end; per Espressif guideline the keep-out matters for copper *under the antenna*, which is off-board here (user-approved overhang decision, §5). No action required.

## 5. GND integrity

Method: even-odd scanline rasterization of the saved zone fills at 0.25 mm grid + stamped GND tracks/vias/pads, 8-connected components per layer.

| Layer | Components | Anchoring |
|---|---|---|
| F.Cu | 3: main pour 3156 mm² (22 GND pads, 1 via); pocket 190 mm² at x 8.4–29.1, y 35.9–49.1; pocket 125 mm² at x 29.6–45.6, y 38.1–49.1 | Pocket 1 contains **U7.2**, pocket 2 contains **U5.2** — both THT pads reach the B.Cu main pour through the barrel. **No unanchored island.** |
| B.Cu | 2: main pour 3971 mm² (22 GND pads, 1 via); pocket 3.75 mm² at x 44.4–45.6, y 33.4–35.6 | Pocket contains **U1.27** (THT). **No unanchored island.** |

- Stitch infrastructure (measured): 73 GND trace segments + 1 GND via — consistent with §0.2's "pours plus stitch traces" description. (Refinement: the handout implies multiple stitch vias; there is exactly one GND net via.)
- Corroboration: fresh DRC reports 0 unconnected items, which independently proves every GND pad has copper connectivity.
- Caveats: the check uses the *saved* fill (pipeline filled at route end; commit `7292da8` re-verified DRC on this state) and a 0.25 mm raster — pockets below ~0.5 mm² could hide below resolution, but such slivers would be removed at fill by `min_thickness 0.25` handling. A GUI zone refill remains the definitive check (§0.5 step 1).

## Cross-checks and corrections to HANDOUT

1. §0.1 warning breakdown: measured 42 silk_over_copper + 28 lib_footprint_mismatch + 21 silk_overlap + **1 silk_edge_clearance** = 92. The handout names the last as "lib_footprint_issues" — wrong type, count unchanged.
2. §0.4 item 1 / §0.7: "the VMOT path uses parallel vias" — false as routed (one via; see §3 above).
3. §0.9 antenna strip coordinates: literal "y < 0.2" contains only off-board area; audit used the in-board band y 0–2.5 (documented above).
4. §0.2 "21 vias" — confirmed. §0.7 pad coordinates spot-checked (U1.1, U1.4, U1.12, J2.2, J5.3, Q1.3, R3.1) — all match. (R1's pins 1/2 are swapped relative to §0.7's listing order; positions {50.09, 51.91} at x = 64 are correct, only the pin-number labeling in §0.7 is inverted.)

## What this audit cannot prove (unchanged, §0.9)

Etch/plating/solder integrity, actual via plating thickness (the ~1 A figure is a documented rule-of-thumb-class estimate, not a measurement), socketed-module pin order, and true multi-path current sharing (min-resistance-path approximation). Residual risk concentrates in item 3: the single VMOT via at motor current ≥ 1 A.

## Reproduction

```
cd .../fan-qwen4/fan
kicad-cli pcb drc fan.kicad_pcb --format json --severity-all --schematic-parity --all-track-errors   # no stdout redirect
kicad-cli sch export netlist fan/fan.kicad_sch -o /tmp/fan_qwen4.net
python3 /tmp/audit/routing_audit.py    # script content = this session's bash heredoc; re-derive if /tmp cleared
```