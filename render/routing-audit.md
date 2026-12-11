# Routing audit — fan-qwen4 (2026-12-10, rev. 2 — post fan tacho/PWM change)

Method: read-only file analysis of `greenhouse/greenhouse.kicad_pcb` (s-expression parse) + `kicad-cli` netlist/DRC + geometric resistance/island computation. Audit script: `/tmp/audit/routing_audit.py` (volatile; re-derive from this report if needed). Supersedes rev. 1 (2026-12-10 11:31 UTC, pre-change state at git `7292da8`).

Board state verified before auditing: **0 errors / 0 unconnected / 101 warnings / 4 schematic-parity** re-measured 2026-12-10 14:13 UTC (`fan/fan-drc.json`; folder consolidated 2026-12-11 — the same board now lives at `greenhouse/greenhouse.kicad_pcb`, byte-identical; current DRC report: `greenhouse/greenhouse-drc.rpt`). Board geometry parsed: **347 segments, 19 vias, 2 zones, 34 footprints** — matches HANDOUT §0.11 exactly (change committed at `9d502af`, HEAD `502aa42`).

## Verdict summary

| # | Check | Result |
|---|---|---|
| 1 | Netlist parity (PCB vs schematic, pin-by-pin) | **PASS** — 128/128 pin-net assignments match, 0 one-sided entries |
| 2 | Voltage drop at budget currents | **PASS with notes** — worst load drop 77.5 mV (J6.2 @ +5 V, 0.9 A); all ≤ 100 mV |
| 3 | Via audit | **FAIL (one item, unchanged)** — motor path = 1 series via carrying 1–2 A vs ≈1 A figure. Fan path improved: 2 series vias → 1 |
| 4 | Antenna region | **PASS** — only the intended U1 pad-1/2 feeds in the strip; no vias, no foreign pads |
| 5 | GND integrity | **PASS** — no unanchored islands on either layer; all pockets anchored to THT GND pads |

## 1. Netlist parity

Source: `kicad-cli sch export netlist greenhouse/greenhouse.kicad_sch -o /tmp/fan_qwen4.net` (regenerated 14:12 UTC, post-change) vs pad→net assignments parsed from the board file.

- Schematic: 29 wired nets, 109 component pins + 19 no-connect pseudo-nets. PCB: same 128 assignments. **Diff both directions: empty.** Every netlist pin appears on the same net in the board and vice versa.
- New nets confirmed: `/FAN_TACH` = J2.3 + R7.1 + U1.9 (3 pads); `/FAN_PWM` = J2.4 + R8.2 (2); `/FAN_PWM_GPIO` = R8.1 + U1.20 (2); R7.2 joins `/+3V3` (12 pads now). U1 pads 9/20 left the no-connect set (20 → 19 NC flags incl. J6.4, U7.5).
- Cross-check independent of the audit script: `render/net-index.md` (regenerated same session) matches the netlist pad-for-pad on all 29 nets, 109/109, 0 mismatches.
- The DRC `--schematic-parity` 4 warnings are exclusively `extra_footprint` for H1–H4, as documented.

## 2. Voltage-drop table

Computed: R = ρ·L/(w·t), ρ = 1.724e-8 Ω·m (annealed copper, 20 °C, documented), t = 35 µm (1 oz), per-net minimum-resistance path pad-to-pad (Dijkstra over segment graph; vias ≈ 0 Ω but counted). Currents per HANDOUT budgets: fan ≤ 1 A (fan resolves at 0.17 A documented, §0.10 — the 1 A figure is kept as a conservative bound), mist 0.3 A, motor 1–2 A, logic 0.9 A @ 5 V; 12 V branches assumed worst-case simultaneous 3.3 A (motor 2 + fan 1 + logic 0.3) — pessimistic, the logic branch never sees motor current.

Source-to-load drops (worst path per load; min width on every path = 0.6 mm on power nets):

