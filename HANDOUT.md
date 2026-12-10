# HANDOUT — fan-qwen4 continuation

Purpose: self-contained brief so a new chat can continue this KiCad project without re-deriving context.
State below is measured at the time of writing; re-verify with `run_drc` and `run_erc` before editing.

## 0. RESUME BRIEF — Phase 5/6 routing state (2026-12-10 07:35 UTC; supersedes §1 PCB bullet and §6 for PCB state)

Sections 1–5 below are historical (Phases 0–4) and still valid for schematic/placement/decisions. This section is the live PCB state. **Re-derive everything marked "re-derive" from disk before editing** — the board file changes every batch.

### 0.1 Current DRC (measured, `fan/fan-drc.json`, 2026-12-10 07:32 UTC)

- **59 errors, 143 warnings, 43 unconnected_items, 4 schematic-parity.** Error types: shorting_items 21, hole_clearance 20, tracks_crossing 10, clearance 4, solder_mask_bridge 4. Warnings include via_dangling 28, track_dangling 8 (cosmetic-ish, cleaned in the file window).
- DRC command that works: `cd .../fan && kicad-cli pcb drc fan.kicad_pcb --format json --severity-all --schematic-parity --all-track-errors`. **Do NOT redirect stdout** — it yields an empty file. The CLI writes `fan-drc.json` + `fan-drc.rpt` **in the board dir**; parse `fan-drc.json` there. JSON keys: `violations` (each with `type`, `severity`, `items[].description`), `unconnected_items` (each with `items[]`), `schematic_parity`.
- Progression: 202 baseline → 143 violations/55 unconnected after Phases 1–5 → 91 errors/34 unconnected after Phase 6 signal routing → 63 errors/42 unconnected after first cleanup → **59 errors/43 unconnected after the SDA-west bridge fix (current)**. Unconnected 42→43 is a pair-split artifact, not a regression.

### 0.2 Remaining 59 errors — conflict groups (measured from DRC items; re-derive exact coords from `fan-drc.json`)

1. **/WATER_LVL via (44.3,30.4) vs U1 pad 23 /IO14** — ~6 errors (shorting ×2, hole_clearance ×2, clearance 0.1789, solder_mask_bridge ×2). The B riser x=42.3 (20.9→30.4) and the (42.3,30.4)→(44.3,30.4) leg sit too close to U1 pad 23. Move the riser (keep x ≤ ~41) or re-enter from a different y.
2. **/MIST_SW vs /+5V** — ~9 errors: MIST_SW vias (67.8,57.9)/(71.6,57.2)/(76.2,57.2) and F track 3.8 mm vs +5V F 22.5 mm, +5V B 7.83/12.2 mm, via /+5V shorts/clearance/hole. The MIST_SW corridor at y≈57.2–57.9 collides with the +5V drops near J5 (69,55)/(74.08,55)/(79.16,55) and via /+5V (69,53),(69,58.2).
3. **/FAN_SW vs /+3V3** — 4 errors: FAN_SW via + F tracks (7.0/2.0 mm) vs +3V3 F 30 mm trunk; hole_clearance + shorting.
4. **/SCL vs /VMOT** — ~6 errors: SCL B riser x=34.8 (36.46 mm) and B stub 2.2 mm vs VMOT B 19.1/2.28/0.72 mm + via /VMOT. The x=34.8 riser crosses the VMOT B run.
5. **/SDA orphan via (16.4,24) vs J4 pad 4 /SCL** — 5 errors. **Deletion requires the file window** (no `delete_via` tool; 8-char UUID prefixes fail silently — use full UUIDs from disk).
6. **Crossings**: /STEP B (11.81) vs /DIR B (5.0); /MIST_SW B (6.9, the x=49 riser) vs /VIN12 B (24); /MIST_GATE B (6.45) vs /VIN12 B (24); /SCL F (2.7) vs /+3V3 F (11.5); via /SCL vs /VIN12 B (13.5); /+5V B (25.59) vs /SCL B (4.0).
7. **/IO32 F (38.31) vs /WATER_LVL via** — 2 errors (shorting + hole_clearance).
8. **/MIST_EN B (17.8) vs /+5V via and /MIST_SW via** — ~4 errors.
9. **via /FAN_SW vs /MIST_SW B (18.8)** — 2 errors.

