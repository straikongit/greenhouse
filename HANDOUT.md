# HANDOUT — fan-qwen4 continuation

Purpose: self-contained brief so a new chat can continue this KiCad project without re-deriving context.
State below is measured at the time of writing; re-verify with `run_drc` and `run_erc` before editing.

## 1. Project and current state (measured)

- Project dir: `/home/agent/workspace/testkicad/fan-qwen4/fan/` (`fan.kicad_pro`, `fan.kicad_sch`, `fan.kicad_pcb`, `sym-lib-table`)
- Symbol library: `/home/agent/.pi/kicad-symbols/fan_qwen4.kicad_sym` (registered in `sym-lib-table`; lib_id form `fan_qwen4:<SYMBOL>`)
- Schematic: ERC 0 errors / 0 warnings. Wiring is stub + net label per pin (`connect_to_net`), no drawn wires.
- PCB: 45 x 35 mm, sharp-corner Edge.Cuts rectangle (4 `gr_line`). 13 footprints placed and rotated, routed (35 segments, 2 vias), GND pours on F.Cu + B.Cu refilled with thermal relief.
- DRC (last run, `refill_zones:true, sync_live_board:true`): 0 errors, 0 unconnected, 49 warnings (all cosmetic `silk_overlap` / `silk_over_copper`). `schematic_parity: 1`.
- Known cosmetic residual: U1 shield pad 39 (22 PTH segments, 0.2 mm holes, no net) — allowed only because `min_through_hole_diameter` was relaxed to 0.2 in `fan.kicad_pro`.

## 2. Environment and IPC (documented — fragile, follow exactly)

- KiCad 10.0.7; Konnect 0.13.0 binary: `/home/agent/.local/share/kicad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/bin/konnect`; daemon HTTP `POST http://127.0.0.1:31337/mcp`; `kicad-cli` at `/usr/bin/kicad-cli`.
- PCB tools need pcbnew running with the board open and owning `/tmp/kicad/api.sock`. The project manager does NOT handle `GetOpenDocuments` — run pcbnew directly:
  `cd <project dir> && DISPLAY=:10.0 setsid pcbnew fan.kicad_pcb &`
- If IPC breaks: check `ps aux | grep pcbnew`, remove a stale `/tmp/kicad/api.sock`, relaunch as above. Daemon restarts unload toolsets — re-`load_toolset` before use.
- Loaded toolsets in the last session: `project, sch_components, sch_wiring, sch_analysis, sch_export, library, pcb_board, pcb_components, placement, verification, editor_navigation, pcb_routing`.
- Never run parallel `kicad_call` mutations on one file; use `kicad_batch` (strictly sequential).

## 3. Current parts and nets (measured from netlist `/tmp/fan_qwen4.net`)

| Ref | Part | Footprint | Pos (x, y, rot) |
|---|---|---|---|
| J1 | CONN2 "12V IN" | TerminalBlock_bornier-2_P5.08mm | 3, 5, 0 |
| D2 | SCHOTTKY SS34 | Diode_SMD:D_SMA | 6, 12, 0 |
| C4 | CAP 10u | C_0805_2012Metric | 12, 12, 0 |
| U2 | AMS1117-3.3 | SOT-223 | 8, 19, 0 |
| C3 | CAP 10u | C_0805_2012Metric | 7, 25, 0 |
| C2 | CAP 22u | C_0805_2012Metric | 11, 25, 0 |
| C1 | CAP 100n | C_0805_2012Metric | 19, 12, 0 |
| U1 | ESP32-WROOM-32E | RF_Module:ESP32-WROOM-32 | 34.5, 17.5, 270 |
| R1 | 100R gate | R_0805_2012Metric | 43, 29, 270 |
| R2 | 10k pull-down | R_0805_2012Metric | 41, 32, 270 |
| Q1 | AO3400 | SOT-23 | 37, 31, 0 |
| D1 | SS14 flyback | D_SMA | 33, 31, 90 |
| J2 | CONN2 "FAN 12V" | TerminalBlock_bornier-2_P5.08mm | 3, 30, 0 |