| Net | Source | Load | R | Path | Series vias | Budget I | Drop |
|---|---|---|---|---|---|---|---|
| /VBAT | J1.1 | F1.1 | 18.6 mΩ | 22.7 mm | 0 | 3.3 A | 61.5 mV |
| /FUSED_12V | F1.2 | U6.1 | 13.1 mΩ | 16.0 mm | 0 | 3.3 A | 43.3 mV |
| /+12V_IN | U6.2 | D2.1 | 24.4 mΩ | 29.7 mm | 0 | 3.3 A | 80.6 mV |
| /+12V_IN | U6.2 | F2.1 | 16.7 mΩ | 20.3 mm | 0 | 3.3 A | 55.0 mV |
| /+12V_IN | U6.2 | U3.1 (buck) | 10.7 mΩ | 13.1 mm | 0 | 3.3 A | 35.4 mV |
| /VIN12 | D2.2 | **J2.1 (fan)** | 34.8 mΩ | 42.4 mm | **1** | 1.0 A (0.17 A actual) | 34.8 mV (5.9 mV actual) |
| /VIN12 | D2.2 | D1.2 (flyback) | 82.2 mΩ | 100.2 mm | 1 | (pulse only) | n/a |
| /VMOT | F2.2 | U4.1 | 21.1 mΩ | 25.8 mm | **1** | 2.0 A | 42.3 mV |
| /+5V | U3.3 | U1.37 (DevKit) | 23.4 mΩ | 28.5 mm | 1 | 0.9 A | 21.1 mV |
| /+5V | U3.3 | J5.1 (mist) | 47.0 mΩ | 57.3 mm | 1 | 0.9 A | 42.3 mV |
| /+5V | U3.3 | J6.2 (EXP) | 86.1 mΩ | 104.9 mm | 1 | 0.9 A | 77.5 mV |
| /+3V3 | U1.1 | U4.3 | 28.6 mΩ | — | ≤2 | 0.3 A | 8.6 mV |
| /+3V3 | U1.1 | U5.1 | 36.6 mΩ | — | ≤2 | 0.3 A | 11.0 mV |
| /+3V3 | U1.1 | **R7.2 (new, tach pull-up)** | 31.4 mΩ | — | ≤2 | 0.3 A | 9.4 mV |
| /+3V3 | U1.1 | J3.1/J4.1/J8.1 | 51.9–70.9 mΩ | — | ≤2 | 0.3 A | ≤ 21.3 mV |
| /+3V3 | U1.1 | C1.1 / J6.1 | 131–140 mΩ | 105–170 mm | 2 | 0.3 A | ≈ 39–41 mV |

Notes:
- Worst *load* drop is 77.5 mV (J6.2 EXP header on +5 V at the full 0.9 A budget; EXP actually carries ~0.1 A → ≈ 8.6 mV). Every functional load is ≤ 55 mV. No net approaches 1 % of rail voltage.
- The 82 mV /VIN12→D1.2 figure is the flyback-diode recirculation node, not a continuous-load path; the fan tap J2.1 is 34.8 mV at the conservative 1 A budget — 5.9 mV at the fan's documented 0.17 A.
- The 12 V chain J1→F1→shunt→U3.1 totals ≈ 42 mV at 3.3 A before the module-internal shunt/fuse resistance (off-board measurement, not board geometry).
- Width audit (measured): power nets 0.6 mm, GND 0.3 mm, signal nets 0.2 mm — per §0.7/§0.11, no outliers. New signal nets `/FAN_TACH`, `/FAN_PWM`, `/FAN_PWM_GPIO` route at the default 0.2 mm class (documented §0.11); at µA–mA levels the drop is irrelevant.
- Limitation: min-resistance path is a lower bound on path resistance and ignores current sharing through parallel copper; true node voltages need an SPICE/ND solve. Magnitudes are small enough that the simplification does not change any verdict.

## 3. Via audit

Vias by net (measured, total 19): /+3V3 = 2, /+5V = 1, /VIN12 = 1, /VMOT = 1, /FAN_TACH = 2, /FAN_PWM = 1, /SCL = 2, /MIST_SW = 2, /MIST_GATE = 3, /IO32 = 1, /IO33 = 1, /FAN_DRIVE = 1, /MIST_EN = 1. **GND has 0 vias** (rev. 1 measured 1 — the Freerouting reroute of §0.11 removed it; stitching is trace-only now). All 0.6 pad / 0.3 drill.

| Path | Series vias | Current per via | vs ≈1 A figure (§0.4) |
|---|---|---|---|
| /VBAT, /FUSED_12V, /+12V_IN | **0** | — | fine |
| /VIN12 D2.2→J2.1 (fan) | **1** (was 2 in rev. 1) | 0.17 A actual, ≤1.0 A bound | **OK** — below the figure even at the conservative bound |
| /VMOT F2.2→U4.1 (motor) | **1** | **1–2 A** | **exceeded at motor ≥ 1 A** |
| /+5V U3.3→loads | 1 | ≤ 0.9 A | OK |
| /+3V3 | ≤ 2 | ≤ 0.3 A | OK |

**VMOT finding stands (unchanged from rev. 1):** "the VMOT path uses parallel vias" (HANDOUT §0.4/§0.7) is false as routed. `/VMOT` contains exactly one via on the entire net and it is on the critical path; the full motor current (budget 1–2 A) passes through one 0.3 mm-drill via. The §0.4 figure (~1 A at 25 µm plating) is exceeded whenever the NEMA17 draws more than ~1 A. Options if motor current is expected ≥ 1 A: re-place U4/F2 to open congestion and re-run `tools/reroute.sh` with wider vias, or accept and measure at build time. The fan-path improvement (2 → 1 via) is a side effect of the full reroute; at 0.17 A the item is moot regardless.