### 0.3 Unconnected (43) — signal gaps still to wire (GND group ~24 items, phase 7)

- **/SDA**: U7 pad 4 (26,45.62) has no feed (its old branch was deleted as dangling); needs a new feed — candidate verified corridor: F (15.8,34)→(24.2,34), F (24.2,34)→(24.2,45.62), F (24.2,45.62)→(26,45.62) (clears +3V3 F riser x=23.5 by 0.2, U7 pads 1–3, SCL F y=44.35 branch by 0.87). Also R3 pad 2 ↔ B-branch pairing artifacts — verify after DSA bridge lands.
- **/SCL**: J3 pad 4 (25.74,55) and J4 pad 4 (18.24,24) unconnected (their old feeds were deleted). J3.4 is hard to feed: +3V3 F y=52.5 trunk (x 10.3–35.7) + VIN12 B y=52.5 (x 23.8–55.2) + VIN12 B (18.5–24, y 51.4) fence the area; verified open F corridor at y=57.2 south of J3/J8 pads (J8 pads block y 53.5–56.5 at x 30.5–43.66; R6 pads block y≤57.2 at x≤46.6 — stop F y=57.2 runs at x≤44.8). J4.4 candidate: reuse the deleted-stub area — verify against current disk state first.
- **/MIST_SW**: Q2 pad 3 (48.938,51) is SMD F-only — the B riser (49,51→57.9) cannot reach it. Fix: F (48.94,51)→(49,51) stub + via /MIST_SW (49,51) (verified clear of Q2 p2 GND [46.325,47.8]×[51.65,52.25] and R5 p1 [49.575,50.6]×[53.3,54.7]); the existing B riser then connects through the via.
- **/MIST_GATE**: R5 pad 2 (51.9125,54) unconnected; via /MIST_GATE is at (45.5,50.05) but the B riser top (45.5,56.5) dangles — the via belongs at (45.5,56.5) (file window or delete+re-add via Konnect). Q2 pad 1 (47.0625,50.05) connects via F (47.06,50.05..45.5,50.05) ✓. R5.2→Q2.1 link is congested (Q2 p2/p3 gap 0.4 mm too narrow for 0.4 trace); candidate: via /MIST_GATE (52.5,53.5) landing on R5.2 pad copper, then detour — re-verify; B (52.5,53.5→50.2) crosses VIN12 B y=52.5 ✗ so a layer hop is required.
- **/IO13**: two vias unconnected to each other + F 5.65 mm track vs via — dangling vias (71.85,17.96), (49.5,37.01), (47.7,37.01) suspected; re-derive.
- **/IO33**: U1 pad 15 (45,19.23) vs via /IO33 (40.6,19.23) gap — F stub (45,19.23)→(48.5,19.23) exists but the (40.6,19.23) via has no track; re-derive.
- **/WATER_LVL**: F 13.2 mm track (29.1,20.3→42.3,20.3) vs via pair — connectivity artifact around vias (29.1,20.9)/(42.3,20.9); re-derive after group 1 fix.
- **/+3V3, /+5V**: dangling track/via pairs (F 3.0 mm +3V3; +5V F 3.2 + B 3.2 + vias) — pre-existing, minor.
- **GND (~24 items)**: J4.2↔J7.2, J1.2↔U6.3, J1.2↔J4.2, U7.2↔J3.2, C4.2↔U3.4, U5.2↔U7.2, J8.2↔U5.2, U6.3↔U3.3, U3.4↔U3.2, U3.4↔U4.2, U4.2↔U1.27, U4.2↔U5.2, U1.27↔U1.14, Q2.2↔J8.2, Q2.2↔Q1.2, R6.2↔Q2.2, Q1.2↔R2.2, R2.2↔J5.2, U1.2↔C1.2, U1.14↔J6.3, J6.3↔C1.2 — phase 7 wires/pours these.

