# fan-qwen4 Greenhouse Controller — Bill of Materials

Scope: 1×1 m solar-powered greenhouse prototype, driven by the fan-qwen4 board
(90×60 mm, 2-layer, Freerouting-routed, 0 DRC errors — see HANDOUT.md §0).
Control: ESP32-DevKitC V4 (WROOM-32E), inside+outside temp/humidity (BME280 ×2),
12 V fan with tacho/PWM, RTC, ultrasonic mist maker (5 V, low-side switched),
INA219 battery monitor, TMC2208/NEMA17 stepper branch, solar charging via off-board
PWM controller into a 4S LiFePO₄ pack. No software included.

Supersedes `/home/agent/workspace/greenhouse/bom.md` (moved here 2026-12-10). That file
described an earlier architecture: DHT22 ×2, IRLZ44N ×2, 2-channel relay for a linear
actuator, 7 Ah battery, 12 V mist maker. The built design (HANDOUT.md §3/§5) uses
BME280 ×2, AO3400 ×2, no relay, 12 Ah 4S pack, 5 V mist module. The linear-actuator
roof vent from the original greenhouse brief is NOT on this board — open item, see
"Design gaps" at the bottom.

Price labels: "measured" = price seen in a shop listing 2026-12-07 (unchanged items
carried over from the original BOM; volatile). "est." = estimate, NOT verified —
items new to this design have not been re-sourced. All shops ship from within the EU.

## Order 1 — Reichelt (shipping 5,95 €)

| # | Item | Product ID / art. no. | Price | Qty / Subtotal | Link |
|---|------|----------------------|-------|----------------|------|
| 1 | ESP32-DevKitC V4, ESP32-WROOM-32E (socketed on 2×19 headers, user-owned board) | ESP32DEVKITC32E | 11,80 € (measured) | 1 / 11,80 € | https://www.reichelt.de/de/de/shop/produkt/entwicklungsboard_esp32-wroom-32e-341303 |
| 2 | BME280 I²C module, 3.3/5 V, with header — sensors at 0x76 and 0x77 (SDO low/high) | — (not yet sourced) | ~2–4 € ea est. | 2 / ~4–8 € est. | — |
| 3 | DS3231 RTC module (U5, 0x68) | art. 224214 | 4,60 € (measured) | 1 / 4,60 € | https://www.reichelt.de/de/de/shop/produkt/raspberry_pi_-_real-time-clock-modul_rtc_ds3231-224214 |
| 4 | LM2596 buck, **fixed 5 V version, input 4.5–40 V** (U3; covers the 11–14.6 V bus with margin, no trim pot) | art. 282577 | 2,80 € (measured) | 1 / 2,80 € | https://www.reichelt.de/de/de/shop/produkt/entwicklerboards_-_spannungsregler_dc_dc-wandler_lm2596-282577 |
| 5 | Fan: LC-CF-120-PRO (LC-Power), 120×120×25 mm, 12 V (9.6–13.8 V), **0.14 A rated / 0.17 A max**, 4-pin PWM connector | — (not yet sourced) | ~8–12 € est. | 1 / ~8–12 € est. | — |

Note on item 4: the Reichelt listing measured 2026-12-07 reads 4,75–24 V in; HANDOUT
§0.10 resolved the requirement as fixed-5 V, 4.5–40 V input. The 24 V-limited variant
still covers the 14.6 V charge ceiling, but confirm fixed-5 V (not ADJ) on the unit
received; if ADJ, set the trim to 5.00 V before mounting.

Note on item 5: fan spec documented from hifitest.de / lc-power.com (HANDOUT §0.10).
The board's J2 is a 4-pin P5.08 terminal: /VIN12 (always hot), /FAN_SW (switched
return to Q1 drain), /FAN_TACH → IO34, /FAN_PWM → IO5. Floating PWM = full speed.