## 4. Antenna region

Region audited (measured definition; HANDOUT §0.9 strip "x 45–71.9, y < 0.2" is off-board, so the in-board equivalent x 45–71.9, y 0–2.5 was used — pad 1/2 row is at y = 1.45, pad half-width 0.85 mm):

- **Tracks in strip: 3, all intended feeds** — /+3V3 B.Cu 0.6 mm from U1 pad 1 (45, 1.45); /GND F.Cu 0.3 mm from U1 pad 2 (70.4, 1.45); /GND B.Cu 0.3 mm from U1 pad 2. No other track intersects the strip. (The F.Cu GND feed is new relative to rev. 1, which measured 2 tracks.)
- **Vias in strip: 0.**
- **Foreign pads in strip: 0** (only U1 pads 1 and 2).
- **Pour:** GND F.Cu fill reaches y = 0.5 mm at its closest point within x 45–71.9 (board edge at y = 0); the antenna overhang itself is off-board (y < 0) where no copper exists.

Verdict: §0.4 limitation 3 ("in-board copper near U1 pads 1/2 was not constrained") is **moot in practice** — the only copper near the feed pads is the intended feed. Residual note unchanged: the F.Cu pour comes within 0.5 mm of the board edge under the antenna end; per Espressif guideline the keep-out matters for copper *under the antenna*, which is off-board here (user-approved overhang decision, §5). No action required.

## 5. GND integrity

Method: even-odd scanline rasterization of the saved zone fills + stamped GND tracks/vias/pads, 8-connected components per layer (script internals; grid per script default).

| Layer | Components | Anchoring |
|---|---|---|
| F.Cu | 3: main pour 2791 mm² (x 0.6–89.4, y 0.6–59.4, 22 GND pads); pocket 304.5 mm² at x 11.1–69.1, y 13.1–36.6; pocket 124.5 mm² at x 29.6–44.4, y 38.1–49.1 | Pocket 1 contains **U1.27, U3.2, U3.4, C4.2, U4.2** (5 THT GND pads); pocket 2 contains **U5.2**. **No unanchored island.** |
| B.Cu | 2: main pour 3870 mm² (22 GND pads); pocket 4.6 mm² at x 44.4–45.9, y 33.1–35.9 | Pocket contains **U1.27** (THT). **No unanchored island.** |

- Stitch infrastructure (measured): **76 GND trace segments, 0 GND vias** — pours plus trace stitching, consistent with §0.11's post-reroute state ("Do not delete the GND traces" still applies).
- Corroboration: fresh DRC reports 0 unconnected items, which independently proves every GND pad has copper connectivity.
- Caveats: the check uses the *saved* fill (regenerated by the §0.11 reroute, commit `9d502af`) and a finite raster — pockets below the grid resolution could hide, but such slivers are removed at fill by `min_thickness` handling. A GUI zone refill remains the definitive check (§0.5 step 1).

## Cross-checks and corrections to HANDOUT

1. §0.11 warning breakdown confirmed by fresh measurement: silk_over_copper 46 + lib_footprint_mismatch 30 + silk_overlap 24 + silk_edge_clearance 1 = 101.
2. §0.4 item 1 / §0.7: "the VMOT path uses parallel vias" — false as routed (one via; see §3). Unchanged by the reroute.
3. §0.7 pad-coordinate listing: R1 pins 1/2 remain inverted relative to the board (positions {50.09, 51.91} at x = 64 are correct; only the pin-number labeling in §0.7 is swapped — re-measured via `padcoords.py` self-check this session).
4. §0.11 geometry numbers (347 segments / 19 vias / 1735.2 mm / min edge distances) re-parsed and consistent with the audit's totals; segment/via counts match exactly.

## What this audit cannot prove (unchanged, §0.9)

Etch/plating/solder integrity, actual via plating thickness (the ~1 A figure is a documented rule-of-thumb-class estimate, not a measurement), socketed-module pin order, and true multi-path current sharing (min-resistance-path approximation). Residual risk concentrates in item 3: the single VMOT via at motor current ≥ 1 A.

## Reproduction

```
cd .../fan-qwen4/greenhouse
kicad-cli pcb drc greenhouse.kicad_pcb --format json --severity-all --schematic-parity --all-track-errors   # no stdout redirect
kicad-cli sch export netlist greenhouse/greenhouse.kicad_sch -o /tmp/fan_qwen4.net
python3 /tmp/audit/routing_audit.py    # outputs JSON to stdout; script volatile — re-derive if /tmp cleared
```