### 0.4 Orphan/dangling vias — file-window cleanup list (no `delete_via` tool; stop pcbnew, edit `fan.kicad_pcb`, relaunch)

Confirmed dangling/dead (measured from disk dumps; re-derive — via_dangling count is 28):
- /SDA (16.4,24) — DEAD, causes 5 errors vs J4 pad 4; uuid `f5b9363f-6d39-44e8-8303-93f207196290`
- /SDA (32.5,49.36), (28.3,49.36), (32.5,47.5) — dangling
- /SCL (22,24), (22.6,38), (21.4,38) — dangling
- /MIST_SW (50.4,51), (68.2,46.4) — dangling
- /WATER_LVL (42.9,19.9) — dangling
- /IO13 (71.85,17.96), (49.5,37.01), (47.7,37.01) — dangling
- /MIST_GATE via misplaced at (45.5,50.05) — should be (45.5,56.5)
- ~19 pre-existing dangling vias from earlier phases — enumerate from `fan-drc.json` via_dangling items.

### 0.5 Current routing inventory (measured from disk after the last save; **re-derive before editing**)

Query pattern (works): regex over `(segment (start x y) (end x y) (width w) (layer "L") (net "/NAME") (uuid "U"))`; coordinates rounded to 6 dp on save (16.4 → 16.399999) — use flexible numeric matching. `find(net,x1,y1,x2,y2)` matches start/end **in order** — direction matters.

- **/SDA**: East: U1.12 (70.4,14.15)→F(72.6,14.15..12.88)→F(72.6..42.2,12.88)→via(42.2,12.88)→B(42.2..37,12.88)→B(37,12.88..12.16)→B(37..38.5,12.16)→U6.5. West branch A: J4.3(13.16,24)→B(13.16..15.8,24)→via(15.8,24)→F(15.8,24..38)→via(15.8,38)→B(15.8..13.04,38)→B(13.04,38..57.5)→B(13.04..20.66,57.5)→B(20.66,57.5..55)→J3.3. West branch B (bridge, fixed 2026-12-10): U5.4(33,48.62)→B(19.5..33,49.5)→via(19.5,49.5)→F(17.5..19.5,49.5)→via(17.5,49.5)→B(17.7,49.5..55)→B(17.7..20.66,55)→J3.3 pad. R3.2 branch: B(31.5,48.62..41.09)→B(31.5..30.1,41.09)→R3.2. **U7.4 unfed (gap).**
- **/SCL**: East: U1.6(70.4,6.53)→F(72.2,6.53..5.26)→F(72.2..42,5.26)→via(42,5.26)→B(42,5.26..5.8)→B(42..37,5.8)→B(37,5.8..9.62)→B(37..38.5,9.62)→U6.4. Mid: B(34.8,9.62..37,9.62)→B(34.8,9.62..46.08)→B(37,46.08..33,46.08)→B(32.5..33,46.08)→U5.3; tap via(33.5,46.08)→F(33.5..30.8,46.08)→F(30.8,46.08..45.09)→F(30.8..30,45.09)→R4.2. U7.3 branch (added 2026-12-10): F(29.5,45.09..44.35)→F(29.5..26,44.35)→F(26,44.35..43.08)→U7.3 ✓. **J3.4, J4.4 unfed (gaps).**
- **/WATER_LVL**: F(8.08,34..28)→F(8.08..15,28)→via(15,28)→B(15..16.6,28)→via(16.6,28)→F(16.6..26.5,28.4)→F(26.5,28.4..28.6)→via(26.5,28.6)→B(26.5,28.6..20.9)→B(26.5..29.1,20.9)→via(29.1,20.9)→F(29.1,20.9..20.3)→F(29.1..42.3,20.3)→F(42.3,20.3..20.9)→via(42.3,20.9)→B(42.3,20.9..30.4)→B(42.3..44.3,30.4)→via(44.3,30.4)→F(44.3..70.4,30.66)→F(70.4,30.66..31.93)→U1.26. **Group-1 conflict at via (44.3,30.4)/U1 pad 23.**
- **/MIST_SW**: B(49,51..57.9)→B(49..67.8,57.9)→via(67.8,57.9)→F(67.8..71.6,57.9)→F(71.6,57.9..57.2); F(68.2,51.4..71.6)→F(71.6,51.4..57.2)→via(71.6,57.2)→B(71.6..76.2,57.2)→via(76.2,57.2)→F(76.2..78.9,57.2)→F(78.9,57.2..57.9)→F(78.9..79.16,57.9)→F(79.16,57.9..55)→J5.3; F(76,57.9..79.16,57.9)+via(76,57.9). **Q2.3 unfed (SMD pad — needs F stub + via at (49,51)); group-2 conflicts vs +5V.**
- **/VIN12**: B(22.5,27.5..41), B(18.5..22.5,41), B(18.5,41..51.7), B(18.5..24,51.4), B(24,51.4..52.5), B(24..31..55,52.5); F(32,24..26), F(29.05,26..27.5), F(32..29.05,26), F(22.5..29.05,27.5), F(3..22.5,41), F(3,44..41), F(55,52.5..50.5); vias (22.5,41),(55,52.5),(22.5,27.5),(36.5,52.5).
- **/+3V3**: F trunks y=52.5 (3–10.5, 10.5–35.5), risers x=0.85 (24..52.5), x=23.5 (38..52.5), x=31.5 (41..52.5), x=35.5 (33.58..52.5), x=81.5 (10.9..48.7); F(76.5..46.5,48.7), F(35.5..38.5,33.58), F(31.5..29.5,42.91/46.91), F(31.5..33,41), F(32,52.5..55), F(10.5,52.5..55), F(51.5,48.7..52.5), B(46.5,48.7..1.45); vias (46.5,48.7),(46.2,33.2),(46.5,1.45),(24,41),(20,52.5).
- Other nets (+5V, FAN_SW, FAN_GATE, FAN_DRIVE, MIST_EN, MIST_GATE, STEP, DIR, IO13/14/16/17/18/32/33, VMOT, FUSED_12V, +12V_IN): inventory in prior session dumps; **re-derive from disk** — do not trust old UUID lists (UUIDs change on every `modify_trace`; re-query before each batch).