Nets (7 + 4 no-connect): `/+12V_IN` (J1.1, D2.1) · `/VIN12` (D2.2, C4.1, U2.3, D1.2, J2.1) · `/+3V3` (U2.2, U2.4 tab, C3.1, C2.1, C1.1, U1.2) · `/GND` (J1.2, C4.2, U2.1, C3.2, C2.2, C1.2, U1.1, R2.2, Q1.2) · `/FAN_DRIVE` (U1.37, R1.1) · `/FAN_GATE` (R1.2, R2.1, Q1.1) · `/FAN_SW` (Q1.3, D1.1, J2.2). No-connect by design: U1 EN(3), IO0(25), RX0(34), TX0(35).

Rotation convention (measured): KiCad rot 90 maps local (px,py) -> (fx+py, fy-px); rot 270 maps (px,py) -> (fx-py, fy+px). ESP32 at rot 270 puts the antenna keepout wing off the right edge (X 44.3-65.2). Do not rotate U1 back to 90/0.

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
- `get_footprint_info`: `footprint_path`, toolset `library`.

## 5. Planned extensions — decisions made so far (user, this session)

| Item | Decision | Status |
|---|---|---|
| Buck 12 V -> 5 V (keep AMS1117 as 5 V -> 3.3 V) | **Module**, not bare IC | Decided; module model TBD |
| NEMA17 driver (A4988 / DRV8825 / TMC2208 clone) | **Module header**, not bare IC | Decided; clone model TBD |
| Temp/humidity sensor — **2 units**, external, plugged in via connectors | Planned | Part (SHT3x vs BME280) and connector type: OPEN; both share one I2C bus (distinct addresses via ADDR/SDO) |
| RTC (DS3231M, I2C 0x68, built-in crystal + CR1220) | **Confirmed** (requested twice) | IC + holder vs module header: OPEN |
| Mist maker module (added late) | Planned | 5 V vs 12 V variant; control method: OPEN |
| All peripherals external — fan, mist maker, NEMA17, both sensors | Board provides connectors | Connector family per peripheral: OPEN (candidates below) |
| Power input — solar panel / battery, not a 12 V adapter | Decided | Battery chemistry/voltage: OPEN; charge controller on-board vs off-board: OPEN |
| Solar/battery measurement module on the board | Decided | INA219 module (I2C: V+I+P) vs resistor divider into ESP32 ADC: OPEN |
| Board rescale | OPEN | A: rescale ~70x50 mm one board; B: keep 45x35 + daughter; C: buck first only |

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
| 12 V fan | yes | Already J2 terminal block | P5.08 terminal (existing) |
| NEMA17 motor | yes | Driver module on board; motor lands on module terminals or a dedicated connector | OPEN |
| Mist maker module | yes | Connector; if MOSFET-switched on board, 3-pin (switched+, GND, control) | 2-3 pin terminal/header, OPEN |
| Temp/humidity sensor #1, #2 | yes | 4-pin each (VCC/GND/SDA/SCL), daisy-chained on the same I2C bus | 4-pin header or JST-PH, OPEN |
| Solar panel (if charge controller on board) | yes | 2-pin input | P5.08 terminal, OPEN |
| Battery | yes | 2-pin input + measurement tap | P5.08 terminal or JST, OPEN |

Two-sensor addressing (documented): SHT3x ADDR pin selects 0x44/0x45; BME280 SDO selects 0x76/0x77 — two devices share one bus with one shared 4.7k pull-up pair. RTC (0x68) and an INA219 (0x40-0x45 via ADDR) can coexist on the same bus.

Power input change: J1 currently means "12V IN" from an adapter. With solar/battery input, J1 becomes the battery (or panel+controller) input. If the battery is not 12 V, the `/+12V_IN` / `/VIN12` net names and the buck input range must be re-derived (inferred). Battery chemistry/voltage (1S/2S/3S Li-ion, LiFePO4, lead-acid) is OPEN and fixes: buck input range, measurement range, connector ratings, charge-controller choice.

Measurement module options (inferred, verify at selection):
- INA219 module (I2C, 0-26 V bus, 0.1 R shunt): battery voltage + charge/discharge current + power, one module. Recommended default.
- Resistor divider into an ESP32 ADC pin: voltage only, no current. ESP32 ADC1 = GPIO32-39 (GPIO34-39 input-only); ADC2 is unusable while Wi-Fi is active (documented, Espressif) — use ADC1. ESP32 ADC is non-linear; calibrate or add an external ADC.
- Charging path: on-board solar charge controller (e.g., CN3791 MPPT module) vs off-board controller with measurement only at the battery terminals — OPEN.

