# HANDOUT — fan-qwen4 continuation

Purpose: self-contained brief so a new chat can continue this KiCad project without re-deriving context.
State below is measured at the time of writing; re-verify with `run_drc` and `run_erc` before editing.

## 1. Project and current state (measured)

- Project dir: `/home/agent/workspace/testkicad/fan-qwen4/fan/` (`fan.kicad_pro`, `fan.kicad_sch`, `fan.kicad_pcb`, `sym-lib-table`)
- Symbol library: `/home/agent/.pi/kicad-symbols/fan_qwen4.kicad_sym` (registered in `sym-lib-table`; lib_id form `fan_qwen4:<SYMBOL>`)
- Schematic: **Phase 3 DONE (2026-12-09)** — ERC 0 errors / 0 warnings (measured after final fix). 28 parts + 5 PWR_FLAGs. U1 = `ESP32_DEVKITC_38`; U2/C2/C3 removed. Wiring is stub + net label per pin (`connect_to_net`), no drawn wires. **Schematic and PCB now diverge** — sync is Phase 4 (PCB still has old U2/C2/C3 footprints and the WROOM U1 footprint).
- PCB: **90 x 60 mm** (Phase 2 rescale DONE, 2026-12-09), sharp-corner Edge.Cuts rectangle (0,0)-(90,60). 13 component footprints + 4 M3 mounting holes (H1-H4) placed at new positions (table in section 3). **No tracks, no vias, no zones** — old 45x35 routing (35 segments, 2 vias) and both GND pours were deleted; routing and pours are Phase 5 work.
- DRC (last run, saved file): 23 errors — ALL `unconnected_items` (expected mid-phase; every net floats until Phase 5 routing). 55 warnings, all cosmetic silk. 0 clearance/courtyard/other errors. `schematic_parity: 5` (uninterpreted; was 1 pre-rescale — likely mid-phase artifact, recheck after Phase 4 sync).
- Known cosmetic residual: U1 shield pad 39 (22 PTH segments, 0.2 mm holes, no net) — allowed only because `min_through_hole_diameter` is 0.2 in `fan.kicad_pro` (verified still 0.2 after both Phase-2 `save_project` runs; re-verify after any future save).
- Undo: `backup/fan.kicad_pcb.pre-phase2` restores the 45x35 routed state.

## 2. Environment and IPC (documented — fragile, follow exactly)

- KiCad 10.0.7; Konnect 0.13.0 binary: `/home/agent/.local/share/kicad/10.0/3rdparty/plugins/com_github_mixelpixx_konnect/bin/konnect`; daemon HTTP `POST http://127.0.0.1:31337/mcp`; `kicad-cli` at `/usr/bin/kicad-cli`.
- PCB tools need pcbnew running with the board open and owning `/tmp/kicad/api.sock`. The project manager does NOT handle `GetOpenDocuments` — run pcbnew directly:
  `cd <project dir> && DISPLAY=:10.0 setsid pcbnew fan.kicad_pcb &`
- If IPC breaks: check `ps aux | grep pcbnew`, remove a stale `/tmp/kicad/api.sock`, relaunch as above. Daemon restarts unload toolsets — re-`load_toolset` before use.
- Loaded toolsets in the last session: `project, sch_components, sch_wiring, sch_analysis, sch_export, library, pcb_board, pcb_components, placement, verification, editor_navigation, pcb_routing`.
- Never run parallel `kicad_call` mutations on one file; use `kicad_batch` (strictly sequential).

## 3. Current parts and nets (measured from netlist `/tmp/fan_qwen4.net`)

Current placement (90x60 board, Phase 2, measured via `get_component_pads`/`get_board_extents`):

| Ref | Part | Footprint | Pos (x, y, rot) |
|---|---|---|---|
| J1 | CONN2 "12V IN" | TerminalBlock_bornier-2_P5.08mm | 14, 4, 0 |
| D2 | SCHOTTKY SS34 | Diode_SMD:D_SMA | 7, 16, 0 |
| C4 | CAP 10u | C_0805_2012Metric | 13, 16, 0 |
| C1 | CAP 100n | C_0805_2012Metric | 15, 24, 0 |
| U2 | AMS1117-3.3 | SOT-223 | 7, 24, 0 |
| C3 | CAP 10u | C_0805_2012Metric | 7, 32, 0 |
| C2 | CAP 22u | C_0805_2012Metric | 12, 32, 0 |
| J2 | CONN2 "FAN 12V" | TerminalBlock_bornier-2_P5.08mm | 3, 44, 0 |
| U1 | ESP32-WROOM-32E | RF_Module:ESP32-WROOM-32 | 73, 28, 270 |
| D1 | SS14 flyback | D_SMA | 55, 50, 90 |
| Q1 | AO3400 | SOT-23 | 60, 50, 0 |
| R1 | 100R gate | R_0805_2012Metric | 66, 50, 270 |
| R2 | 10k pull-down | R_0805_2012Metric | 62, 55, 270 |
| H1-H4 | MountingHole_3.2mm_M3 | (NPTH) | 4,4 / 79,4 / 86,56 / 4,56 |

