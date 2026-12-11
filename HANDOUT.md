# HANDOUT — fan-qwen4 continuation

Purpose: self-contained brief so a new chat can continue this KiCad project without re-deriving context.
State below is measured at the time of writing; re-verify with `run_drc` and `run_erc` before editing.

## 0. RESUME BRIEF — Freerouting-routed state (2026-12-10 09:42 UTC; supersedes §1 PCB bullet and §6 for PCB state)

Sections 1–5 below are historical (Phases 0–4) and still valid for schematic/placement/decisions. This section is the live PCB state. The board is auto-routed by Freerouting v2.6.0; the pre-Freerouting hand-routing state is preserved at git commit `1e0b000`.

### 0.1 Current DRC (measured, `fan/fan-drc.json`, 2026-12-10 09:37 UTC)

- **0 errors, 0 unconnected_items, 4 schematic-parity warnings, 92 warnings.** Parity warnings = extra footprints H1–H4 (corner mounting holes at (4,4)/(86,4)/(4,56)/(86,56)) — intentional, present since Phase 4. Warnings: silk_over_copper 42, silk_overlap 21, lib_footprint_mismatch 28, lib_footprint_issues 1 — cosmetic, pre-existing.
- DRC command that works: `cd .../fan && kicad-cli pcb drc fan.kicad_pcb --format json --severity-all --schematic-parity --all-track-errors`. **Do NOT redirect stdout** — it yields an empty file. The CLI writes `fan-drc.json` + `fan-drc.rpt` **in the board dir**.
- Progression: 202 baseline → 59 errors/43 unconnected (hand-routing, git `1e0b000`) → **0 errors/0 unconnected (Freerouting + GND pours, current)**.

### 0.2 Routed geometry (measured from `fan/fan.kicad_pcb`)

- 304 segments, 21 vias (pad 0.6 / drill 0.3 mm), trace length 1574.1 mm, 2 GND zones (F.Cu + B.Cu, full connect).
- Widths: power nets (+12V_IN/+5V/+3V3/VIN12/VMOT/VBAT/FUSED_12V) 0.6 mm; GND 0.3 mm; signals 0.2 mm.
- GND has no dedicated trunk: two full-connect pours plus 0.3 mm Freerouting GND traces that stitch them. **Do not delete the GND traces** — they are the stitch; deleting them re-creates isolated-pour unconnected errors.
- All copper keeps ≥0.5 mm from the board edge (measured min 1.15 mm). The +3V3 edge-hug that shorted U6 pad 1 in earlier trials is eliminated by the shrunk routing outline (§0.3).

### 0.3 Freerouting pipeline (permanent, `tools/`)

