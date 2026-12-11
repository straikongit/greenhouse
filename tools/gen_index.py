import json, re

pads = json.load(open('/tmp/wiring/pads.json'))

# pin functions from handout §0.7 / symbol definitions (documented)
FUNC = {
 ('U1','1'):'3V3 out (DevKit)', ('U1','2'):'GND', ('U1','4'):'IO23 FAN_DRIVE', ('U1','6'):'IO22 SCL',
 ('U1','9'):'IO34 FAN_TACH (input-only)', ('U1','12'):'IO21 SDA', ('U1','13'):'IO32 soil ADC1', ('U1','14'):'GND', ('U1','15'):'IO33',
 ('U1','16'):'IO19 MIST_EN', ('U1','18'):'IO18', ('U1','19'):'IO26 STEP', ('U1','20'):'IO5 FAN_PWM (LEDC)', ('U1','21'):'IO27 DIR',
 ('U1','23'):'IO14', ('U1','26'):'IO4 WATER_LVL', ('U1','27'):'GND', ('U1','29'):'IO13', ('U1','37'):'5V in (DevKit VIN)',
 ('U3','1'):'Vin+', ('U3','2'):'GND', ('U3','3'):'Vout+ 5V', ('U3','4'):'GND',
 ('U4','1'):'VMOT', ('U4','2'):'GND', ('U4','3'):'VCC 3V3', ('U4','4'):'STEP', ('U4','5'):'DIR',
 ('U5','1'):'VCC 3V3', ('U5','2'):'GND', ('U5','3'):'SCL', ('U5','4'):'SDA',
 ('U6','1'):'VIN+ (shunt in)', ('U6','2'):'VIN− (shunt out)', ('U6','3'):'GND', ('U6','4'):'SCL', ('U6','5'):'SDA',
 ('U7','1'):'VDD 3V3', ('U7','2'):'GND', ('U7','3'):'SCL', ('U7','4'):'SDA', ('U7','5'):'ADDR (NC)',
 ('F1','1'):'VBAT in', ('F1','2'):'FUSED_12V out', ('F2','1'):'+12V_IN', ('F2','2'):'VMOT',
 ('D1','1'):'SS14 anode (FAN_SW)', ('D1','2'):'SS14 cathode (VIN12)',
 ('D2','1'):'SS34 anode (+12V_IN)', ('D2','2'):'SS34 cathode (VIN12)',
 ('Q1','1'):'gate', ('Q1','2'):'source (GND)', ('Q1','3'):'drain (FAN_SW)',
 ('Q2','1'):'gate', ('Q2','2'):'source (GND)', ('Q2','3'):'drain (MIST_SW)',
 ('R1','1'):'series gate', ('R1','2'):'gate node', ('R2','1'):'pulldown top', ('R2','2'):'GND',
 ('R3','1'):'pull-up +3V3', ('R3','2'):'SDA', ('R4','1'):'pull-up +3V3', ('R4','2'):'SCL',
 ('R5','1'):'series gate', ('R5','2'):'gate node', ('R6','1'):'pulldown top', ('R6','2'):'GND',
 ('R7','1'):'pull-up FAN_TACH', ('R7','2'):'+3V3', ('R8','1'):'series PWM (GPIO side)', ('R8','2'):'fan PWM input',
 ('C1','1'):'+3V3', ('C1','2'):'GND', ('C4','1'):'VIN12', ('C4','2'):'GND',
 ('J1','1'):'battery +', ('J1','2'):'battery −',
 ('J2','1'):'fan + (VIN12, unswitched)', ('J2','2'):'fan − switched (FAN_SW)',
 ('J2','3'):'fan tacho → IO34', ('J2','4'):'fan PWM ← IO5',
 ('J3','1'):'3V3', ('J3','2'):'GND', ('J3','3'):'SDA', ('J3','4'):'SCL',
 ('J4','1'):'3V3', ('J4','2'):'GND', ('J4','3'):'SDA', ('J4','4'):'SCL',
 ('J5','1'):'+5V', ('J5','2'):'GND', ('J5','3'):'MIST_SW switched −',
 ('J6','1'):'3V3', ('J6','2'):'5V', ('J6','3'):'GND', ('J6','4'):'IO4 (unused)',
 ('J6','5'):'IO13', ('J6','6'):'IO14', ('J6','7'):'IO16', ('J6','8'):'IO17',
 ('J6','9'):'IO18', ('J6','10'):'IO32', ('J6','11'):'IO33',
 ('J7','1'):'GND', ('J7','2'):'WATER_LVL',
 ('J8','1'):'3V3', ('J8','2'):'GND', ('J8','3'):'soil signal IO32',
}

# group nets for ordering
ORDER = ['/VBAT','/FUSED_12V','/+12V_IN','/VIN12','/VMOT','/+5V','/+3V3','/GND',
         '/FAN_DRIVE','/FAN_TACH','/FAN_PWM_GPIO','/FAN_PWM','/FAN_GATE','/FAN_SW','/MIST_EN','/MIST_GATE','/MIST_SW',
         '/SDA','/SCL','/STEP','/DIR','/WATER_LVL','/IO32','/IO13','/IO14','/IO16','/IO17','/IO18','/IO33']

lines = []
lines.append("# fan-qwen4 — per-net connection index (bench reference)")
lines.append("")
lines.append("Generated 2026-12-10 (post fan tacho/PWM change, §0.11) from `greenhouse/greenhouse.kicad_pcb` (pad coordinates, rotation-corrected, verified against handout §0.7) and `greenhouse/greenhouse.kicad_sch` netlist.")
lines.append("Coordinates are board mm, origin top-left, +y down-board (KiCad convention).")
lines.append("")
for net in ORDER:
    entries = []
    for ref in sorted(pads):
        for pn, (gx, gy, n) in sorted(pads[ref]['pads'].items(), key=lambda kv: (len(kv[0]), kv[0])):
            if n == net:
                fn = FUNC.get((ref, pn), '')
                entries.append((f"{ref}.{pn}", gx, gy, fn))
    if not entries:
        continue
    val = pads[entries[0][0].split('.')[0]]['value']
    lines.append(f"## {net}  ({len(entries)} pads)")
    lines.append("")
    lines.append("| Pad | X (mm) | Y (mm) | Pin function |")
    lines.append("|---|---|---|---|")
    for e, gx, gy, fn in entries:
        lines.append(f"| {e} | {gx:g} | {gy:g} | {fn} |")
    lines.append("")

open('/home/agent/workspace/testkicad/fan-qwen4/render/net-index.md','w').write("\n".join(lines))
print("wrote net-index.md,", len(lines), "lines")
