# Phase 5 state — fan-qwen4 routing (handoff doc)

Written 2026-12-09 23:02 UTC. Purpose: carry full state into a new chat. Read sections 3–5 before doing anything.

## 1. Mission

Route the 2-layer board `fan.kicad_pcb` (phases 1–4 done: schematic, placement). Phase 5 = manual routing via konnect (`route_trace` / `add_via` / `modify_trace` / `delete_trace`) with `run_drc` as feedback, then GND pours. No freerouting/SPECCTRA (no `java` installed) — routing is hand-placed geometry; DRC is the only oracle.

## 2. Paths and board facts

| Item | Value |
|---|---|
| Project dir | `/home/agent/workspace/testkicad/fan-qwen4/` |
| Handout | `fan-qwen4/HANDOUT.md` |
| Board file | `fan-qwen4/fan/fan.kicad_pcb` |
| Stackup | 2 layers fixed: F.Cu / B.Cu, 1.6 mm (konnect cannot change stackup — KiCad 10 bug #716) |
| Clearance rule | 0.2 mm copper-to-copper; 0.5 mm edge clearance; trace widths: power 0.6–1.0, signals 0.4 |
| Via | drill 0.4, pad 0.8 (copper radius 0.4 around center) |

## 3. Bridge state — CRITICAL, unsaved work lives in RAM

- pcbnew pid **3561** (`pcbnew fan.kicad_pcb`, `DISPLAY=:10.0`, log `/tmp/pcbnew.log`), uptime ~3.5 h at doc time. Konnect 0.13.0, IPC port 31337.
- **On-disk file** (mtime 23:04, saved 2026-12-09): 95 segments, 22 vias. Contains ALL of section 5's batches plus the IO13 repair (descent/corridor moved to x=49.3, saved). The 145-violation DRC in section 8 predates this save — re-run DRC against the new state.
- No unsaved work remains in pcbnew memory as of 23:04 (measured: two `save_project` calls, file mtime updated).
- First action in the new chat (see section 12): run DRC to get the fresh violation count.

If pcbnew is dead: kill stale kicad app, clear `/tmp/kicad/api*.sock`, `api.lock`, `~fan.kicad_pcb.lck`, `~fan.kicad_pro.lck`, relaunch `cd .../fan && DISPLAY=:10.0 setsid pcbnew fan.kicad_pcb`, load toolsets `project`, `pcb_board`, `pcb_components`, `pcb_routing`, `verification`. Only pcbnew may own the IPC socket.

## 4. Tool lessons (all measured the hard way)

1. `kicad_batch`: every op object needs its own `tool` key. Keep batches ≤ ~16 ops (big ones hit output token limits and get truncated/unexecuted).
2. `save_project` takes NO arguments: `kicad_call(tool="save_project", arguments={})`.
3. `run_drc` reads the SAVED file (`source: "saved_file"`). Always save before DRC. Use `output` param to write full JSON (inline output truncates ~10 kB); parse with python.
4. `modify_trace` re-creates the item → UUID changes every modification. NEVER reuse a UUID from an older inventory; re-run `query_traces` immediately before each modify batch. Stale UUID → `IDS_NONEXISTENT`.
5. Never fabricate UUIDs from summary prefixes (caused 4+ failed deletes).
6. Pad `(at …)` values in raw `.kicad_pcb` are footprint-local — never regex them. Use `get_component_pads` for global coordinates.
7. Large MCP outputs truncate (~1.5 kB/component): request fewer fields or write to file.
8. If a `kicad_call` fails, run `kicad_status` first.

## 5. Unsaved in-memory batches (exact geometry — re-apply if RAM is lost)

All on `/IO32`, `/IO33`, `/+3V3`, `/VIN12`, `/IO13` unless noted. Widths: signals 0.4, power 0.6.

**Batch 21 ops (1 fail: delete `3733e835…` stale):**
- VIN12 (B, 0.8): deleted riser (24,30)→(24,49). Added (24,30)→(24,47), (24,47)→(20,47), (20,47)→(20,52.5). [Detour around U7.5 pad (26,48.16) and +3V3 via (24,41).]
- +3V3: deleted old vertical x=1.5, re-added (1.5,28.5)→(1.5,52.5). Deleted vertical x=51.5 old, re-added (51.5,48.7)→(51.5,52.5) [clears Q2 pads].
- +3V3 east riser (NEW, but see section 10 — this jog conflicts with IO13 stub, must be redone): vertical x=76.5 (8,8)→(76.5,20.3); jog (76.5,20.3)→(79.45,20.3); vertical (79.45,20.3)→(79.45,48.7); (79.45,48.7)→(76.5,48.7) [joins trunk y=48.7, extended].
- IO32: deleted corridor (45.5,48.9)→(46.9,48.9) `7999af4c`, riser x=46.9 `94a61b90`, B descent `0c40e05b`. Added: B descent (46.2,16.69)→(46.2,48.9); F stub (45,16.69)→(46.2,16.69); B riser (46.2,48.9)→(46.2,33.2); F stub (46.2,33.2)→(77.5,33.2).
- Added via `/IO32` (46.2,33.2).

**Batch 16 ops (2 fails: modify IO13 descent/corridor, stale UUIDs):**
- IO33: deleted F stub `81c8214c`, corridor `45db5e1f`, riser `e5bf2568`, stub `b9a84eea`, descents `3b17a2df`+`64f5305d`. Added: F stub (45,19.23)→(48.5,19.23); via (48.5,19.23); B descent (48.5,19.23)→(48.5,15.42); B corridor (48.5,15.42)→(76.25,15.42); B riser (76.25,15.42)→(76.25,35.74); via (76.25,35.74); F stub (76.25,35.74)→(77.5,35.74).
- IO13: stub → (45,37.01)→(49.3,37.01); descent and corridor later repaired (fresh UUIDs `4ea8fe31…`/`bb97731d…`) → descent (49.3,37.01)→(49.3,17.96), corridor (49.3,17.96)→(71.85,17.96). **IO13 is now COMPLETE and saved.** Remaining: delete orphan via (47.5,37.01) (left over from the old x=47.5 path).

## 6. Committed geometry on disk (90 segments — authoritative pre-20:47 state)

- Power nets /VBAT, /FUSED_12V, /+12V_IN, /VMOT, /VIN12, /+5V, /+3V3: routed (batches A–F + reshapes). Trunk +3V3 F: y=48.7 x∈[46.5,76.5] and y=52.5 west section; verticals x=1.5, 23.5, 31.5, 35.5, 51.5, 76.5.
- +5V: F trunk y=47.17 x∈[36.5,68]; (68,47.17)→(68,55); (68,55)→(69,55); J5.1 (69,55); via (69,53); B horizontal y=53 x∈[69,80.45]; B vertical x=80.45 y∈[12.54,53]; B stub (78,12.54)→(80.45,12.54) [J6.2 +5V]; F (69,53)→(69,55).
- VIN12: F (3,41)→(24,41); B trunk y=52.5 x∈[31,55] to D1; B descent x=32.5 (32.5,24)→(32.5,30) — start (32.5,24) is DANGLING (track_dangling); fix: reshape to start (32,24) [D2.2 pad, /VIN12] or add via (32,24).
- IO32 (disk version, superseded in RAM): corridor y=48.9/33.2 at x=46.9 — conflicts with +3V3 via (46.5,48.7); RAM version moves it to 46.2.
- IO13/14/16/17/18/33 (disk version): B-layer risers at x=71.85/72.65/70.8/71.6/72.4/76.65 — these cause the crossings/shorts in section 8; RAM rebuild moves 16/17/18/33 to F-stub/B-riser slots.
- Orphan vias on disk (via_dangling ×3 + 1 more): (79.4,12.54), (75.8,12.54), (47.5,37.01), (40.6,19.23). Delete after saving (get UUIDs by grepping `via` blocks in saved file or via konnect query).

## 7. Pad coordinates used in planning (measured via get_component_pads earlier)

- U1 left column (ESP32) pads at x=45, copper x∈[44.15,45.85], y: 16.69 (IO32), 19.23 (IO33), 29.39 (IO14), 37.01 (IO13); gaps between pads at pitch 2.54.
- U1 right column pads at x=70.4, copper x∈[69.55,71.25], y: 21.77 (IO18), 26.85 (IO17), 29.39 (IO16); column pads end y≈48.02.
- J6 (header, pads x∈[77.15,78.85]): J6.1 +3V3 (78,10); J6.2 +5V (78,12.54); J6.3 GND (78,15.08); J6.4 (78,17.62); J6.5 (78,20.16); … down to J6.11 (78,35.4). Signal stubs land at gap rows y = 20.5 (IO13), 23.04 (IO14), 25.58 (IO16), 28.12 (IO17), 30.66 (IO18), 33.2 (IO32), 35.74 (IO33). Re-verify with get_component_pads before trusting.
- J5 terminal (pads ~2 mm): J5.1 (69,55) +5V, J5.2 (74.08,55), J5.3 (79.16,55); pad copper y∈[54,56], J5.2 x∈[~72.9,75.3].
- J8 header: J8.3 (42.16,55), J8.4 (47.24,55), copper 1.7 mm pads.
- U7 THT: pad 5 (26,48.16). U4 THT pads x=38.5, y 28.5/36.12 etc.
- Obstacles in south area: R1 (64,51) pads y 49.39–50.79 / 51.21–52.61; R2 (62,55) pads y 53.24–54.94 / 55.91–56.76; Q1 (59.06,50.05); Q2 (47.06,51.95)+(48.94,51); D1 (55,52.5).
- R3/R4 (29.5,42)/(29.5,46) pads copper x∈[28.65,30.35].
- C1 (73.05,10)/(74.8,10). F2 fuse pads incl. (32.7,11.4).

## 8. Last DRC (saved disk state, 20:47; full JSON at /tmp/drc_phase5.json)

145 design-rule violations: silk_over_copper 42, lib_footprint_mismatch 28, silk_overlap 21, solder_mask_bridge 19, shorting_items 14, tracks_crossing 11, hole_to_hole 4, via_dangling 3, hole_clearance 1, silk_edge_clearance 1, track_dangling 1.

- Non-routing noise (pre-existing from phases 3/4, leave unless asked): silk_* (64), lib_footprint_mismatch (28).
- Routing errors and their fixes: 14 shorts + 11 crossings + mask bridges come from old channel geometry (B risers at 70.8/71.6/72.4/72.65/76.65 fencing each other and F/B paths); the RAM rebuild (sections 5, 9) addresses most. hole_to_hole ×4: vias (70.8,29.39)/(45.5,16.69) too close to U1 THT pads — fixed by moving those vias to x=73.45/46.2. track_dangling: VIN12 (32.5,24) — see section 6. hole_clearance: VMOT via (34.5,6.8) vs F2 pad — check after DRC; may need via move.

## 9. Target architecture (paper-verified, NOT yet DRC-confirmed)

Channel between U1 right column (copper edge x=71.25) and J6 pad column (x≥77.15):
- **F-layer stubs** at gap rows y∈{20.5, 23.04, 25.58, 28.12, 30.66, 33.2, 35.74}, from tap x to 77.5 (lands on J6 pad).
- **B-layer risers** in slots x = 71.85 (IO13), 72.65 (IO14), 73.45 (IO16), 74.25 (IO17), 75.05 (IO18), 76.25 (IO33); IO32 taps WEST at x=46.2 (crosses +3V3 F trunk on B).
- Slot bounds: riser_x ∈ [71.45, 76.35] (0.2 from pad copper; ≤76.55 keeps via copper 0.2 clear of J6 pads). Pitch 0.8 → 0.4 copper gap between adjacent risers.
- F stubs pass OVER B risers (different layer) → no crossings. Vias at (riser_x, gap_y) connect F stub ↔ B riser; via copper edge must stay ≥0.2 from J6 pad copper and ≥0.2 from U1 pad copper (hole-to-hole: via center ≥1.3 from pad center).
- +3V3 riser moved EAST of J6: x=79.45. But the committed jog at y=20.3 shorted against J6.5 pad and IO13 stub (20.5). **Planned fix (not yet applied):** delete vertical x=76.5 [8,20.3], jog y=20.3, vertical x=79.45 [20.3,48.7]; add vertical x=76.5 (8,8)→(76.5,10.9); jog (76.5,10.9)→(79.45,10.9) [passes over J6.1 pad, same net]; vertical (79.45,10.9)→(79.45,48.7). Verify jog y=10.9 vs J6.2 pad (copper y≥11.69): 0.49 gap OK.

Remaining rebuild steps (each: query UUIDs first, then modify/delete/add; ≤16 ops per batch):
1. **IO13 fix (RAM, broken):** query `/IO13`; descent → (49.3,37.01)→(49.3,17.96); corridor → (49.3,17.96)→(71.85,17.96); delete orphan via (47.5,37.01).
2. **+3V3 jog fix** per above.
3. **IO16:** F stub → (70.4,29.39)→(73.45,29.39); delete via (70.8,29.39); add via (73.45,29.39); B riser → (73.45,29.39)→(73.45,25.58); stub → F.Cu (73.45,25.58)→(77.5,25.58); add via (73.45,25.58).
4. **IO17:** same at x=74.25: F stub (70.4,26.85)→(74.25,26.85); via (74.25,26.85); B riser (74.25,26.85)→(74.25,28.12); F stub (74.25,28.12)→(77.5,28.12); via (74.25,28.12).
5. **IO18:** same at x=75.05: F stub (70.4,21.77)→(75.05,21.77); via (75.05,21.77); B riser (75.05,21.77)→(75.05,30.66); F stub (75.05,30.66)→(77.5,30.66); via (75.05,30.66).
6. **IO14 — UNRESOLVED CONFLICT.** Current: tap (45,29.39) west via (41.5,29.39), B descent x=41.5 to y=57.3, corridor y=57.3 → x=72.65, riser down to 23.04. Violations: descent crosses J8.3 pad (42.16,55) and VIN12 B trunk (y=52.5, x∈[31,55]); riser crosses J5.2 pad zone and +5V B y=53 [69,80.45]. Moving tap east to x=48.5 (clear of J8.4 copper ≤48.09, IO32 descent 46.2, IO13 F descent 49.3) still crosses VIN12 trunk. Options (all inferred, need DRC):
   a. Detour VIN12 trunk: (31,52.5)→(44,52.5)→(44,58)→(56,58)→(56,52.5)→(55,52.5); then IO14 descent x=48.5 [29.39,57.3] clears it; corridor y=57.3 vs detour y=58: 0.3 gap OK. MUST verify board outline y-max ≥ 58.5 (0.5 edge clearance) — unverified.
   b. Riser_14 tap: corridor y=57.3 → riser x=72.65 [23.04,57.3] crosses +5V B y=53. Move +5V B horizontal to y=58.2 (clears J5 pads ≤56.1 and corridor 57.5): +5V via (69,58.2), B (69,58.2)→(80.45,58.2), B vertical x=80.45 [12.54,58.2], F stub extend (69,55)→(69,58.2). Again needs board y-max check.
   c. Give up 0.2 clearance on one spot and document the exception (last resort).
7. **VIN12 dangling:** reshape B (32.5,24)→(32.5,30) to start at (32,24) [D2.2 /VIN12] or add via there.
8. Delete 4 orphan vias (section 6).
9. Save → DRC → iterate on residuals. Expect residual: mask bridges from old geometry spots, possibly silk noise.

## 10. Known paper-verified clearances for new geometry (inferred — DRC is the oracle)

- IO32 F stub (46.2,33.2)→(77.5,33.2): clears U1 columns at gap 33.2 (0.22/0.22), +3V3 verticals (76.5 segment ends 20.3; 79.45 > 77.5). Crosses IO32 B riser at via (46.2,33.2) — same net.
- IO33 B corridor y=15.42 [48.5,76.25]: clears U1 columns at gap, +3V3 B x=46.5 (starts 48.5), IO13 F descent (47.5, y≥17.96).
- IO16/17/18 F stubs pass over B risers 16/17 (no y overlap with riser ranges); vias ≥0.2 from adjacent riser copper.
- IO13 F path x=49.3: 0.2 from IO33 via (48.5) copper; clears +3V3 B (46.5).

## 11. Process rules for the new chat

- Work empirically: small batch → save → DRC (output to /tmp file, parse with python) → fix. Do not trust paper clearances over DRC.
- Every modify batch: `query_traces` first for fresh UUIDs, in the SAME or immediately preceding call.
- Keep `kicad_batch` ≤ 16 ops.
- Report touched paths; undo = git checkout if repo exists (check `git -C .../fan-qwen4 status`).

## 12. First-actions checklist (new chat)

1. `pgrep -af pcbnew` — is pcbnew alive? If yes: `kicad_status` (no restart). Disk state (95 seg / 22 vias) is complete; nothing to re-apply.
2. Run `save_project` no-op check is unnecessary; go straight to `run_drc` with `output: /tmp/drc_new.json` for the fresh count.
3. Apply +3V3 jog fix (section 9 step 2), IO16/17/18 rebuild (steps 3–5), VIN12 dangling fix (step 7), orphan via deletes (step 8, incl. (47.5,37.01)).
4. `save_project` (arguments `{}`) → `run_drc` with `output: /tmp/drc_new.json` → python breakdown → iterate.
5. IO14: pick option a/b/c (section 9 step 6), verify board outline first (`get_board_outline` or query), then route.
6. When DRC routing errors reach 0: GND pours (zone tool — check konnect toolset `pcb_board` for zone/fill tool name), then final DRC + export if phase 5 requires it (Gerbers/BOM/PDF per HANDOUT.md).