## 6. TODO for the next chat (ordered)

**Phase 0 — decisions to collect from the user**
1. Board rescale A/B/C (section 5).
2. Buck module model + how it mounts (header pins vs screw terminals).
3. Stepper driver clone (A4988 / DRV8825 / TMC2208) + header pinout.
4. Sensors: 2x; part (SHT3x vs BME280); connector type (4-pin header vs JST-PH); addressing (ADDR/SDO) — both on one I2C bus.
5. RTC: DS3231M SO-8 + CR1220 holder vs module header.
6. Mist maker: 5 V vs 12 V variant; controlled (MOSFET) vs manual switch; water-level sensor yes/no; connector pinout.
7. Battery: chemistry and voltage (1S/2S/3S Li-ion, LiFePO4, lead-acid?) — fixes buck input range, measurement range, connector ratings.
8. Charge controller: on-board solar charge controller (e.g., CN3791 MPPT module) vs off-board controller with measurement only at battery terminals.
9. Measurement module: INA219 (I2C) vs resistor divider into ESP32 ADC1 vs external ADC.
10. Connector family per external peripheral (P5.08 terminal vs JST vs header); motor landing on driver-module terminals vs a dedicated board connector.
11. Fuse rating and input routing once battery voltage is known.

**Phase 1 — symbol library (`fan_qwen4.kicad_sym`)**
- Extend `ESP32_WROOM32`: add SDA, SCL, STEP, DIR, MIST_EN (and optionally a battery/water ADC pin). Map new symbol pins to WROOM pad numbers (verify against the module datasheet; candidate free GPIOs 4, 13, 14, 16, 17, 18, 19, 21, 22, 25, 26, 27, 32, 33 — avoid 0/2/12/15 strapping and 6-11 flash). Keep `(power)`/`power_out` on GND/3V3 pins.
- Add symbols/footprints: buck module header, stepper driver header, mist maker connector (2-3 pin), **two** 4-pin sensor connectors, battery/solar input terminal, motor connector if dedicated, DS3231M (SO-8) + CR1220 holder if IC route, INA219 module header or divider resistors (+ optional external ADC), fuse holder/polyfuse if chosen. Prefer simple pin-header footprints for modules.

**Phase 2 — board rescale (if A)**
- `delete_graphics {layer:"Edge.Cuts"}` then `set_board_size {width:70, height:50}` (order matters; arcs block it). Re-place all existing refs; keep U1 rot 270 and the antenna wing over the edge. Add mounting holes (`add_mounting_hole`).

**Phase 3 — schematic**
- Place new components; wire with the established stub + `connect_to_net` pattern (batch, <=35 ops per call). New nets: I2C bus (SDA/SCL + one shared 4.7k pull-up pair to 3V3; shared by 2 sensors + RTC + INA219 if selected), STEP, DIR, MIST_EN, motor supply (VMOT), 5 V rail, solar/battery input (VIN) + measurement sense node.
- Run `run_erc`; fix before sync.

**Phase 4 — sync**
- `update_pcb_from_schematic` dry run, then apply with `dry_run:false` + `expected_plan_revision`. Watch for `footprint_pad_missing` (map symbol pin names to pad numbers, as done for U1) and unnetted tab pads (assign `(net ...)` directly if the symbol lacks the pin).

**Phase 5 — layout and routing**
- Route motor path first (widest traces), then 12 V distribution, then logic. Keep the ESP antenna area clear. GND pours after routing; `run_drc {refill_zones:true, sync_live_board:true}`.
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

## 8. Undo paths

- This handout: delete `/home/agent/workspace/testkicad/fan-qwen4/HANDOUT.md`.
- Whole design: delete `fan.kicad_sch`, `fan.kicad_pcb`, `sym-lib-table`, and `/home/agent/.pi/kicad-symbols/fan_qwen4.kicad_sym`.
- Project-file edit (min hole 0.2): revert `min_through_hole_diameter` to 0.3 in `fan.kicad_pro` (only needed if the U1 shield vias are removed anyway).