Removed vs the old BOM: relay module (art. 242810) — the design has no relay;
DHT22 ×2 (art. 224218) — superseded by BME280; IRLZ44N ×2 (art. 129819) — replaced by
AO3400 SOT-23 (item below); Inter-Tech Argus fan (art. 355444) and the SUNON alternative
(art. 260582) — superseded by the resolved LC-CF-120-PRO.

## Order 2 — Modules and semiconductors (est., not individually sourced)

| # | Item | Design role | Est. price |
|---|------|-------------|-----------|
| 6 | TMC2208 clone module, socketed 2.54 mm header (U4) | NEMA17 driver; VMOT on its own fused 3 A branch (F2) | ~3–5 € est. |
| 7 | NEMA17 stepper motor | Vent/actuator mechanism alternative — see "Design gaps" | ~10–15 € est. |
| 8 | INA219 module, 0.1 R shunt, ADDR→GND (U6, 0x40) | Pack voltage + charge/discharge current, after the 5 A fuse | ~2–3 € est. |
| 9 | AO3400 N-MOSFET, SOT-23 (Q1 fan switch, Q2 mist switch) | Low-side switch, ≤2 A per channel; gate via 100 Ω + 10 kΩ pull-down (R1/R2, R5/R6 on-board) | ~0.20 € ea est. |
| 10 | Diodes: SS34 (D2, 3 A input protection), SS14 (D1, flyback) | Per HANDOUT §3 | ~0.50 € pair est. |
| 11 | ADS1115 module (U7) — **DNP candidate**, reserved expansion | Frees ADC pins if ESP32 ADC non-linearity matters | ~2–3 € est., optional |
| 12 | SSD1306/SH1106 I²C OLED (planned, HANDOUT §0.10 decision 5) | Status display; shares SDA/SCL, address 0x20–0x5F free; **needs SDA/SCL added to J6 or tapped from a sensor connector** | ~3–5 € est., optional |
| 13 | Passives: R1 100 Ω, R2 10 k, R3/R4 4.7 k (I²C pull-ups), R5 100 Ω, R6 10 k, R7 10 k (tach pull-up, added §0.11), R8 1 k (PWM series, added §0.11), C1 100 n, C4 10 µ | On-board, 0805 or through-hole per footprint | ~1 € total est. |

Module header pin orders are design assumptions (HANDOUT §6, Phase 1): confirm each
clone against its silkscreen at build time. I²C bus map: BME280 0x76/0x77, DS3231 0x68,
INA219 0x40 — no conflicts; audit module pull-ups and remove duplicates.

## Order 3 — Power (charge path stays off-board)

| # | Item | Design role | Price |
|---|------|-------------|-------|
| 14 | Victron BlueSolar PWM-Light, 12/24 V, 10 A | Charge controller; must absorb at 14.4–14.6 V, avoid equalization > 15 V | 21,00 € (measured, Conrad art. 1972425) |
| 15 | Solar panel 20 W mono, 12 V class (420×360×25 mm) | Offgridtec art. 3-01-001560; Reichelt alternative art. 310258 at 39,99 € | 28,74 € (measured, bestekauf) |
| 16 | LiFePO₄ battery, **4S, 12 Ah, 12.8 V nominal, built-in BMS** (charge 14.4–14.6 V) | Bus window ~11–14.6 V; supersedes the old 7 Ah Qoltec 53711 (30,35 €) | ~60–80 € est. |
| 17 | ATO blade fuses: 5 A (F1, battery+) + 3 A (F2, motor branch); holders are on-board | 5 A provisional until fan/motor currents measured; fan measured spec 0.17 A makes it generous | ~2 € pair est. |
| 18 | Master power switch: Kippschalter KFZ, 1-polig EIN-AUS, rot beleuchtet, 12 V (9–18 V DC), 20 A, 6,3 mm Flachstecker, 12 mm Einbohrung — henri.de art. 11780, rot | **Off-board**, between battery + and J1/F1: battery + → switch → fuse → loads; charge controller stays on the battery side so charging continues while loads are off; red LED indicates live 12 V downstream. Mounts in the enclosure wall (12 mm hole); switch body not sealed — enclosure is splash-protected only. Rejected alternatives (measured 2026-12-07): MARQUARDT art. 154410 (230 V neon, dark at 12 V DC), FK Söhnchen art. 303606 (LED colour unspecified). henri.de limitation: Germany-only shipping, flat 7,95 € DHL | 3,30 € (measured) + 7,95 € shipping |