### 0.6 Verified design corridors and decisions (do not re-litigate without new measurements)

- +3V3 west riser x=0.85; +5V east trunk x=81.2; +3V3 east riser x=81.5; VIN12 south detour y=51.4/52.5; IO32 descent x=50.5; IO13 via x=47.5 B riser; IO33 riser x=48.5, F run y=35.74.
- I2C east feed on B y=5.8 (SCL) / B y=12.88 (SDA); SCL B riser x=34.8; SDA west drop originally x=20.2 (deleted — conflicts resolved by the 17.5/19.5 bridge).
- WATER_LVL corridor: F y=28.4 → B x=26.5 → F y=20.3 (lowered from 20.9 to clear U3 pad 3 +5V at (38.5,21.58)) → B x=42.3 → via (44.3,30.4) → F y=30.66 → U1.26.
- MIST_SW corridor: B x=49 → B y=57.9 → via (67.8,57.9) → F (avoids MIST_EN B riser x=67 and FAN_SW vias).
- SDA bridge (fixed 2026-12-10): via (17.5,49.5) → F hop x=18.5 (VIN12 B riser) → via (19.5,49.5) → B y=49.5 → U5.4. Clears: VIN12 B riser x=18.5 by 0.2, U7 pad 5 by 0.29, +3V3 via (20,52.5) avoided by staying y≤49.7.
- Blocked corridors (measured, do not retry): B bridge y=49.5 east of x=19.5 crosses VIN12 riser ✗; y=52.2 crosses +3V3 via (20,52.5) ✗; y=53.x fails J3.3 pad (0.1) or +3V3 via ✗; F west of +3V3 risers x=23.5/31.5/35.5 ✗; Q2 p2/p3 gap 0.4 mm too narrow for 0.4 trace ✗; R5.2→Q2.1 direct F path crosses Q2 p2 GND ✗.