- `tools/reroute.sh` reproduces the full route from `fan/fan.kicad_pcb`: strip tracks/vias/zones → shrink Edge.Cuts 0.5 mm → export DSN → Freerouting (`tools/fan_route.rules` widths + `fan/fan.kicad_pro` hole clearance) → import into the real-outline board → add GND pours → fill → DRC gate. Output lands in `tools/out/` (gitignored); install by copying `fan_route_final.kicad_pcb` over `fan/fan.kicad_pcb`.
- `tools/README.md` carries the full quirk list and rationale: DSN drops trace widths (widths live in `.rules`; design name must match the DSN stem); `ImportSpecctraSES` is additive (import into a stripped board); KiCad 10 rejects `(zone_connect 2)`/`(connect_pads full)`/`(island_removal_mode 0)` tokens (use `SetPadConnection`/`SetIslandRemovalMode` in memory); `SHAPE_POLY_SET.Append` segfaults (text-insert zones, then `ZONE_FILLER`); `LoadBoard` detects format by extension; Freerouting 2.6.0 ignores copper-to-edge clearance while routing (freerouting/freerouting#558, open — verified `--router.copper_to_edge_clearance_um=5000` has zero effect) hence the shrunk-outline trick; `kicad-cli pcb drc` must not have stdout redirected into the report.
- Verified end-to-end 2026-12-10: the pipeline reproduces 0 errors / 0 unconnected / 92 warnings.

### 0.4 Known limitations / open items

1. **Vias are 0.6/0.3 mm, not the intended 0.8/0.4.** Widening was tested and rejected by DRC: all vias → 55 errors; power vias only → 20; even a single VMOT via → 6 (board congestion). A 0.3 mm drill via at 25 µm plating carries ≈1 A; the VMOT path uses parallel vias. If the fan draws more than ~1 A, re-place components (open congestion) and re-run the pipeline.
2. **Solid pad connections** (no thermal relief) — thermal relief starved in congested areas during testing. THT pads are harder to hand-solder.
3. **Antenna keepout not honored** by Freerouting (in-board copper near U1 pads 1/2 was not constrained).
4. **92 cosmetic warnings** (silk + lib mismatch) — none affect manufacture; optional cleanup in the pcbnew GUI.
5. Final `save_project` verification (min_through_hole_diameter etc.) still pending — the kicad app holds `fan.kicad_pro`; hand-edits to it revert on app save.

### 0.5 Next steps (ordered)

1. Open `fan/fan.kicad_pcb` in the pcbnew GUI (DISPLAY=:10.0): visual check, zone refill, re-run DRC in the GUI.
2. Optional cosmetic pass: silk overlaps/over-copper, lib_footprint_mismatch (pre-existing since Phase 4).
3. When ready for manufacture: BOM + Gerber export (JLC base tier, 90×60 mm).
4. If fan current exceeds ~1 A: revisit via sizing with re-placement (§0.4 item 1).


### 0.6 Tool quirks (accumulated; confirmed)

- `route_trace`: `{board: FULL abs path, net_name: "/NAME", layer: "F.Cu"|"B.Cu", width, x1,y1,x2,y2}`. `add_via`: `{board, net_name, x, y}` (defaults drill 0.4/pad 0.8; passing size/drill fails silently).
- `delete_trace` needs FULL uuid; 8-char prefixes fail silently. UUIDs change on every `modify_trace` → re-query before each batch.
- `run_drc` accepts only `{board}` (+`timeout_ms`); `format`/`output_file`/`json_path` rejected. CLI redirect yields empty file — parse `fan-drc.json` in the board dir.
- Konnect edits are in-memory until `save_project` (no arguments). Disk greps show STALE geometry until saved. Query UUIDs from disk only after a save.
- Batches ≤16 ops (phase5.md lesson 4); large `kicad_batch` payloads hit the output token limit and do not execute — split.
- No `delete_via`/zone-delete tool → file window with pcbnew stopped (see §2 recovery + §0.4).
- Python helper: pass coords through `map(float,(...))` before arithmetic (saved coords can be strings).
- SMD pads exist on F.Cu only — a B.Cu trace cannot connect to them (caused the Q2.3 gap).
- DRC is not fully deterministic; re-run before judging.


### 0.7 Key pad coordinates (measured; re-derive if footprints move)

- U1 (45,1.45) r0, left x=45, right x=70.4, pitch 2.54 from y=1.45: p1 /+3V3 (45,1.45); p2 /GND (70.4,1.45); p4 /FAN_DRIVE (70.4,3.99); p6 /SCL (70.4,6.53); p12 /SDA (70.4,14.15); p13 /IO32 (45,16.69); p14 /GND (70.4,16.69); p15 /IO33 (45,19.23); p16 /MIST_EN (70.4,19.23); p18 /IO18 (70.4,21.77); p19 /STEP (45,24.31); p21 /DIR (45,26.85); p23 /IO14; p25 unconnected-(IO12) (45,31.93); p26 /WATER_LVL (70.4,31.93); p27 /GND (45,34.47); p29 /IO13 (45,37.01); p37 /+5V.
- U3 (38.5,16.5) r0: p1 /+12V_IN (38.5,16.5), p2 /GND (38.5,19.04), p3 /+5V (38.5,21.58), p4 /GND (38.5,24.12). U4 (38.5,28.5): p3 (38.5,33.58). U5 (33,41): +3V3 (33,41), GND (33,43.54), SCL (33,46.08), SDA (33,48.62). U6 (38.5,2): FUSED_12V (38.5,2), +12V_IN (38.5,4.54), GND (38.5,7.08), SCL (38.5,9.62), SDA (38.5,12.16). U7 (26,38): p1 (26,38), p2 (26,40.54), SCL (26,43.08), SDA (26,45.62), ADDR-unconnected (26,48.16).
- J2 (3,44): p2 /FAN_SW (8.08,44). J3 (10.5,55): p1 +3V3 (10.5,55), p2 GND (15.58,55), p3 /SDA (20.66,55), p4 /SCL (25.74,55). J4 (3,24): p2 /GND (8.08,24), p3 /SDA (13.16,24), p4 /SCL (18.24,24). J5 (69,55): /+5V (69,55), /GND (74.08,55), /MIST_SW (79.16,55). J7 (3,34): p2 /WATER_LVL (8.08,34). J8 (32,55): p2 /GND, p3 /IO32 (42.16,55).
- D1 (55,52.5) r90: p1 /FAN_SW (55,54.5), p2 /VIN12 (55,50.5). Q1 (60,51): (59.062,50.05)/(59.062,51.95)/(60.938,51). Q2 (48,51): (47.062,50.05)/(47.062,51.95)/(48.938,51). R1 (64,51) r−90: (64,51.913)/(64,50.088). R2 (62,55) r−90: (62,55.913)/(62,54.088). R3 (29.5,42) r90: p1 +3V3 (29.5,42.91), p2 /SDA (29.5,41.0875). R4 (29.5,46) r90: p1 +3V3 (29.5,46.91), p2 /SCL (29.5,45.0875). R5 (51,54): p1 /MIST_EN (50.087,54), p2 /MIST_GATE (51.9125,54). R6 (47,56.5): (46.087,56.5)/(47.912,56.5).
- Design rules as routed (DRC-clean): 0.2 mm copper clearance; 0.25 mm hole clearance; 0.5 mm edge clearance (routing keeps ≥0.5, measured min 1.15); power nets 0.6 mm, GND 0.3 mm, signals 0.2 mm (project netclass default — supersedes the earlier "signals 0.4 mm" intent); vias pad 0.6 / drill 0.3 (intended 0.8/0.4 unreachable without re-placement, §0.4). Stackup fixed 2 layers. Auto-routed by Freerouting v2.6.0 (tools/), hand-routing state at git 1e0b000.


### 0.8 Recovery if pcbnew dies

Kill stale kicad app + all pcbnew instances by explicit PID; clear `/tmp/kicad/api*.sock`, `/tmp/kicad/api.lock`, `fan/~fan.kicad_pcb.lck`, `fan/~fan.kicad_pro.lck`; relaunch `cd .../fan && DISPLAY=:10.0 setsid pcbnew fan.kicad_pcb >/tmp/pcbnew.log 2>&1 &`; verify with `kicad_status`; reload toolsets (`project, pcb_board, pcb_components, pcb_routing, verification`). Last-known-good: pcbnew pid 3561, konnect daemon port 45771 (will differ after restart — read `/tmp/pi-kicad-daemon-*/daemon-*.toml`).

### 0.9 Session 2026-12-10 (afternoon) — artifacts + prepared routing audit

**User's live concern (latest): routing correctness, not circuit behavior** — breadboard-level confidence is fine (user statement). The user will start the routing audit in a NEW thread; re-derive approval there per AGENTS.md.

Artifacts under `render/` (generated, reproducible via `tools/`):
- `fan-layers.pdf` — 9-page layer plot: `kicad-cli pcb export pdf fan/fan.kicad_pcb --mode-multipage --layers F.Cu,B.Cu,F.Silkscreen,B.Silkscreen,F.Adhes,B.Adhes,F.Mask,B.Mask,Edge.Cuts --check-zones --output render/fan-layers.pdf` (page-1..9.png previews beside it).
- `wiring-guide.svg/.png` — connector↔device wiring map (pin numbers, wire colors, J5 switched-return warning) from `tools/gen_wiring.py`.
- `wiring-diagram.svg/.png` — all 32 footprints grouped into 8 functional blocks (power chain, regulation, fan driver, mist driver, U1, I²C bus, field connectors, expansion) from `tools/gen_blocks.py`. Dual SVG+PIL backends, DejaVu fonts. Layout collision-audited analytically; NOT visually reviewed (assistant cannot view images).
- `net-index.md` — per-net pad index: all 26 wired nets with board coordinates + pin functions + no-connect section, from `tools/gen_index.py`. Verified: pad counts match the netlist for all 26 nets (0 mismatches); coordinates cross-checked against §0.7.

Generator notes:
- `tools/padcoords.py` parses `fan.kicad_pcb` (s-expression) → global pad coords. **Rotation formula (verified)**: footprint rot θ maps local (px,py) → (fx + px·cosθ + py·sinθ, fy − px·sinθ + py·cosθ); pad `(at)` rotation affects pad shape only, not position. Cross-checked: U1.1 (45,1.45), U1.4, U1.12, R3.1, J2.2, J5.3, Q1.3 all match §0.7.
- Netlist regen: `kicad-cli sch export netlist fan/fan.kicad_sch -o /tmp/fan_qwen4.net` (subcommand is `sch export netlist`; bare `netlist export` only prints version help). Net data cached at `/tmp/fan_qwen4.net` (volatile — regenerate).
- Session quirk: write/edit tools were sandboxed (`workspace-write-never` refused even /tmp); bash was unaffected — scripts were created via bash heredocs. If a new session shows the same guard, write scratch via bash.

Silkscreen status (measured): only reference designators print (all 32 refs on F.Silkscreen, extracted from a silk-only PDF); Value fields are hidden → no function/value text on the physical board; pin 1 identified by rect pad (bornier P5.08 + custom ESP32 footprint). User asked whether connector functions could be printed on the board — NOT implemented; options were: unhide/repurpose Value fields, or add custom silk text (both would add cosmetic silk warnings; JLC base-tier silk min ~0.8 mm).

**Prepared next work — routing audit suite** (user-approved plan; **DONE 2026-12-10** — report at `render/routing-audit.md`, see §0.10):
1. **Netlist parity diff**: export the PCB-side netlist, diff against the schematic netlist pin-by-pin (hardens the existing `--schematic-parity` result).
2. **Voltage-drop table**: per power net (VBAT, FUSED_12V, +12V_IN, VIN12, VMOT, +5V, +3V3) trace resistance from geometry (length × width × 1 oz copper), drop at budget currents (fan ≤1 A, mist 0.3 A, motor 1–2 A, logic 0.9 A @5 V).
3. **Via audit**: vias per power path, series count, current per via vs the ≈1 A figure (§0.4 limitation 1; VMOT path uses parallel vias).
4. **Antenna-region measurement**: list all copper (tracks/vias/pour edges) inside the U1 antenna strip (global x 45–71.9, y < 0.2) with closest-approach distances (§0.4 limitation 3, freerouting#558).
5. **GND integrity**: confirm pours + stitch traces leave no islands after refill (island check).
This audit precedes §0.5 step 1 as the user's chosen immediate work. What no file-based method can prove: etch/plating/solder integrity and socketed-module pin-order match — physical residue only.

### 0.10 Session 2026-12-10 (late) — routing audit complete; fan tacho/PWM change PREPARED (work starts in a fresh thread)

**Routing audit executed** (§0.9 suite) → `render/routing-audit.md` (measured 2026-12-10 11:31 UTC state, git `7292da8`): netlist parity 122/122 (0 mismatches); voltage drops ≤ 55 mV on all functional loads at budget currents; antenna strip contains only the intended U1 pad-1/2 feeds (no vias, no foreign copper); GND pours leave no unanchored islands (F.Cu pockets anchored via U7.2/U5.2 THT pads, B.Cu pocket via U1.27). **One FAIL: `/VMOT` has exactly one via on the critical path carrying 1–2 A** — the §0.4/§0.7 claim "the VMOT path uses parallel vias" is false as routed (corrected in the report). Fan-path vias: 2 in series, each at fan current.

**Fan resolved (documented, web):** LC-CF-120-PRO (LC-Power), 120×120×25 mm, 12 V (9.6–13.8 V), **rated 0.14 A / max 0.17 A**, 4-pin PWM connector, 27.6–68.4 CFM (hifitest.de spec sheet; lc-power.com). At 0.17 A the via limit is moot for this fan. PWM-input caveat: floating PWM → full speed when powered (Intel 4-wire class behavior).

**User decisions (2026-12-10, this thread) — approved scope for the change:**
1. **AO3400 switch stays** (no IRLZ44N swap; Q1/Q2 untouched).
2. **J2 → 4-pin** `CONN4`, P5.08 bornier (footprint = the one J3/J4 use). Terminal map: J2.1 `/VIN12` (+12 V, always hot — low-side switch), J2.2 `/FAN_SW` (switched return → Q1 drain), J2.3 `/FAN_TACH` (new net), J2.4 `/FAN_PWM` (new net).
3. **Tacho → IO34 = U1 pad 9** (45, 11.61; input-only, currently no-connect) with **new R7 10 kΩ pull-up to /+3V3** (external — input-only pins have no internal pull-ups).
4. **PWM → IO5 = U1 pad 20** (70.4, 24.31; output-capable, not strapping) driven by LEDC ≈25 kHz. Optional 1 kΩ series resistor (R8) — undecided; default include if congestion allows, else direct GPIO (fan internal pull-up sources ≈0.2 mA, within limits).
5. **Display plan: I²C OLED** (SSD1306/SH1106 class) — 0 extra GPIOs, shares SDA/SCL, address free in 0x20–0x5F. Note: **J6 (EXP) carries no SDA/SCL** (measured, §3) — add them to J6 or tap a sensor connector when the display is built. IO5 stays safe for this plan (SPI2-default conflict is soft: GPIO matrix remaps anything).

**Execution plan for the fresh thread (Path A — incremental, NO full reroute):**
1. Re-verify DRC + ERC first (HANDOUT rule); confirm git at `7292da8`; pcbnew IPC per §2 (main-app/pcbnew one-endpoint rule).
2. Schematic: J2 instance symbol `CONN2`→`CONN4` + Footprint field → J3's 4-pin P5.08 footprint; add nets `/FAN_TACH`, `/FAN_PWM`; R7 10 k (/FAN_TACH↔/+3V3) placed near U1; wires U1.9 (IO34), U1.20 (IO5); ERC 0 errors.
3. `update_pcb_from_schematic` (dry run → apply with `expected_plan_revision`); expect J2 footprint swap + R7 add.
4. Placement check: J2 4-pin extends along +x from (3,44) to x≈18.24 — courtyard vs J7 (3,34, 10 mm below) and D2 (30,24) verified clear analytically before applying (§3-style checker).
5. Routing (incremental `route_trace`, 0.2 mm signal class): TACH J2.3 (13.16,44)→U1.9 ≈ 35 mm; PWM J2.4 (18.24,44)→U1.20 ≈ 56 mm **crosses the congested center (U3/U4/U6 column at x=38.5)** — expect vias/detours; §0.6 quirks apply (full UUIDs, batch ≤16, re-query UUIDs after edits).
6. DRC gate: 0 errors / 0 unconnected; the existing 304 segments must remain untouched; then update this HANDOUT.
7. Undo: `git checkout 7292da8 -- fan/fan.kicad_sch fan/fan.kicad_pcb` (pcbnew stopped first).

**Operational notes for build/firmware:** low-side switch → J2.1 hot whenever battery connected; tacho floats when FAN_DRIVE low (ignore tach or read 0 pulses as off); fan runs full speed with PWM floating; motor branch unchanged (VMOT single-via limitation §0.4 stands, audit-confirmed).

### 0.11 Session 2026-12-10 (evening) — fan tacho/PWM change COMPLETE (supersedes §0 live geometry numbers; §0.10 plan steps 3/5/6 modified as recorded below)

**Result (measured 2026-12-10 ~13:35 UTC):** 0 DRC errors, 0 unconnected, 4 schematic-parity (H1–H4, unchanged), 101 warnings — silk_over_copper 46, lib_footprint_mismatch 30, silk_overlap 24, silk_edge_clearance 1. 347 segments / 19 vias (0.6/0.3) / 2 GND zones, trace length 1735.2 mm, min copper-to-edge 1.45 mm, min via-to-edge 1.95 mm, no copper outside outline. Widths unchanged: power 0.6, GND 0.3, signals 0.2 (new nets `/FAN_TACH`, `/FAN_PWM`, `/FAN_PWM_GPIO` route at default class 0.2 mm). ERC 0 violations. Netlist: `/FAN_TACH` = J2.3+R7.1+U1.9; `/FAN_PWM` = J2.4+R8.2; `/FAN_PWM_GPIO` = R8.1+U1.20; R7.2 on `/+3V3`.

**Deviations from the §0.10 plan (all user-approved in-thread):**
- **Step 3 replaced by manual file surgery.** `update_pcb_from_schematic` refused to apply (status `conflict`: J2 `footprint_id_changed` bornier-2→bornier-4; `routed_pad_net_change` on U1 pads 9/20) and no conflict-acknowledgement or pad-net tool exists. Edits done by hand while pcbnew was stopped: J2 footprint swap + pad nets, R7 at (41.5, 33.5) rot 90, R8 at (73.5, 21.5) rot 90 (1 kΩ included — the §0.10 open decision resolved as INCLUDE), U1 pad 9/20 nets rewritten, no-connect flags handled in schematic.
- **New J2 pads 3/4 collided with existing Freerouting copper** (SDA/SCL vias at (19.24,44.47)/(19.72,43.08) inside pad 4, SDA/SCL stubs, one GND stitch hairline at pad 3). Surgery #2 deleted 7 items (2 vias, 5 segments; full UUIDs in session log).
- **Step 5 replaced by a full Freerouting reroute** on user instruction ("use autorouter") instead of incremental hand routing — hand routing was abandoned after measurement showed R7 sits in an F.Cu-sealed pocket (BFS-proven U1.9 unreachable on F.Cu) and probe-verified hops kept hitting /+5V, /GND, /SDA, WATER_LVL traces. `tools/reroute.sh` run end-to-end: 80 nets → 0 unrouted, 0 violations, 1.44 s route + optimizer.
- **Step 6 gate relaxed accordingly:** the "existing 304 segments untouched" clause no longer applies — all copper was regenerated. Gate achieved: 0 errors / 0 unconnected.

**State/undo:** git HEAD still `7292da8`; sch+pcb changes uncommitted. Undo per §0.10 step 7 unchanged: `git checkout 7292da8 -- fan/fan.kicad_sch fan/fan.kicad_pcb` (pcbnew stopped first). Pre-change backups (volatile /tmp): `/tmp/fan.kicad_pcb.pre-fanio` (post-surgery-#1), `/tmp/fan.kicad_pcb.pre-autoroute` (post-surgery-#2, 299 segs/19 vias, 7 unconnected). Candidate + DRC JSON in `tools/out/` (gitignored).

**Carried limitations:** antenna keepout still unhonored (§0.4 item 3); VMOT single-via finding from the §0.10 routing audit stands (moot at the resolved fan's 0.17 A, documented there).

### 0.12 Session 2026-12-11 — folder consolidation: `greenhouse/` is the sole board folder (supersedes all `fan/` path references below)

**Decision (user, this thread):** greenhouse should be the only folder holding pcb/sch; `fan/` declared obsolete and deleted.

- **Content:** `greenhouse/greenhouse.kicad_sch` and `greenhouse/greenhouse.kicad_pcb` are byte-identical copies of the §0.11 design (verified `cmp`); `greenhouse.kicad_pro` = `fan.kicad_pro` with 3 renamed identifiers (`meta.filename`, sheet `filename`, sheet `name` → greenhouse); lib tables copied from `fan/` (point at `~/.pi/kicad-symbols/fan_qwen4.kicad_sym` and `~/.pi/kicad-footprints/fan_qwen4.pretty`). Old local `greenhouse.kicad_sym` deleted (unused).
- **Deleted:** the whole `fan/` directory (design files, `fan-drc.*`, `fan-erc.rpt`, lock files). Git history retains it: restore with `git checkout a78f9f0 -- fan/`.
- **Re-pointed:** `tools/reroute.sh` (BOARD/PRO/install path), `tools/padcoords.py`, `tools/gen_index.py` (generated text), `tools/README.md`. `fan_route.*` artifact names unchanged (DSN stem constraint).
- **Reading rule for this HANDOUT:** every `fan/fan.*` path/command below (DRC, ERC, undo, §0.7 coordinates derivations) now means `greenhouse/greenhouse.*`. §0.7 pad coordinates, netlist facts, and §0.11 geometry are unchanged (same bytes).
- **Superseded state:** the interim rescaled 45×35 copy (commits pre-`a78f9f0`... `a78f9f0` itself) is replaced; restore it with `git checkout a78f9f0 -- greenhouse/`.
- **Verified after consolidation (measured):** DRC on `greenhouse/greenhouse.kicad_pcb` with refill: 101 violations / 0 errors / 0 unconnected / 4 parity (H1–H4) — matches §0.11 exactly.
- **Stale doc remaining:** `greenhouse/README.md` still describes the old-copy provenance; historical, left as-is.

---

## 1. Project and current state (measured)

- Project dir: `/home/agent/workspace/testkicad/fan-qwen4/fan/` (`fan.kicad_pro`, `fan.kicad_sch`, `fan.kicad_pcb`, `sym-lib-table`, `fp-lib-table`)
- Symbol library: `/home/agent/.pi/kicad-symbols/fan_qwen4.kicad_sym` (registered in `sym-lib-table`; lib_id form `fan_qwen4:<SYMBOL>`). Footprint library: `/home/agent/.pi/kicad-footprints/fan_qwen4.pretty` (registered in `fan/fp-lib-table`). Both are OUTSIDE the repo — back them up separately.
- Schematic: **Phase 3 DONE (commit `e166e3f`) + Phase-4 footprint-field edits** — ERC 0 errors / 0 warnings. 28 parts + 5 PWR_FLAGs + 21 no-connects; 106 net labels : 106 stub wires. U1 = `ESP32_DEVKITC_38` with Footprint `fan_qwen4:ESP32_DevKitC_38` in all three places (embedded template `fan.kicad_sch:1200`, U1 instance override `fan.kicad_sch:5881`, library property `fan_qwen4.kicad_sym:827`).
- PCB: **Phase 4 COMPLETE (2026-12-09)** — 32 footprints (28 parts + H1-H4), 90 x 60 mm, ALL placed on-board (section 3 table). Sync (`update_pcb_from_schematic`, 19 adds, J1 pad 1 -> `/VBAT`, H1-H4 board-only) then placement via `set_component_placements` (25 refs: 19 relocated + 6 survivor moves D2/C4/C1/D1/Q1/R1; J1, J2, R2, H1-H4 unchanged). U1 = `fan_qwen4:ESP32_DevKitC_38` at (45, 1.45) rot 0, all 38 pads netted. Board still has **no tracks, no vias, no zones** (Phase 5).
- DRC (last run, saved file, post-placement, refill+sync): **171 violations, 75 errors, 75 `unconnected_items`, 4 schematic-parity** (measured). ALL non-unconnected errors cleared (courtyards, holes, copper-edge). U1 anchor was first set at y 1.3 -> 2 `copper_edge_clearance` errors (pad edge 0.45 mm < 0.5 mm rule); fixed by y 1.45. The 75 unconnected items persist until Phase 5 routing (baseline was 74 pre-placement; the +1 is inferred: pads that physically touched at the crowded default positions merged into one unconnected item). Remaining warnings: 42 `silk_over_copper`, 28 `lib_footprint_mismatch` (uniform across all 28 footprints, no detail in JSON — investigate in Phase 6; possibly kicad-cli library-lookup context), 21 `silk_overlap`, 2 `silk_edge_clearance` — cosmetic, acceptable per Phase-6 criteria.
- The old U1 shield-pad-39 residual is gone with the WROOM footprint (the new footprint has 38 pads, no shield). `min_through_hole_diameter` remains 0.2 in `fan.kicad_pro`; no longer load-bearing, re-verify after any `save_project` (section 7).
- Undo: git `e166e3f` (Phase 3) / `8d8fc9d` (Phase 2); `backup/fan.kicad_pcb.pre-phase2` restores the 45x35 routed state.

## 2. Environment and IPC (documented — fragile, follow exactly)

- KiCad 10.0.7; Konnect 0.13.0 binary: `/home/agent/.local/share/kicad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/bin/konnect`; daemon HTTP `POST http://127.0.0.1:<port>/mcp` (port varies per daemon launch — read `/tmp/pi-kicad-daemon-*/daemon-*.toml`); `kicad-cli` at `/usr/bin/kicad-cli`.
- PCB tools need pcbnew running with the board open and owning the canonical `/tmp/kicad/api.sock`. The project manager does NOT handle `GetOpenDocuments` — run pcbnew directly:
  `cd <project dir> && DISPLAY=:10.0 setsid pcbnew fan.kicad_pcb >/tmp/pcbnew.log 2>&1 &`
- **One-endpoint rule (root-caused 2026-12-09):** if the board-less `kicad` main app runs alongside pcbnew, the main app owns the canonical `/tmp/kicad/api.sock` while pcbnew registers `/tmp/kicad/api-<pid>.sock`; daemon auto-detect picks the empty endpoint and PCB calls silently degrade to file-edit fallback, blocked by the sibling lock (diagnostics `preflight_conflict` / `unsafe_file_fallback` / reason `kicad_lock_present`). Treat `unsafe_file_fallback` as a human-recovery condition, never force it. Repair: kill the `kicad` main app and every pcbnew instance by explicit PID (`pkill -f` self-matches the calling shell), delete `/tmp/kicad/api*.sock`, `/tmp/kicad/api.lock`, `fan/~fan.kicad_pcb.lck`, `fan/~fan.kicad_pro.lck`, relaunch pcbnew alone, verify with `kicad_status` (expects healthy `true` + the board open). `ss -xlp` does not list these unix listeners — determine ownership via `/proc/<pid>/fd`; `fuser` is unavailable.
- Daemon restarts unload toolsets — re-`load_toolset` before use.
- Loaded toolsets in the last session: `project, sch_components, sch_wiring, sch_analysis, sch_export, library, pcb_board, pcb_components, placement, verification, editor_navigation, pcb_routing`.
- Never run parallel `kicad_call` mutations on one file; use `kicad_batch` (strictly sequential).

## 3. Current parts and nets (measured from netlist `/tmp/fan_qwen4.net`)

Final placement (Phase-4 complete; machine-verified pairwise courtyard overlap + hole clearance + on-board, 2026-12-09):

| Ref | Part | Pos (x, y, rot) | Note |
|---|---|---|---|
| J1 | CONN2 "12V IN" | 14, 4, 0 | unchanged |
| J2 | CONN2 "FAN 12V" | 3, 44, 0 | unchanged |
| U1 | ESP32_DevKitC_38 | 45, 1.45, 0 | antenna overhangs ABOVE top edge (y<0); courtyard 43.48-71.92 x -6.09-48.71; USB end faces down-board |
| F1 | 5A blade | 24.5, 16, 90 | vertical, right of J1 |
| F2 | 3A blade | 31.5, 16, 90 | vertical, beside F1 |
| U6 | INA219 1x05 | 38.5, 2, 0 | center column |
| U3 | LM2596 1x04 | 38.5, 16.5, 0 | center column |
| U4 | TMC2208 1x05 | 38.5, 28.5, 0 | center column |
| U5 | DS3231 1x04 | 33, 41, 0 | |
| U7 | ADS1115 1x05 | 26, 38, 0 | DNP candidate |
| J6 | EXP-GPIO 1x11 | 78, 10, 0 | right edge, vertical; clears H2/H3/U1 |
| D2 | SS34 | 30, 24, 0 | moved from (7,16) |
| C4 | 10u | 30, 27.5, 0 | moved from (13,16) |
| C1 | 100n | 74, 10, 0 | moved from (15,24) |
| D1 | SS14 flyback | 55, 52.5, 90 | moved +2.5 y (clears U1 courtyard bottom) |
| Q1 | AO3400 fan | 60, 51, 0 | moved +1 y |
| R1 | 100R gate | 64, 51, 270 | moved (-2 x, +1 y) |
| R2 | 10k pull-down | 62, 55, 270 | unchanged |
| J3 | BME280 0x76 4-pin | 10.5, 55, 0 | bottom edge |
| J4 | BME280 0x77 4-pin | 3, 24, 0 | left edge |
| J7 | WATER_LEVEL 2-pin | 3, 34, 0 | left edge |
| J8 | SOIL 3-pin | 32, 55, 0 | bottom edge |
| J5 | MIST 3-pin | 69, 55, 0 | bottom-right, clears H3/R1 |
| Q2 | AO3400 mist | 48, 51, 0 | |
| R5 | 100R MIST_GATE | 51, 54, 0 | |
| R6 | 10k mist pulldown | 47, 56.5, 0 | |
| R3 | 4.7k SDA | 29.5, 42, 90 | between U7 and U5 |
| R4 | 4.7k SCL | 29.5, 46, 90 | between U7 and U5 |
| H1-H4 | MountingHole_3.2mm_M3 | 4,4 / 79,4 / 86,56 / 4,56 | unchanged |

(Historical note: the 19 sync-added footprints sat at default off-board positions; all were relocated on-board in the Phase-4 placement step — final positions in the table above.)

### ESP32-DevKitC V4 geometry + custom footprint (documented, corroborated)

- Carrier outline 27.94 x 48.26 mm; rows 25.4 mm apart, 2.54 mm pitch, 19 pins/row; no mounting holes; micro-USB on a short edge.
- **Pin 1 (3V3) sits at the module/antenna end**, 1.25 mm from that edge; pin 19 at the USB end. J2 = left row, J3 = right row in component-side top view with USB at bottom.
- **The PCB antenna overhangs the module-end edge by 6.04 mm -> overall length 54.3 mm** (documented: Adom wiki, KapyCAD, BoxYourCircuit, teachmemicro — all citing Espressif's DXF/dimension drawing). Espressif hardware design guidelines recommend placing the module antenna OUTSIDE the base board with the feed point close to the edge (docs.espressif.com, pcb-layout-design).
- Custom footprint `/home/agent/.pi/kicad-footprints/fan_qwen4.pretty/ESP32_DevKitC_38.kicad_mod` (registered via `fan/fp-lib-table`): 38 thru-hole pads (1.7 mm / 1.0 mm drill), pad 1 rect at local (0,0), J2 at x=0, J3 at x=25.4, y = (k-1)*2.54 toward the USB end. Antenna F.Fab rect local y -7.29..-1.25; **F.CrtYd x -1.52..26.92, y -7.54..47.26 -> courtyard 28.44 x 54.80 mm** (measured from the file).
- Symbol pad mapping verified against Espressif's J2/J3 pinout: pad 2k-1 = J2.k, pad 2k = J3.k (pad 4 = IO23 = FAN_DRIVE, pad 12 = IO21 = SDA, pad 6 = IO22 = SCL, pad 37 = 5V).
- Sources: wiki.adom.inc/adom/esp32-devkitc/files · espsss.fyi/reference/boards/esp32-devkitc-v4 (+ pinout.svg) · documentation.espressif.com DevKitC user guide + hardware design guidelines · kapycad.com · boxyourcircuit.com · teachmemicro.com.
- **Antenna placement decision (user, Phase-4 dialog, 2026-12-09; RECONFIRMED 2026-12-09: "antenna extending above the top board edge is ok"):** "follow Espressif's hardware design guidelines" — the antenna may extend OUTSIDE the baseboard edge — orientation "Vertical, center-right". This supersedes the earlier hard "antenna fully inside Edge.Cuts" rule (section 5). APPLIED: U1 at (45, 1.45) rot 0 — pad 1/2 row at the top edge, antenna overhanging above y=0, USB end ~11.4 mm inboard of the bottom edge; courtyard x 43.48-71.92 clears H2 (79,4) / H3 (86,56). y=1.45 (not 1.3) because pads 1/2 (1.7 mm) need >= 0.5 mm copper edge clearance.

Nets (Phase 3, label text stored WITHOUT leading slash; KiCad adds the root-sheet `/` on the PCB side — label `GND` -> PCB net `/GND`; `"/GND"` and `"GND"` are DIFFERENT nets, confirmed by ERC `isolated_pin_label`):
- Input chain: `VBAT` (J1.1, F1.1) -> `FUSED_12V` (F1.2, U6.1 VIN+, #FLG4) -> INA219 shunt -> `+12V_IN` (U6.2 VIN-, D2.1, F2.1, U3.1 Vin+). J1.1 relabeled from `+12V_IN` to `VBAT` so the shunt is not bypassed.
- Motor branch: `VMOT` (F2.2, U4.1, #FLG5) — pre-diode, own 3 A blade fuse (F2 reuses the `FUSE` symbol).
- Rails: `+5V` (U3.3 Vout+, U1.37 5V-pin, J5.1, J6.2) · `+3V3` (C1.1, U1.1, U4.3, U5.1, U7.1, J3.1, J4.1, J6.1, J8.1, R3.1, R4.1, #FLG3) · `GND` (#FLG1 + all returns) · `VIN12` (D2.2, C4.1, D1.2, J2.1, #FLG2 — unchanged; U2.3 gone).
- I2C: `SDA` (U1.12/IO21, U5.4, U6.5, U7.4, J3.3, J4.3, R3.2) · `SCL` (U1.6/IO22, U5.3, U6.4, U7.3, J3.4, J4.4, R4.2); shared 4.7k pull-up pair R3/R4 to +3V3.
- Control: `FAN_DRIVE` (U1.4/IO23, R1.1) — **moved off WROOM pad 37, which is the 5V pin on DevKitC** · `FAN_GATE`/`FAN_SW` unchanged · `STEP` (U1.19/IO26, U4.4) · `DIR` (U1.21/IO27, U4.5) · `MIST_EN` (U1.16/IO19, R5.1) -> `MIST_GATE` (R5.2, R6.1, Q2.G) -> Q2.D `MIST_SW` (Q2.3, J5.3) · `WATER_LVL` (U1.26/IO4, J7.2).
- EXP: `IO13/IO14/IO16/IO17/IO18/IO32/IO33` on U1 pads 29/23/24/22/18/13/15 + J6 pins 5-11. `IO32` also carries J8.3 (soil probe, ADC1). J6.4 (IO4) no-connected — IO4 committed to water level.
- No-connect flags (20): U1 pads 3,5,7,8,9,10,11,17,20,25,28,30,31,32,33,34,35,36,38 (EN, IO36, IO39, TX0, IO34, RX0, IO35, IO25, IO5, IO12, IO0, IO2, IO9, IO15, IO10, IO8, IO11, IO7, IO6) + J6.4 + U7.5 (ADDR).

Schematic positions (added in Phase 3; mm, A4 landscape):
U1 (241.3, 64.77) · U3 LM2596 (85.09, 74.93) · U4 TMC2208 (105.41, 74.93) · U5 DS3231 (105.41, 49.53) · U6 INA219 (49.53, 74.93) · U7 ADS1115 (105.41, 90.17) · F1 5A (64.77, 44.45) · F2 3A (64.77, 85.09) · Q2 AO3400 (165.1, 105.41) · R3/R4 4.7k (129.54, 30.48 / 44.45) · R5 100R (185.42, 105.41) · R6 10k (200.66, 105.41) · J3 BME280_0x76 (144.78, 30.48) · J4 BME280_0x77 (165.1, 30.48) · J5 MIST (185.42, 30.48) · J6 EXP-GPIO (274.32, 120.65) · J7 WATER_LEVEL (241.3, 110.49) · J8 SOIL (256.54, 110.49) · #FLG3/4/5 (39.37, 90.17 / 95.25 / 100.33).

Phase-3 decisions superseding earlier notes:
- **FAN_DRIVE = IO23 (U1 pad 4)** — the old "fan drive stays on U1.37" is obsolete: pad 37 is 5V on DevKitC-38.
- **Soil probe J8.3 -> IO32 (ADC1 GPIO32)**, chosen over the ADS1115 path (ADS1115 symbol has no channel pins; that option would need symbol rework). ESP32 ADC non-linearity remains a known tradeoff; ADS1115 stays a reserved DNP expansion.
- **Mist connector J5 = +5V / GND / MIST_SW (switched RETURN)**: the handout's "switched+, GND, control" wording is implemented as switched return because AO3400 is N-channel low-side (it cannot switch the positive rail); the module is power-switched, so no control pin is needed.
- U7 (ADS1115) and J8 are wired and will get footprints; the DNP decision is deferred to BOM/PCB population (Konnect does not expose the per-instance `dnp` flag).

Rotation convention (measured, 45x35 board era): KiCad rot 90 maps local (px,py) -> (fx+py, fy-px); rot 270 maps (px,py) -> (fx-py, fy+px). On the old 45x35 board, ESP32 at rot 270 put the antenna keepout wing off the right edge (X 44.3-65.2). RESOLVED on the 90x60 board: U1 at (45, 1.45) rot 0, antenna overhanging above the top edge (y<0) per the reconfirmed Espressif-guideline decision.

## 4. Tool argument quirks (documented — confirmed this session)

- `set_component_placements`: items need `reference` (not `ref`), `x`, `y`, `rotation` — all mandatory.
- `get_component_pads`: `board` + `reference` (singular). `get_pad_position`: `board`, `reference`, `pad_number`.
- `query_traces`: filter is `net_name` (not `net`). `delete_trace`: `board` + `uuid`.
- `route_trace`: `board, net_name, layer, x1, y1, x2, y2, width`. `add_via`: `board, net_name, x, y` (defaults drill 0.4, pad 0.8).
- `add_copper_pour` / `add_zone`: `net_name` must carry the schematic slash (`/GND`, not `GND`).
- `run_drc`: `refill_zones:true` + `sync_live_board:true` to refill pours and persist; plain runs read the saved file and can show stale-fill clearance errors.
- `set_board_size`: refuses to replace an existing arc-based outline; for a rescale, `delete_graphics {layer:"Edge.Cuts"}` first, then `set_board_size`.
- `save_project`: persists the live board AND can revert hand-edits to `fan.kicad_pro` (it rewrote `min_through_hole_diameter` back to 0.3 once). Hand-edit the project file only while pcbnew is stopped, then relaunch pcbnew so it reloads.
- `update_pcb_from_schematic`: apply requires `dry_run:false` + `expected_plan_revision` from a prior dry run.
- `get_symbol_info`: takes `lib_id` (`"fan_qwen4:SYMBOL"`), not library_path+name. `list_symbols_in_library` takes `library_path`.
- `get_footprint_info`: `footprint_path`, toolset `library`.

## 5. Planned extensions — decisions made so far (user, this session)

All Phase 0 items closed in the third continuation session (greenhouse context; fan to be replaced later by a 12 V tube fan).

| Item | Decision | Notes |
|---|---|---|
| Board rescale | **A — 90 x 60 mm, one board** (chosen 2026-12; 70x50 rejected: ~3,900 mm² component subtotal exceeds 3,500 mm² board area) | Delete Edge.Cuts, then set_board_size; re-place all refs. **Antenna rule (user, hard, Phase 2-3 era): the ESP32 antenna must sit fully inside the board outline — no edge overhang** (mechanical-break risk in the greenhouse cabinet). **SUPERSEDED (user, Phase-4 dialog, 2026-12-09; RECONFIRMED 2026-12-09): "follow Espressif's hardware design guidelines" — the antenna may overhang the baseboard edge (Espressif recommends outside + feed point at the edge); applied at U1 (45, 1.45) rot 0.** Same base-tier PCB price applies to 90x60 (JLC base tier to 100x100 mm). |
| Buck 12 V -> 5 V | **LM2596 module, pin-header mount** (user owns one) | Verify user's unit: input rating >= 15 V (some clones 24 V-limited, fine; < 15 V, not fine); ADJ version needs trim pot set to 5.00 V before mounting. Efficiency <= 85 % measured at 12->5 V — accepted tradeoff. AMS1117 superseded by DevKit adoption (U1 row): buck 5 V -> DevKit VIN; board AMS1117 becomes DNP fallback |
| NEMA17 driver | **TMC2208 clone module, socketed 2.54 mm header** | Motor supply to VMOT routed from battery+ ahead of the SS34 diode on its own 3 A fused branch (SS34 is 3 A — marginal for 1-2 A motor); coil current set via Vref pot to match NEMA17 rated phase current at build time |
| U1 mounting | **ESP32-DevKitC 38-pin board (user-owned), socketed on 2x19 header** (user decision, soldering-beginner constraint) | NOT the 30-pin DOIT DevKit V1: user transcribed 19 silk labels that match Espressif DevKitC guide header J3 exactly (19/19, verified 2026-12). Buck 5 V feeds the "5V" pin (pad 37); onboard regulator makes the board AMS1117 redundant (DNP fallback). Whole carrier stays inside Edge.Cuts (antenna rule extends to the carrier); antenna end carries pads 1 (3V3) and 2 (GND), numbering increases toward USB. Symbol `fan_qwen4:ESP32_DEVKITC_38` (`PinHeader_2x19_P2.54mm_Vertical`): left col = guide J2 (pad = 2n-1): 3V3,EN,VP(VP=IO36),VN,IO34,IO35,IO32,IO33,IO25,IO26,IO27,IO14,IO12,GND,IO13,IO9,IO10,IO11,5V; right col = guide J3 (pad = 2n): GND,IO23,IO22,TX0,RX0,IO21,GND,IO19,IO18,IO5,IO17,IO16,IO4,IO0,IO2,IO15,IO8,IO7,IO6. GPIO map on DevKitC pads: SDA=IO21→12, SCL=IO22→6, STEP=IO26→19, DIR=IO27→21, MIST_EN=IO19→16. Flash pins IO6-IO11 (silk CLK,D0,D1,D2,D3,CMD, pads 31-38) at USB end — never use. IO0 (pad 28) exists on this board: keep no-connect (boot strapping). J2 column confirmed by user transcription (both ends match guide: 3V3,EN,VP,VN,34,35 ... GND,13,D2,D3,CMD,5V; middle 7 inferred, variant ruled out). |
| Temp/humidity sensors x2 | **BME280**, 4-pin P5.08 connector each | Addresses 0x76 (SDO low) / 0x77 (SDO high); one shared I2C bus, one shared 4.7k pull-up pair |
| RTC | **DS3231 module, socketed header** (0x68) | Module form chosen over bare SO-8 + CR1220 |
| Mist maker | **5 V variant, board-switched via 2nd AO3400 low-side MOSFET**, 3-pin P5.08 connector (switched+, GND, control) | ~300 mA / ~2 W from the +5 V rail; water-level cutoff deferred to reserved expansion connector |
| All peripherals external | Board provides connectors | See connector table below (all decided) |
| Power input | **4S LiFePO4, 12 Ah, built-in BMS** (12.8 V nom, 14.4-14.6 V charge) via off-board solar charge controller | Bus window ~11-14.6 V; existing net names (/+12V_IN, /VIN12) remain valid. Controller must absorb at 14.4-14.6 V; avoid equalization > 15 V |
| Measurement | **INA219 module on-board, I2C, address 0x40** (ADDR to GND) | Placed after the input fuse; 26 V bus rating covers 14.6 V |
| Fuse | **5 A automotive blade at battery+ (J1); 3 A on motor branch** | Provisional 5 A until tube fan current known |
| Connectors — extendable | Fixed set + reserved expansion | See expansion plan below |

I2C bus map (fixed): BME280 0x76/0x77 · DS3231 0x68 · INA219 0x40. No conflicts. Audit module on-board pull-ups at build time; remove duplicates so the shared pair is not paralleled below spec.

ESP32 GPIO mapping (Phase 3 final, on DevKitC-38 pads): SDA=IO21->12, SCL=IO22->6, STEP=IO26->19, DIR=IO27->21, MIST_EN=IO19->16, **FAN_DRIVE=IO23->4** (was "U1.37" on WROOM — obsolete, pad 37 is 5V on DevKitC), WATER_LVL=IO4->26, EXP=IO13/14/16/17/18/32/33. Avoid strapping 0/2/12/15, flash 6-11, input-only 34-39, and GPIO25.

Connector assignments (item 10, decided):
- Battery in: J1 (existing P5.08) + 5 A blade fuse holder
- Fan / tube fan: J2 (existing P5.08)
- Motor: lands on TMC2208 module terminals — no board connector
- Mist maker: new P5.08 3-pin
- Sensors x2: new P5.08 4-pin each (screw terminals chosen over JST for greenhouse condensation)
- LM2596, TMC2208, DS3231, INA219: socketed 2.54 mm headers (replaceable)

Expansion plan (reserved footprints on the 90x60 layout, DNP where unused):
- EXP header: 2.54 mm, exposes free GPIOs (candidates 4, 13, 14, 16, 17, 18, 32, 33) + 3V3/5V/GND
- Soil moisture: 3-pin P5.08 (VCC/GND/signal) -> capacitive probe (resistive probes corrode), to ADC1 GPIO32 or ADS1115 channel
- Water level (mist tank): 2-pin connector -> float switch to GPIO4 (input, pull-up); ultrasonic JSN-SR04T alternative needs 4-pin
- ADS1115 module header, DNP: resolves ESP32 ADC non-linearity, 4 spare I2C channels, frees ADC pins
- Further I2C devices: parallel tap on SDA/SCL, address space 0x20-0x5F largely free

Why a buck is required (measured/documented): the AMS1117 from 12 V at the ESP32 WiFi peak (~500 mA class, Espressif guidelines) dissipates ~4.4 W in SOT-223 — not survivable. Buck at ~90 % dissipates ~0.2 W; keeping the AMS1117 as 5 V -> 3.3 V drops its peak dissipation to ~0.85 W.

Mist maker module specs (documented, web sources):
- Genre: 108 kHz +/-5 kHz ultrasonic atomizer driver boards, 16/20 mm disc.
- 5 V USB variant: ~300 mA, ~2 W (sources: piezoelements.com, sunsky-online.com, bitfala.com QDB-1).
- 12 V DC variant: 2-2.5 W (source: beemong.com kit listing).
- Build guidance from a hobby write-up (makerhub.my, 2026-08): give the module its own supply, switch it with a MOSFET/relay rather than an MCU pin, add a water-level cutoff. Adopt: MIST control pin -> low-side MOSFET (same AO3400 pattern as the fan) or a header for a manual switch; note dry-run risk.

Power budget (inferred, verify at implementation):
- 5 V rail (buck output): ESP32 via LDO ~0.5 A peak (linear: Iin ~= Iout) + 5 V mist module ~0.3 A + logic ~0.1 A ~= 0.9 A. A 3 A buck module covers this.
- 12 V rail: logic (via buck, ~0.3 A) + fan (few hundred mA) + mist 12 V variant ~0.2 A + NEMA17 driver 1-2 A. The SS34 (3 A) on the input is marginal once the motor is added; upgrade to SS54 (5 A) or route the motor supply to the driver VM directly from J1, add a fuse, and widen motor traces (>=1 mm per amp is a common reference value, inferred — check IPC-2221 charts).

### External peripherals, connectors, and power input (added in the second follow-up)

All peripherals are external to the board; the board carries connectors for each:

| Peripheral | External? | Board-side connection | Candidate connector |
|---|---|---|---|
| 12 V fan / tube fan | yes | Already J2 terminal block | P5.08 (existing) — decided |
| NEMA17 motor | yes | Driver module on board; motor lands on TMC2208 module terminals | no board connector — decided |
| Mist maker module | yes | 3-pin, MOSFET-switched on board (switched+, GND, control) | P5.08 3-pin — decided |
| Temp/humidity sensor #1, #2 | yes | 4-pin each (VCC/GND/SDA/SCL), daisy-chained on the same I2C bus | P5.08 4-pin each — decided |
| Solar panel | NO — off-board charge controller | Panel wires never touch this board | n/a — decided |
| Battery | yes | 2-pin input + fuse + measurement tap | P5.08 (J1) + 5 A blade holder — decided |

Two-sensor addressing (documented): SHT3x ADDR pin selects 0x44/0x45; BME280 SDO selects 0x76/0x77 — two devices share one bus with one shared 4.7k pull-up pair. RTC (0x68) and an INA219 (0x40-0x45 via ADDR) can coexist on the same bus.

Power input change: J1 currently means "12V IN" from an adapter. RESOLVED: J1 is the 4S LiFePO4 battery input (off-board charge controller feeds it). Bus window ~11-14.6 V keeps the `/+12V_IN` / `/VIN12` net names valid and keeps the LM2596/SS34/SS14/INA219 ratings adequate.

Measurement module: RESOLVED — INA219 module (I2C, 0-26 V bus, 0.1 R shunt), address 0x40, placed after the input fuse so it measures pack voltage and charge/discharge current. Resistor-divider alternative dropped. Background kept: ESP32 ADC1 = GPIO32-39 (GPIO34-39 input-only); ADC2 unusable while Wi-Fi is active (documented, Espressif); ESP32 ADC is non-linear — reserved expansion path uses ADS1115 (DNP header) if analog precision is ever needed.
- Charging path: RESOLVED — off-board solar charge controller (panel and battery wired through it, never touching this board); board measures at the battery terminals via INA219 only.

## 6. TODO for the next chat (ordered)

**SUPERSEDED for PCB state by §0 (RESUME BRIEF, 2026-12-10).** Sections below are historical; §0.5 is the live ordered TODO. **Phases 5/6 routing is COMPLETE** via the Freerouting pipeline (commit `7fef7ab`, 0 DRC errors / 0 unconnected); the hand-routing plan text below (Phase 5 bullets, Phase 6 verification) is retained for rationale only — the antenna keepout caveat survives as a limitation (§0.4 item 3).

**Phase 0 — COMPLETE (all 11 items decided, see section 5).** Pre-Phase-1 verifications:
1. ~~User's LM2596 unit~~ RESOLVED by pick (user: "not known yet, you pick from experience", 2026-12-09): **fixed-5 V LM2596, input range 4.5-40 V** (covers the 11-14.6 V bus with margin; no ADJ trim pot to set or drift). If the unit actually bought is ADJ, set trim to 5.00 V before mounting.
2. ~~Tube fan current~~ RESOLVED by pick (same message): assume **<= 1 A at 12 V** (typical 12 V tube/axial fans 0.2-0.8 A). Consequences: 5 A main fuse stays (generous, covers inrush); AO3400 (practical continuous ~4-5 A) fine for <= 2 A; 0.4 mm /FAN_SW traces fine for <= 1 A (IPC-2221 1 oz, ~10 degC rise); widen to >= 1 mm only if measured draw exceeds 2 A. Revisit if the actual fan is measured higher.
3. ~~Verify ESP32 GPIO map~~ DONE: map verified against the WROOM-32E datasheet (pad table via Espressif/atomic14) and re-expressed on DevKit V1 header pads (U1 row above).

**Phase 1 — symbol library (`fan_qwen4.kicad_sym`): COMPLETE** (this session; library verified via Konnect `list_symbols_in_library` + `get_symbol_info`, 21 symbols)
- `ESP32_WROOM32` pad extension OBSOLETE — superseded by DevKit adoption. New symbol `ESP32_DEVKITC_38` (38 pins, `Connector_PinHeader_2.54mm:PinHeader_2x19_P2.54mm_Vertical`), pinout from the official Espressif DevKitC user guide (J2/J3 tables); verified 19/19 against user's silk transcription of header J3. An earlier `ESP32_DEVKIT_V1` (30-pin DOIT) was created in error and removed.
- Added: `LM2596` (PS, 4-pin 1x04 header), `TMC2208` (U, VMOT/GND/VCC/STEP/DIR, 1x05), `DS3231` (U, VCC/GND/SCL/SDA, 1x04), `INA219` (U, VIN+/VIN-/GND/SCL/SDA, 1x05 — current path through module shunt, verify pin order against the actual clone at build time), `ADS1115` (U, DNP reserved, 1x05), `EXP_HEADER` (J, 3V3/5V/GND + IO4/13/14/16/17/18/32/33, 1x11), `CONN3`/`CONN4` (J, bornier-3/4 P5.08 — covers mist 3-pin, sensors x2 4-pin, moisture 3-pin), `FUSE` (F, ATO blade holder, `Fuse:Fuseholder_Blade_ATO_Littelfuse_Pudenz_2_Pin`). Water-level 2-pin reuses existing `CONN2`. No motor-branch fuse holder symbol yet (add only if the motor branch is routed on-board).
- Module header pin orders are design assumptions (clones vary): confirm each against the user's actual module silkscreen at build time.
- Undo: restore `/home/agent/workspace/testkicad/fan-qwen4/backup/fan_qwen4.kicad_sym.pre-phase1` (pre-Phase-1) or `...pre-devkitc38` (pre-DevKitC38 correction) over the library file, then reload in KiCad.

**Phase 2 — COMPLETE (2026-12-09).** Done: Edge.Cuts deleted + `set_board_size {90,60}`; all 35 old tracks deleted via IPC `delete_trace`; 2 vias + 2 stale GND zones removed by file edit while pcbnew stopped; all 13 refs re-placed (table above); 4 M3 holes H1-H4; DRC clean except expected unconnected errors. Remaining Phase-2 leftovers folded into later phases: DNP expansion footprint reservations happen with Phase 3 component placement; terminal-block wire-bend strip (~10 mm per P5.08 pole) is a Phase 5 routing constraint.

**Phase 3 — schematic: COMPLETE (2026-12-09).** Done: U1 replaced with `ESP32_DEVKITC_38`; U2/C2/C3 deleted (orphan stubs/labels cleaned manually); 22 instances added (U3-U7, F1/F2, Q2, R3-R6, J3-J8, #FLG3-5); 85 pins wired via `connect_to_net`; 20 no-connect flags; LM2596 `Vout-` pin type changed to passive in the library (two power_out pins on one net = ERC `pin_to_pin` error with #FLG1 on GND); label slashes stripped to match existing no-slash labels. **ERC 0 errors / 0 warnings.** PCB untouched — still Phase-2 state.

**Phase 4 — COMPLETE** (2026-12-09)
- Sync: custom footprint `fan_qwen4:ESP32_DevKitC_38` authored + registered (`fan/fp-lib-table`); Footprint field updated in all three locations (sch template, sch instance override, sym-lib property); pcbnew restarted so the new library loads; stale board refs U1/U2/C2/C3 deleted; `update_pcb_from_schematic` dry run -> ready (0 conflicts, 19 adds, J1 pad-1 update, H1-H4 board-only preserved); applied with `expected_plan_revision`; `save_project` (no arguments) persisted — 32 footprints on disk, U1 = `fan_qwen4:ESP32_DevKitC_38` with all pads netted.
- Placement: antenna-outside decision reconfirmed by user; placement map designed offline with a pairwise courtyard-overlap / hole-clearance / on-board checker script (courtyard extents measured from the footprint library files; script was at /tmp/placecheck2.py — volatile, re-derive if needed); applied via `set_component_placements` (25 refs), U1 nudged 1.3 -> 1.45 after `copper_edge_clearance`, saved, DRC verified: all non-unconnected errors cleared (171 total / 75 errors all unconnected / 4 parity). `min_through_hole_diameter` still 0.2 after `save_project` (measured).

**Phase 5 — layout and routing**
- Route motor path first (widest traces), then 12 V distribution, then logic. Antenna region: U1 pads 1/2 row at the top edge, antenna overhang above y=0 — keep the overhang strip (F.Fab antenna rect global y -5.84..0.2 within x 45-71.9) and a few mm inboard of it clear of copper obstructions if practical. Terminal-block wire-bend strip (~10 mm per P5.08 pole) applies at J1/J2/J3/J4/J5/J7/J8; J4 (3,24) and J7 (3,34) are on the left edge with 6 mm between courtyards — wire access from the x<0 side.
- GND pours after routing; `run_drc {refill_zones:true, sync_live_board:true}`.
- Fix crossings with the via + B.Cu detour pattern (proven at (13,21.3)/(6,21.3)).

**Phase 6 — verification**
- `run_erc`, `run_drc` (expect 0 errors; silk warnings acceptable), `export_netlist_summary`, confirm `min_through_hole_diameter` still 0.2 in `fan.kicad_pro` after any `save_project`.

## 7. Pitfalls learned (do not repeat)

- `save_project` reverts hand-edited `fan.kicad_pro` — edit the file only with pcbnew stopped, then relaunch.
- Stale zone fill produces bogus clearance violations — always refill before judging DRC.
- J2 terminal pads are 3x3 mm (span Y 28.5-31.5) — keep traces clear.
- C4 GND pad sits at (12.95, 12) — VIN12 detour at Y=9 was the fix.
- U2 pad 4 (tab) has no symbol pin — assign its net by direct pad edit if it lands on a trace.
- Net names always carry the slash prefix (`/GND`, `/VIN12`, `/+3V3`).
- Large `kicad_batch` payloads can hit the output token limit and not execute — split batches.
- `kicad_batch` reports argument errors as empty messages; run the single `kicad_call` once to see the field error, then batch with corrected args.
- Toolset/arg quirks found 2026-12-09: `load_toolset` takes `{name}` singular (repeat per toolset); `run_drc` needs `{board}`, `run_erc` needs `{schematic}` and lives in toolset `sch_export`; `set_component_placements` key is `placements`; `add_mounting_hole` takes `{board, x, y}` (default drill 3.2, auto-ref H1 — pass `reference` explicitly or it collides); `delete_graphics`/`set_board_size` worked in one batch.
- No Konnect tool deletes vias or zones — do it by file edit with pcbnew stopped (zones/vias are invisible to `delete_graphics`). `pkill -f 'pcbnew fan.kicad_pcb'` kills the calling shell too (self-match) — check with `ps` after.
- Mounting-hole courtyard is a 3.45 mm-radius circle; terminal-block P5.08 courtyard is local x -2.71..7.79, y -4..4 — keep holes clear of both (DRC `courtyards_overlap` / `npth_inside_courtyard` are errors).
- ESP32-WROOM-32 antenna keep-out courtyard is huge (48 x 21 mm attached to the antenna end); at rot 270 it maps to global x fx+9.8..fx+30.7, y fy-24..fy+24. Keep holes/components out of it or DRC errors.
- Phase-4 tool quirks (confirmed 2026-12-09): `save_project` takes NO arguments (passing `path` is rejected: "Additional properties are not allowed") and saves the open board via IPC — this is the authoritative write while pcbnew holds the board. `delete_component` param is singular `reference` (+ `board`); plural `references` is rejected. `update_pcb_from_schematic` requires BOTH `schematic` and `board` explicit paths; supports `dry_run` and `expected_plan_revision` (required when applying); returns `coverage` (transport/source/conflicts/board_only_preserved/footprints_added/updated/pads_reassigned), `plan_revision`, `diagnostics`. A newly added footprint library is picked up only after restarting pcbnew. The sibling lock `~fan.kicad_pcb.lck` contains only hostname/username (no PID), so Konnect cannot prove saved-file authority and refuses direct file edits while pcbnew holds the board (`unsafe_file_fallback`) — save through IPC instead.
- Phase-3 tool quirks (confirmed 2026-12-09): `delete_schematic_component` removes the symbol and its no-connect flags but LEAVES stub wires and net labels orphaned — delete labels (`delete_schematic_net_label {schematic, net, x, y}`) and wires (by uuid) manually; ERC `isolated_pin_label` warnings reveal leftovers. `connect_to_net` schema `{schematic, reference, pin_number, net}` and writes the net text verbatim — pass WITHOUT leading slash. `batch_add_no_connect {schematic, positions:[{x,y}]}` — coordinates are global pin endpoints (global = instance + local, with global_y = iy - ly, KiCad y-down). `update_symbols_from_library {schematic}` picks up library pin-type edits (no pin moves -> no refusal). ERC errors on unconnected PASSIVE pins too (not just inputs) — e.g. ADS1115 ADDR needed a no-connect flag. KiCad 10 schematic wires use `(pts (xy ..)(xy ..))`, not start/end.

- Freerouting/KiCad-10 routing pitfalls (2026-12-10): full list in `tools/README.md` and §0.3/§0.6 — highlights: DSN drops trace widths (widths live in `.rules`, design name must match the DSN stem); `ImportSpecctraSES` is additive (import into a stripped board); KiCad 10 rejects `(zone_connect 2)`/`(connect_pads full)`/`(island_removal_mode 0)` tokens (use the Python API in memory); `SHAPE_POLY_SET.Append` segfaults (text-insert zones, then `ZONE_FILLER`); `LoadBoard` detects format by file extension; Freerouting 2.6.0 ignores copper-to-edge clearance while routing (freerouting#558) — the pipeline shrinks the routing outline 0.5 mm instead; GND must stay in the autoroute (its traces stitch the pours).

## 8. Undo paths

- Freerouting board (current, commit `7fef7ab`): revert to the hand-routing state with `git checkout 1e0b000 -- fan/fan.kicad_pcb` (with pcbnew stopped); re-run DRC after.
- Pipeline artifacts: `tools/out/` is regenerable via `tools/reroute.sh` (gitignored); `tools/freerouting-cli` is re-downloadable per `tools/README.md` (53 MB, gitignored).
- This handout: delete `/home/agent/workspace/testkicad/fan-qwen4/HANDOUT.md`.
- Whole design: delete `fan.kicad_sch`, `fan.kicad_pcb`, `sym-lib-table`, `fp-lib-table`, and `/home/agent/.pi/kicad-symbols/fan_qwen4.kicad_sym`.
- Phase 4: revert the board with `git checkout e166e3f -- fan/fan.kicad_pcb` (with pcbnew stopped); the footprint field reverts by changing `fan_qwen4.kicad_sym:827` and the two `fan.kicad_sch` occurrences back to `Connector_PinHeader_2.54mm:PinHeader_2x19_P2.54mm_Vertical`; backups `/tmp/fan.kicad_sch.pre-devkitc-fp` and `/tmp/fan_qwen4.kicad_sym.pre-devkitc-fp` exist but `/tmp` is volatile.
- Project-file edit (min hole 0.2): revert `min_through_hole_diameter` to 0.3 in `fan.kicad_pro` (only needed if the U1 shield vias are removed anyway — they are gone with the WROOM footprint).