Panel and controller wire battery ↔ charge controller only; panel wires never touch the
board (HANDOUT §5). The board measures at the battery terminals via INA219 only.

## Order 4 — Connectors and mechanical (est.)

| # | Item | Design role | Est. price |
|---|--------|-------------|-----------|
| 19 | P5.08 screw terminal blocks: J1 2-pin (battery in), J2 4-pin (fan), J3/J4 4-pin (BME280 ×2), J5 3-pin (mist), J7 2-pin (water level), J8 3-pin (soil) | Screw terminals chosen over JST for greenhouse condensation | ~3 € total est. |
| 20 | 2.54 mm socket headers + pin headers for U1 (2×19), U3–U7, J6 | User-owned DevKitC sockets on 2×19 female headers | ~2 € total est. |
| 21 | M3 hardware + 4 mounting holes (H1–H4, 3.2 mm drill) | Board corner mounting | ~1 € est. |
| 22 | Wire 0.5–1.0 mm², heat shrink, cable glands | Field wiring; ~10 mm wire-bend strip per P5.08 pole (HANDOUT §6 Phase 5) | ~5 € est. |
| 23 | IP65 enclosure (old BOM item 8: BOX4U 105×70×40 mm, 7,40 € measured) | Must fit the 90×60 board + mist reservoir; 105×70×40 is tight for both — verify before ordering | 7,40 € (measured) or re-pick |
| 24 | Water reservoir 0.5–1 L food-grade, wide mouth | Mist maker supply; water-level float switch to J7 → IO4 | ~3 € est. |

## PCB fabrication

| Item | Spec | Status |
|------|------|--------|
| fan-qwen4 board | 90×60 mm, 2-layer, FR-4 1.6 mm, HASL | Gerbers NOT yet exported (HANDOUT §0.5 step 3); DRC-clean, audit rev. 2 |

Board fits every promo tier: ≤100×100 mm, 2 layers, 54 cm².

### Vendor comparison — 5 bare 2-layer boards, shipping to Germany