### 0.7 Tool quirks (accumulated; confirmed)

- `route_trace`: `{board: FULL abs path, net_name: "/NAME", layer: "F.Cu"|"B.Cu", width, x1,y1,x2,y2}`. `add_via`: `{board, net_name, x, y}` (defaults drill 0.4/pad 0.8; passing size/drill fails silently).
- `delete_trace` needs FULL uuid; 8-char prefixes fail silently. UUIDs change on every `modify_trace` → re-query before each batch.
- `run_drc` accepts only `{board}` (+`timeout_ms`); `format`/`output_file`/`json_path` rejected. CLI redirect yields empty file — parse `fan-drc.json` in the board dir.
- Konnect edits are in-memory until `save_project` (no arguments). Disk greps show STALE geometry until saved. Query UUIDs from disk only after a save.
- Batches ≤16 ops (phase5.md lesson 4); large `kicad_batch` payloads hit the output token limit and do not execute — split.
- No `delete_via`/zone-delete tool → file window with pcbnew stopped (see §2 recovery + §0.4).
- Python helper: pass coords through `map(float,(...))` before arithmetic (saved coords can be strings).
- SMD pads exist on F.Cu only — a B.Cu trace cannot connect to them (caused the Q2.3 gap).
- DRC is not fully deterministic; re-run before judging.

### 0.8 Next steps (ordered)

1. Fix the 59 errors by group (§0.2): start with group 1 (WATER_LVL/IO14 — move x=42.3 riser or re-enter), then group 4 (SCL x=34.8 vs VMOT), then groups 2/3/8/9 (MIST_SW/FAN_SW/MIST_EN vs +5V/+3V3), then the crossings (§0.2 item 6), then group 7 (IO32 vs WATER_LVL via).
2. Wire the signal gaps (§0.3): U7.4 (SDA), J3.4/J4.4 (SCL), Q2.3 (MIST_SW F stub + via (49,51)), R5.2 (MIST_GATE) + relocate the MIST_GATE via, IO13/IO33/WATER_LVL artifacts, +3V3/+5V dangling pairs.
3. Save, re-run DRC, iterate to 0 errors.
4. File window (pcbnew stopped): delete orphan vias (§0.4) + dangling tracks; relaunch pcbnew; re-verify.
5. Phase 7 — GND: wire the ~24 GND unconnected items, GND pour + refill (`run_drc {refill_zones:true, sync_live_board:true}` or CLI), final DRC to 0 errors.
6. Phase 6 verification per §6: `run_erc`, `export_netlist_summary`, confirm `min_through_hole_diameter` 0.2 in `fan.kicad_pro`.

### 0.9 Key pad coordinates (measured; re-derive if footprints move)