U1 antenna check (measured): at (73, 28) rot 270 the module fab body spans x 63.24-88.74, y 18.25-37.75 — antenna tip at x 88.74, **1.26 mm inset from the right edge, fully inside Edge.Cuts** (user rule satisfied). The footprint's antenna keep-out courtyard (local x -24..24, y -9.8..-30.74) maps to global x 82.8-103.7, y 4-52 and hangs off the board edge — that is a no-copper recommendation zone, not physical module; mounting holes H2 (79,4) and H3 (86,56) were placed outside it after DRC courtyard errors at the original corner positions.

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

Rotation convention (measured, 45x35 board era): KiCad rot 90 maps local (px,py) -> (fx+py, fy-px); rot 270 maps (px,py) -> (fx-py, fy+px). On the old 45x35 board, ESP32 at rot 270 put the antenna keepout wing off the right edge (X 44.3-65.2). OBSOLETE after rescale: the new board must keep the antenna fully inside Edge.Cuts (user rule) — re-derive U1 rotation/position on the 90x60 board.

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
| Board rescale | **A — 90 x 60 mm, one board** (chosen 2026-12; 70x50 rejected: ~3,900 mm² component subtotal exceeds 3,500 mm² board area) | Delete Edge.Cuts, then set_board_size; re-place all refs. **Antenna rule (user, hard): the ESP32 antenna must sit fully inside the board outline — no edge overhang** (mechanical-break risk in the greenhouse cabinet). Place the antenna end flush-inset along an edge, all copper inside Edge.Cuts. Same base-tier PCB price applies to 90x60 (JLC base tier to 100x100 mm). |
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

**Phase 4 — sync**
- `update_pcb_from_schematic` dry run, then apply with `dry_run:false` + `expected_plan_revision`. Expect: U2/C2/C3 footprints removed; U1 footprint swapped RF_Module:ESP32-WROOM-32 -> PinHeader_2x19 (watch footprint-mismatch handling — may need manual delete of the old U1 footprint first); J1.1 pad net becomes `/VBAT`; ~19 new footprints appear (plan their 90x60 positions before or after sync); old U1 shield pad 39 vias disappear with the footprint swap (then `min_through_hole_diameter` 0.2 is no longer load-bearing). Watch for `footprint_pad_missing` on module headers if clone pin orders differ.

**Phase 5 — layout and routing**
- Route motor path first (widest traces), then 12 V distribution, then logic. Keep the DevKit antenna end clear (carrier fully inside Edge.Cuts; antenna end = header pads 1/2 orientation — document the socket orientation on the silk at placement).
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
- Phase-3 tool quirks (confirmed 2026-12-09): `delete_schematic_component` removes the symbol and its no-connect flags but LEAVES stub wires and net labels orphaned — delete labels (`delete_schematic_net_label {schematic, net, x, y}`) and wires (by uuid) manually; ERC `isolated_pin_label` warnings reveal leftovers. `connect_to_net` schema `{schematic, reference, pin_number, net}` and writes the net text verbatim — pass WITHOUT leading slash. `batch_add_no_connect {schematic, positions:[{x,y}]}` — coordinates are global pin endpoints (global = instance + local, with global_y = iy - ly, KiCad y-down). `update_symbols_from_library {schematic}` picks up library pin-type edits (no pin moves -> no refusal). ERC errors on unconnected PASSIVE pins too (not just inputs) — e.g. ADS1115 ADDR needed a no-connect flag. KiCad 10 schematic wires use `(pts (xy ..)(xy ..))`, not start/end.

## 8. Undo paths

- This handout: delete `/home/agent/workspace/testkicad/fan-qwen4/HANDOUT.md`.
- Whole design: delete `fan.kicad_sch`, `fan.kicad_pcb`, `sym-lib-table`, and `/home/agent/.pi/kicad-symbols/fan_qwen4.kicad_sym`.
- Project-file edit (min hole 0.2): revert `min_through_hole_diameter` to 0.3 in `fan.kicad_pro` (only needed if the U1 shield vias are removed anyway).