Documented: protoship.dev (checked 4 Nov 2026, each maker's own quote tool) and
pcbtools.eu (checked 23 Sep 2026). Prices volatile — re-check the live quote tool.

| Maker | Made in | Boards (5 pcs) | Shipping | Customs/VAT | Door-to-door |
|---|---|---|---|---|---|
| JLCPCB | China | $4.00 web ($2.00 via JLCONE app) | $7.04 (Global Standard Direct Line, 9–11 biz days) | VAT via IOSS at checkout; €3 duty + €2 fee pre-collected on that line | ~1.5–2 weeks |
| PCBWay | China | $5.00 (promo page advertises $5 for **10** pcs — conflicts with protoship's $5/5 measurement; promo moved) | $6.04 (6–10 biz days) | VAT/duty **not included** unless IOSS/DTP/DDP chosen at checkout (terms 22 Oct 2026) | ~1.5 weeks |
| AISLER | Germany | €40.50 per set of 3 at 100×100 (our 54 cm² board quotes lower via calculator); Beautiful Boards from €14.20 | Free, DE 2 biz days | None — ships from DE, VAT included | Budget 10 biz days; Blitz 6 pcs €118.02 in 2 biz days |
| Multi-CB | Germany | 80×100 mm 2-layer reference: €35 standard / €14.80 "saving" tier | DE | None | From 4 biz days; **express from 1 day** (respin option); single boards accepted |
| Eurocircuits | DE/HU | Online calculator | DE | None | 3 biz days (proto) |
| OSH Park | USA | $5/sq in × 3 copies ≈ $42 for our area | US→DE extra | Import on top | 9–12 days — not competitive from DE |

Landed cost (inferred, arithmetic on the documented figures): JLCPCB/PCBWay ≈ **€14–17**
for five boards incl. shipping, 19 % VAT, EU fees. AISLER ≈ **€40.50 for three**, no
customs. Multi-CB €14.80–35, single boards.

EU fee changes deciding this (documented, Council of the EU via both sources):
- Since 1 Jul 2026: flat **€3 duty per tariff line** on consumer parcels < €150.
- Since 1 Nov 2026: **€2 fee per item**.
- Courier disbursement fee if advanced: 2–10 %, minimum €12–21 (JLCPCB FAQ via
  pcbtools.eu) — exceeds the order value on a $11 order. Mitigations: JLC's Global
  Standard Direct Line pre-collects; PCBWay needs IOSS/DTP/DDP at checkout; or buy EU.

Design-rule fit (measured from the board): min track/gap 0.2 mm — inside JLC's 0.10 mm
and AISLER's 0.15 mm limits. **Borderline: via drill is exactly 0.3 mm** — confirm in
each quote tool before ordering (drill limits not published in the sources checked).

Recommendation: JLCPCB for lowest cost (5 pcs, fees pre-collected, ~2 weeks); AISLER or
Multi-CB to avoid customs and for 1-day respins. Prerequisite for any: export Gerbers +
drill files (`kicad-cli pcb export gerbers`), then verify in a viewer.

Manufacturing caveats carried from HANDOUT §0.4: solid pad connections (no thermal
relief — THT pads harder to hand-solder); 0.6/0.3 mm vias (≈1 A each) with the VMOT path
using a single via on the critical path (audit rev. 2 FAIL item — motor current does pass
through that board via; moot at the fan's 0.17 A, relevant only if the NEMA17 runs ≥1 A);
antenna keepout not honored near U1 pads 1/2 (audit: only intended feeds present, moot).

## Removed from the old BOM (and why)

| Old item | Reason |
|----------|--------|
| DHT22 ×2 (13,60 €) | Design uses BME280 ×2 on shared I²C (HANDOUT §5) |
| IRLZ44N ×2 (1,58 €) | Design uses AO3400 SOT-23 ×2, low-side switching (§0.10 decision 1: AO3400 stays) |
| 2-channel relay module (3,60 €) | No relay in the design; fan/mist switched by MOSFETs, vent by TMC2208 stepper path |
| Linear actuator 1000 N (54,99 €) + Amazon alternatives | Not on this board — see "Design gaps" |
| Qoltec 7 Ah LiFePO₄ (30,35 €) | Superseded by 4S 12 Ah decision (§5) |
| 12 V bare mist maker, funduino/Otronic (2,42 €) | Design switches a 5 V USB-variant atomizer (~300 mA) low-side at J5 (§3/§5) |
| Inter-Tech / SUNON fans | Fan resolved as LC-CF-120-PRO (§0.10) |


## Totals (rough)

| Group | Subtotal |
|-------|----------|
| Reichelt carried-over (DevKitC, DS3231, LM2596) | 19,20 € measured |
| Reichelt new (BME280 ×2, fan) | ~12–20 € est. |
| Modules/semis (TMC2208, INA219, AO3400, diodes, passives; NEMA17 optional) | ~18–32 € est. |
| Power (controller, panel, 12 Ah pack, fuses) | ~113–133 € est. |
| Connectors/mechanical/enclosure/wire | ~14–21 € est. |
| henri.de switch (+ shipping) | 11,25 € measured |
| PCB fab | few € est. |
| **Total, excluding motor + optional OLED/ADS1115** | **~186–236 € est.** |
| Optional additions (NEMA17, OLED, ADS1115) | +15–23 € est. |

The old BOM's ~230 € total is not comparable — it included the 54,99 € actuator and a
smaller battery. Dominant new cost: the 12 Ah pack (est., unsourced).

## Power budget (HANDOUT §5, updated with the resolved fan)

| Load | Rail | Current | Duty |
|------|------|---------|------|
| ESP32 + sensors + logic | +5 V → 3V3 | ~0.9 A peak @ 5 V (WiFi burst ~0.5 A class) | continuous |
| Fan LC-CF-120-PRO | /VIN12 | **0.14 A rated / 0.17 A max (documented)** | continuous while on |
| Mist maker (5 V USB variant) | +5 V | ~0.3 A | intermittent |
| NEMA17 via TMC2208 | VMOT | 1–2 A | seconds, few times/day |
| DS3231 | +3V3 | ~5 µA | continuous |

Load-rail mismatch to verify at build: the mist module is a 5 V unit on the +5 V rail
(J5.1), switched low-side at J5.3 — the old BOM's 12 V mist maker does not fit this
board. Continuous draw well under the 20 W panel's daily yield against a 12 Ah ≈ 154 Wh
pack (inferred: 2–3+ overcast days).

## GPIO map (final, DevKitC-38 pads — HANDOUT §3 + §0.11)

| Function | GPIO | U1 pad | Net |
|----------|------|--------|-----|
| I²C SDA (BME280 ×2, DS3231, INA219, planned OLED) | IO21 | 12 | /SDA |
| I²C SCL | IO22 | 6 | /SCL |
| FAN_DRIVE (Q1 gate) | IO23 | 4 | /FAN_DRIVE |
| FAN_TACH (input-only; R7 10 k pull-up to +3V3) | IO34 | 9 | /FAN_TACH |
| FAN_PWM (LEDC ≈25 kHz; R8 1 k series) | IO5 | 20 | /FAN_PWM_GPIO |
| MIST_EN (Q2 gate via R5/R6) | IO19 | 16 | /MIST_EN |
| WATER_LVL (float switch, J7) | IO4 | 26 | /WATER_LVL |
| STEP / DIR (TMC2208) | IO26 / IO27 | 19 / 21 | /STEP, /DIR |
| SOIL probe (ADC1, J8.3) | IO32 | 13 | /IO32 |
| Expansion J6 | IO13/14/16/17/18/33 | — | /IOxx |

Avoid: strapping 0/2/12/15, flash 6–11, input-only 35–39 (IO34 is input-only — hence
the external pull-up), IO25. IO5 is safe for PWM; the SPI2-default conflict is soft
(GPIO matrix remaps anything) and the OLED plan shares only I²C (HANDOUT §0.10).

## Design gaps (greenhouse brief vs. this board — measured comparison)

From the original greenhouse brief (`/home/agent/workspace/greenhouse/handout.md`, folder
removed 2026-12-10 at user request; its content is summarized in items 1–3 below) checked
against fan-qwen4 HANDOUT.md:

1. **Actuated roof vent — OPEN.** The brief requires opening the roof with an actuator.
   The board carries a TMC2208 + NEMA17 stepper branch (VMOT/F2/STEP/DIR) but no relay,
   no linear-actuator output, and no direction-reversal scheme for a 12 V actuator. Either
   the vent mechanism becomes the NEMA17, or a relay/actuator interface must be added —
   unresolved. The old BOM's relay-based actuator wiring does not match this board.
2. **Master power switch with red LED — RESOLVED (user, 2026-12-10): stays in the BOM.**
   Off-board item (Order 3, item 18), wired battery + → switch → fuse → loads between the
   battery and J1/F1; charge path stays on the battery side of the switch.
3. Covered: inside+outside temp/humidity (BME280 ×2), 12 V fan (J2, now 4-pin with
   tacho/PWM), RTC (DS3231), solar power (off-board controller + panel + 4S pack),
   ESP32 control (DevKitC V4 socketed). "1×1 m size" is frame/glazing scope, outside
   this board.

## Builder notes (single source of truth for assembly and wiring)

All builder-relevant information consolidated here. Board state: 0 DRC errors / 0
unconnected, re-verified 2026-12-10; routing audit rev. 2 in `render/routing-audit.md`.
Authority documents: `render/net-index.md` (every pad, coordinate, net),
`render/wiring-guide.png` (connector ↔ device map), `render/wiring-diagram.png`
(functional blocks). The board silk prints **reference designators only** — no values or
pin functions are printed on the PCB, so the builder works from these documents.

### Fan wiring (J2, 4-pos P5.08 — changed 2026-12-10, HANDOUT §0.11)

| J2 terminal | Fan wire (LC-CF-120-PRO, 4-wire) | Notes |
|---|---|---|
| 1 /VIN12 | red, +12 V | **Always hot** when battery + master switch are on — low-side switching means "fan off" does not de-energize this terminal. Service caution. |
| 2 /FAN_SW | black, motor return | Goes through Q1 (AO3400), **not** to board GND. With FAN_DRIVE low the return floats near +12 V through the motor windings. |
| 3 /FAN_TACH | yellow, tacho | Invalid while the fan is off — firmware must gate tach reads on FAN_DRIVE. R7 10 k pull-up to +3V3 is required (IO34 is input-only, no internal pull-up); without R7 the pin reads garbage. |
| 4 /FAN_PWM | blue, PWM input | **Floating PWM = full speed.** A loose connector means the fan runs at 100 %. Verify seating after any service. R8 1 k series from IO5. |

Fan spec: 0.14 A rated / 0.17 A max (documented). The old 2-pin-era assumption "fan black
= GND" is obsolete.

### Connector pinout (measured, matches render/net-index.md)

| Connector | Pins | Function |
|---|---|---|
| J1 (2-pos) | 1 = battery + (→ F1 5 A), 2 = battery − | Pack input; master switch sits between battery + and this connector, off-board |
| J2 (4-pos) | see fan table above | Fan |
| J3 / J4 (4-pos each) | 1 = +3V3, 2 = GND, 3 = SDA, 4 = SCL | BME280 ×2; addresses fixed by SDO link: J3-side unit = 0x76, J4-side = 0x77 |
| J5 (3-pos) | 1 = +5 V, 2 = GND, 3 = MIST_SW | Mist module. **Its minus goes to pin 3 (switched return via Q2), NOT to GND.** |
| J6 (1×11, 2.54) | 1 = 3V3, 2 = 5 V, 3 = GND, 4 = unused, 5–11 = IO13/14/16/17/18/32/33 | Expansion. **No SDA/SCL on J6** — the planned OLED must tap the sensor connectors. |
| J7 (2-pos) | 1 = GND, 2 = WATER_LVL (IO4) | Float switch, no polarity |
| J8 (3-pos) | 1 = +3V3, 2 = GND, 3 = signal (IO32, ADC1) | Capacitive soil probe (resistive probes corrode) |

### Socketed modules — pinout risk varies by module (verify at build)

Pin orders/form factors are design assumptions; clones vary (HANDOUT §6). Research
done 2026-12-10 (web sources per row) splits the risk:

| Module | Board assumes | Real-world variants | Risk |
|---|---|---|---|
| U3 LM2596 | 1×04: IN+, IN−, OUT+, OUT− | De facto standard across clones; IN−/OUT− tied on the board (deckle.io, zencircuitlab.com, tinkered.ai) | **Low** — silk labels on every unit |
| U5 DS3231 | 1×04: VCC, GND, SCL, SDA | Standard 4-pin row; extra pads (32K, SQW, PTL) exist but do not move the four (Adafruit, espboards.dev, electrolark) | **Low** |
| U6 INA219 | 1×05: VIN+, VIN−, GND, SCL, SDA | Common forms differ: 4-pin VCC/GND/SCL/SDA breakout (Adafruit-style) and 6-pin VCC/GND/SCL/SDA/VIN−/VIN+ (Adafruit 904, chirayilscitech — "clones may order them differently"). Neither matches the 5-pin footprint | **High** — form factor |
| U4 TMC2208 | 1×05: VMOT, GND, VCC, STEP, DIR | Standard SilentStepStick is two-row 16-pin; v1.x vs v2.x differ in pin position (learn.watterott.com). Single-row carriers exist but are a special variant | **High** — form factor |

Consequence for ordering: U6/U4 are still unsourced — buy a module whose header matches
the footprint (or change the footprint + reroute before ordering). Low-risk rows: verify
against module silkscreen at build.

| Ref | Module | Header (1 → last) |
|---|---|---|
| U3 | LM2596 buck | Vin+, GND, Vout+ (5 V), GND — **fixed-5 V version required**; if an ADJ unit arrives, set trim to 5.00 V first |
| U4 | TMC2208 | VMOT, GND, VCC (3V3), STEP, DIR; motor coils land on the module's own terminals A1/A2/B1/B2 — no board connector |
| U5 | DS3231 | VCC, GND, SCL, SDA |
| U6 | INA219 | VIN+, VIN−, GND, SCL, SDA |
| U7 | ADS1115 (DNP candidate) | VDD, GND, SCL, SDA, ADDR (open) |

### Assembly constraints

- **No thermal relief** (solid pad connections, HANDOUT §0.4): THT pads wick heat fast;
  use a properly heated iron. Joint quality matters more than usual.
- **Power-up order:** battery → J1; measure 5.00 V at the LM2596 output (U3.3) under no
  load **before seating the DevKit**.
- **Antenna:** overhangs above the top board edge (user-approved, Espressif guideline).
  The enclosure needs a clearance cutout over that strip (x 45–71.9 beyond the edge) —
  no wall, lid rib, or metal above it.
- **Vias 0.6/0.3 mm** (≈1 A each): fine for the fan (0.17 A). Motor branch has one via on
  the VMOT path (audit FAIL, unchanged): moot if the vent is not built; if the NEMA17
  runs ≥ 1 A, check via temperature at build or re-layout + reroute with wider vias.
- **Fuses:** F1 = 5 A blade (battery +), F2 = 3 A blade (motor branch). Install before
  first power-up.
- **I²C pull-ups:** board carries R3/R4 4.7 k; audit module pull-ups at build and remove
  duplicates so the pair is not paralleled below spec.
- Mounting: M3 hardware at H1–H4, 3.2 mm holes, corners (4,4)/(86,4)/(4,56)/(86,56).

### Open decisions that affect the build

- **Vent mechanism** (design gap 1): NEMA17 via TMC2208 (board-ready, open-loop — no
  limit-switch input on the board) vs 12 V linear actuator (board lacks the interface).
  Decide before ordering the motor or actuator.
- **Master switch wiring:** battery + → switch → J1/F1; charge controller stays on the
  battery side of the switch so charging continues while loads are off.
- Unsourced BOM items (est. labels) must be priced/ordered before assembly starts.

### What the documents cannot prove

Etch/plating/solder integrity, via plating thickness, and socketed-module pin order are
physical residue only — verify at build (audit §"What this audit cannot prove").

## Limitations

- Reichelt/Conrad/bestekauf prices measured 2026-12-07, volatile; all "est." items
  unsourced and unverified — re-price before ordering.
- LC-CF-120-PRO, BME280, TMC2208, INA219, 4S 12 Ah pack, 5 V mist module: no shop
  listing captured yet.
- 4S 12 Ah pack estimate assumes a hobby-grade pack with BMS; charge controller must
  absorb at 14.4–14.6 V (Victron PWM-Light: verified compatible class, absorption
  voltage not re-checked).
- AliExpress not used: since 2026-07-01, flat 3 € duty per goods category on sub-150 €
  non-EU parcels plus handling fee from 2026-11-01 (documented: zoll.de, old BOM).