- U1 (45,1.45) r0, left x=45, right x=70.4, pitch 2.54 from y=1.45: p1 /+3V3 (45,1.45); p2 /GND (70.4,1.45); p4 /FAN_DRIVE (70.4,3.99); p6 /SCL (70.4,6.53); p12 /SDA (70.4,14.15); p13 /IO32 (45,16.69); p14 /GND (70.4,16.69); p15 /IO33 (45,19.23); p16 /MIST_EN (70.4,19.23); p18 /IO18 (70.4,21.77); p19 /STEP (45,24.31); p21 /DIR (45,26.85); p23 /IO14; p25 unconnected-(IO12) (45,31.93); p26 /WATER_LVL (70.4,31.93); p27 /GND (45,34.47); p29 /IO13 (45,37.01); p37 /+5V.
- U3 (38.5,16.5) r0: p1 /+12V_IN (38.5,16.5), p2 /GND (38.5,19.04), p3 /+5V (38.5,21.58), p4 /GND (38.5,24.12). U4 (38.5,28.5): p3 (38.5,33.58). U5 (33,41): +3V3 (33,41), GND (33,43.54), SCL (33,46.08), SDA (33,48.62). U6 (38.5,2): FUSED_12V (38.5,2), +12V_IN (38.5,4.54), GND (38.5,7.08), SCL (38.5,9.62), SDA (38.5,12.16). U7 (26,38): p1 (26,38), p2 (26,40.54), SCL (26,43.08), SDA (26,45.62), ADDR-unconnected (26,48.16).
- J2 (3,44): p2 /FAN_SW (8.08,44). J3 (10.5,55): p1 +3V3 (10.5,55), p2 GND (15.58,55), p3 /SDA (20.66,55), p4 /SCL (25.74,55). J4 (3,24): p2 /GND (8.08,24), p3 /SDA (13.16,24), p4 /SCL (18.24,24). J5 (69,55): /+5V (69,55), /GND (74.08,55), /MIST_SW (79.16,55). J7 (3,34): p2 /WATER_LVL (8.08,34). J8 (32,55): p2 /GND, p3 /IO32 (42.16,55).
- D1 (55,52.5) r90: p1 /FAN_SW (55,54.5), p2 /VIN12 (55,50.5). Q1 (60,51): (59.062,50.05)/(59.062,51.95)/(60.938,51). Q2 (48,51): (47.062,50.05)/(47.062,51.95)/(48.938,51). R1 (64,51) r−90: (64,51.913)/(64,50.088). R2 (62,55) r−90: (62,55.913)/(62,54.088). R3 (29.5,42) r90: p1 +3V3 (29.5,42.91), p2 /SDA (29.5,41.0875). R4 (29.5,46) r90: p1 +3V3 (29.5,46.91), p2 /SCL (29.5,45.0875). R5 (51,54): p1 /MIST_EN (50.087,54), p2 /MIST_GATE (51.9125,54). R6 (47,56.5): (46.087,56.5)/(47.912,56.5).
- Design rules: 0.2 mm copper clearance; 0.25 mm hole clearance; 0.5 mm edge clearance; power 0.6–1.0 mm, signals 0.4 mm; via drill 0.4/pad 0.8. Stackup fixed 2 layers. No freerouting (no java) — hand-placed geometry, DRC as sole oracle.

### 0.10 Recovery if pcbnew dies

Kill stale kicad app + all pcbnew instances by explicit PID; clear `/tmp/kicad/api*.sock`, `/tmp/kicad/api.lock`, `fan/~fan.kicad_pcb.lck`, `fan/~fan.kicad_pro.lck`; relaunch `cd .../fan && DISPLAY=:10.0 setsid pcbnew fan.kicad_pcb >/tmp/pcbnew.log 2>&1 &`; verify with `kicad_status`; reload toolsets (`project, pcb_board, pcb_components, pcb_routing, verification`). Last-known-good: pcbnew pid 3561, konnect daemon port 45771 (will differ after restart — read `/tmp/pi-kicad-daemon-*/daemon-*.toml`).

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

**SUPERSEDED for PCB state by §0 (RESUME BRIEF, 2026-12-10).** Sections below are historical; §0.8 is the live ordered TODO.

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

## 8. Undo paths

- This handout: delete `/home/agent/workspace/testkicad/fan-qwen4/HANDOUT.md`.
- Whole design: delete `fan.kicad_sch`, `fan.kicad_pcb`, `sym-lib-table`, `fp-lib-table`, and `/home/agent/.pi/kicad-symbols/fan_qwen4.kicad_sym`.
- Phase 4: revert the board with `git checkout e166e3f -- fan/fan.kicad_pcb` (with pcbnew stopped); the footprint field reverts by changing `fan_qwen4.kicad_sym:827` and the two `fan.kicad_sch` occurrences back to `Connector_PinHeader_2.54mm:PinHeader_2x19_P2.54mm_Vertical`; backups `/tmp/fan.kicad_sch.pre-devkitc-fp` and `/tmp/fan_qwen4.kicad_sym.pre-devkitc-fp` exist but `/tmp` is volatile.
- Project-file edit (min hole 0.2): revert `min_through_hole_diameter` to 0.3 in `fan.kicad_pro` (only needed if the U1 shield vias are removed anyway — they are gone with the WROOM footprint).
