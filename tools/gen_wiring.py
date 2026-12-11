#!/usr/bin/env python3
"""fan-qwen4 connection guide: SVG + PNG from one coordinate set.
Net data verified against /tmp/fan_qwen4.net (kicad-cli sch export netlist, 2026-12-10)."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1780, 1260
BG = "#ffffff"

C_VBAT  = "#8B0000"
C_12    = "#DC143C"
C_5     = "#FF8C00"
C_3V3   = "#B8860B"
C_GND   = "#000000"
C_SDA   = "#1E90FF"
C_SCL   = "#8A2BE2"
C_SIG   = "#555555"
C_BOX   = "#222222"
C_BOARD = "#1a5276"

svg = []
img = Image.new("RGB", (W, H), BG)
drw = ImageDraw.Draw(img)
F  = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_cache = {}
def font(size, bold=False):
    k = (size, bold)
    if k not in _cache:
        _cache[k] = ImageFont.truetype(FB if bold else F, size)
    return _cache[k]

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def line(pts, color=C_BOX, w=2):
    drw.line(pts, fill=color, width=w)
    p = " ".join(f"{x},{y}" for x, y in pts)
    svg.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}"/>')

def rect(x0, y0, x1, y1, stroke=C_BOX, w=2, fill=None):
    drw.rectangle([x0, y0, x1, y1], outline=stroke, width=w, fill=fill)
    f = f' fill="{fill}"' if fill else ' fill="none"'
    svg.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"{f} stroke="{stroke}" stroke-width="{w}"/>')

def dot(x, y, color, r=5):
    drw.ellipse([x-r, y-r, x+r, y+r], fill=color)
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')

def text(x, y, s, size=13, bold=False, color="#111111", align="l"):
    drw.text((x, y), s, font=font(size, bold), fill=color, anchor=align + "m")
    anch = {"l": "start", "m": "middle", "r": "end"}[align]
    bw = ' font-weight="bold"' if bold else ""
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}"{bw} fill="{color}" text-anchor="{anch}" dominant-baseline="middle">{esc(s)}</text>')

def wire(pts, color, w=4):
    line(pts, color, w)

text(W//2, 30, "fan-qwen4  —  connection guide", 26, True, "#111111", "m")
text(W//2, 58, "Generated from greenhouse.kicad_sch netlist (kicad-cli sch export netlist, regenerated 2026-12-11, post tacho/PWM change). Pin numbers = connector silk numbers.", 13, False, "#444444", "m")

BX0, BY0, BX1, BY1 = 620, 360, 1220, 760
rect(BX0, BY0, BX1, BY1, C_BOARD, 3, "#eaf2f8")
text((BX0+BX1)//2, (BY0+BY1)//2, "fan-qwen4", 20, True, C_BOARD, "m")
text((BX0+BX1)//2, (BY0+BY1)//2+26, "controller board  90 × 60 mm", 13, False, C_BOARD, "m")

# J1 battery (top edge)
rect(680, 330, 790, 390, C_BOX, 2, "#ffffff")
text(735, 348, "J1  BATTERY IN", 14, True, "#111111", "m")
text(735, 366, "P5.08 2-pin", 11, False, "#555555", "m")
dot(700, 390, C_VBAT); text(700, 408, "1", 12, True, "#111111", "m")
dot(760, 390, C_GND);  text(760, 408, "2", 12, True, "#111111", "m")
rect(640, 110, 900, 230, C_BOX, 2, "#fdf2e9")
text(770, 135, "4S LiFePO4 battery pack", 15, True, "#111111", "m")
text(770, 158, "12.8 V nom  ·  built-in BMS", 12, False, "#444444", "m")
text(770, 178, "charged via off-board solar controller", 12, False, "#444444", "m")
dot(700, 230, C_VBAT); text(712, 230, "+  (pack positive)", 13, False, C_VBAT, "l")
dot(760, 230, C_GND);  text(772, 230, "−  (pack negative)", 13, False, C_GND, "l")
wire([(700, 390), (700, 230)], C_VBAT)
text(692, 300, "VBAT  → 5 A fuse F1", 12, False, C_VBAT, "r")
wire([(760, 390), (760, 230)], C_GND)
text(768, 300, "GND", 12, False, C_GND, "l")

def left_conn(ytop, ybot, label, sub):
    rect(580, ytop, 660, ybot, C_BOX, 2, "#ffffff")
    text(620, ytop+16, label, 14, True, "#111111", "m")
    text(620, ytop+34, sub, 11, False, "#555555", "m")

# J4 BME280 0x77
j4 = [(1, "+3V3", C_3V3, 430), (2, "GND", C_GND, 452), (3, "SDA", C_SDA, 474), (4, "SCL", C_SCL, 496)]
left_conn(410, 516, "J4", "P5.08 4-pin")
for n, lab, c, y in j4:
    dot(592, y, c); text(592, y-16, str(n), 11, True, "#111111", "m")
rect(150, 415, 460, 545, C_BOX, 2, "#fdf2e9")
text(305, 440, "BME280 sensor #2", 15, True, "#111111", "m")
text(305, 462, "I²C address 0x77  (SDO high)", 12, False, "#444444", "m")
for n, lab, c, y in j4:
    dot(460, y, c); text(448, y, lab, 12, False, c, "r"); wire([(460, y), (592, y)], c)

# J7 water level
j7 = [(1, "GND", C_GND, 600), (2, "WATER_LVL", C_SIG, 622)]
left_conn(580, 642, "J7", "P5.08 2-pin")
for n, lab, c, y in j7:
    dot(592, y, c); text(592, y-16, str(n), 11, True, "#111111", "m")
rect(150, 575, 460, 660, C_BOX, 2, "#fdf2e9")
text(305, 600, "Water-level float switch", 15, True, "#111111", "m")
text(305, 622, "to GPIO4 (input, no polarity)", 12, False, "#444444", "m")
for n, lab, c, y in j7:
    dot(460, y, c); text(448, y, lab, 12, False, c, "r"); wire([(460, y), (592, y)], c)

# J2 fan (4-pin since the tacho/PWM change, HANDOUT §0.11)
j2 = [(1, "+12 V unswitched (VIN12)", C_12, 733), (2, "fan − switched (FAN_SW)", C_GND, 755),
       (3, "FAN_TACH → IO34", C_SIG, 777), (4, "FAN_PWM ← IO5", C_SIG, 799)]
rect(560, 675, 636, 815, C_BOX, 2, "#ffffff")
text(598, 693, "J2", 14, True, "#111111", "m")
text(598, 711, "P5.08 4-pin", 11, False, "#555555", "m")
for n, lab, c, y in j2:
    dot(572, y, c); text(572, y-15, str(n), 11, True, "#111111", "m")
rect(150, 680, 460, 815, C_BOX, 2, "#fdf2e9")
text(305, 705, "12 V fan — LC-CF-120-PRO", 15, True, "#111111", "m")
text(305, 727, "0.14 A rated · 0.17 A max · 4-wire PWM", 12, False, "#444444", "m")
for n, lab, c, y in j2:
    dot(460, y, c); text(448, y, lab, 12, False, c, "r"); wire([(460, y), (572, y)], c)

def bottom_conn(x0, x1, label, sub):
    rect(x0, 730, x1, 790, C_BOX, 2, "#ffffff")
    text((x0+x1)//2, 748, label, 14, True, "#111111", "m")
    text((x0+x1)//2, 766, sub, 11, False, "#555555", "m")

# J3 BME280 0x76
j3 = [(1, "+3V3", C_3V3, 665), (2, "GND", C_GND, 705), (3, "SDA", C_SDA, 745), (4, "SCL", C_SCL, 785)]
bottom_conn(640, 820, "J3", "P5.08 4-pin")
for n, lab, c, x in j3:
    dot(x, 778, c); text(x, 760, str(n), 11, True, "#111111", "m")
rect(600, 920, 880, 1050, C_BOX, 2, "#fdf2e9")
text(740, 945, "BME280 sensor #1", 15, True, "#111111", "m")
text(740, 967, "I²C address 0x76  (SDO low)", 12, False, "#444444", "m")
for n, lab, c, x in j3:
    dot(x, 920, c); text(x, 938, lab, 12, False, c, "m"); wire([(x, 778), (x, 920)], c)

# J8 soil probe
j8 = [(1, "+3V3", C_3V3, 905), (2, "GND", C_GND, 945), (3, "signal → IO32", C_SIG, 985)]
bottom_conn(880, 1030, "J8", "P5.08 3-pin")
for n, lab, c, x in j8:
    dot(x, 778, c); text(x, 760, str(n), 11, True, "#111111", "m")
rect(870, 920, 1110, 1050, C_BOX, 2, "#fdf2e9")
text(990, 945, "Capacitive soil probe", 15, True, "#111111", "m")
text(990, 967, "signal → GPIO32 (ADC1)", 12, False, "#444444", "m")
for n, lab, c, x in j8:
    dot(x, 920, c); text(x, 938, lab, 12, False, c, "m"); wire([(x, 778), (x, 920)], c)

# J5 mist
j5 = [(1, "+5 V", C_5, 1075), (2, "GND", C_GND, 1115), (3, "MIST_SW switched −", C_SIG, 1155)]
bottom_conn(1050, 1190, "J5", "P5.08 3-pin")
for n, lab, c, x in j5:
    dot(x, 778, c); text(x, 760, str(n), 11, True, "#111111", "m")
rect(1050, 920, 1300, 1050, C_BOX, 2, "#fdf2e9")
text(1175, 945, "Mist maker module (5 V)", 15, True, "#111111", "m")
text(1175, 967, "≈300 mA  ·  switched by Q2", 12, False, "#444444", "m")
text(1175, 990, "pin 3 is the switched RETURN —", 12, True, "#8B0000", "m")
text(1175, 1008, "module − goes to pin 3, NOT to GND", 12, True, "#8B0000", "m")
for n, lab, c, x in j5:
    dot(x, 920, c); text(x, 938, lab, 11, False, c, "m"); wire([(x, 778), (x, 920)], c)

# J6 expansion (right edge)
j6 = [("1", "+3V3", C_3V3), ("2", "+5 V", C_5), ("3", "GND", C_GND),
      ("4", "— (IO4, unused)", "#999999"),
      ("5", "IO13", C_SIG), ("6", "IO14", C_SIG), ("7", "IO16", C_SIG),
      ("8", "IO17", C_SIG), ("9", "IO18", C_SIG), ("10", "IO32", C_SIG), ("11", "IO33", C_SIG)]
rect(1180, 400, 1240, 630, C_BOX, 2, "#ffffff")
text(1210, 388, "J6", 14, True, "#111111", "m")
text(1210, 646, "EXP-GPIO 1×11", 11, False, "#555555", "m")
y0 = 415
for i, (n, lab, c) in enumerate(j6):
    y = y0 + i * 20
    dot(1228, y, c); text(1206, y, n, 11, True, "#111111", "r")
    wire([(1228, y), (1440, y)], c, 3)
    text(1450, y, lab, 12, False, c, "l")
rect(1580, 405, 1740, 625, C_BOX, 2, "#fdf2e9")
text(1660, 435, "Expansion header", 14, True, "#111111", "m")
text(1660, 460, "free GPIOs for future", 12, False, "#444444", "m")
text(1660, 480, "boards + power rails", 12, False, "#444444", "m")
text(1660, 510, "IO32 shared with J8.3", 12, False, "#444444", "m")
text(1660, 530, "(soil probe)", 12, False, "#444444", "m")

# legend
leg = [("VBAT (battery +, pre-fuse)", C_VBAT), ("+12 V switched (VIN12)", C_12),
       ("+5 V", C_5), ("+3V3", C_3V3), ("GND", C_GND),
       ("SDA (I²C)", C_SDA), ("SCL (I²C)", C_SCL), ("signal / digital", C_SIG)]
rect(1400, 90, 1740, 350, C_BOX, 2, "#ffffff")
text(1570, 112, "Wire colors", 15, True, "#111111", "m")
for i, (lab, c) in enumerate(leg):
    y = 140 + i * 26
    line([(1420, y), (1470, y)], c, 4)
    text(1482, y, lab, 13, False, "#111111", "l")

# notes
rect(60, 90, 520, 350, C_BOX, 2, "#ffffff")
text(290, 112, "Assembly notes", 15, True, "#111111", "m")
notes = [
    "• NEMA17 motor: wires land on the TMC2208",
    "   module terminals (A1/A2/B1/B2) — no board",
    "   connector involved.",
    "• BME280 addresses are fixed by the SDO link:",
    "   J3 side = 0x76, J4 side = 0x77.",
    "• Socketed modules (LM2596, TMC2208, DS3231,",
    "   INA219): verify pin order against the",
    "   module silkscreen before mounting.",
    "• Power-up: battery → J1; confirm 5.00 V at",
    "   LM2596 output before seating the ESP32.",
    "• Fan (LC-CF-120-PRO) 4-wire to J2: +12 V,",
    "   switched −, tacho → IO34 (R7 10 k pull-up),",
    "   PWM ← IO5 (R8 1 k). PWM floating = full speed.",
]
for i, s in enumerate(notes):
    text(80, 140 + i * 21, s, 12, False, "#111111", "l")

out_svg = "/home/agent/workspace/testkicad/fan-qwen4/render/wiring-guide.svg"
out_png = "/home/agent/workspace/testkicad/fan-qwen4/render/wiring-guide.png"
with open(out_svg, "w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n')
    f.write(f'<rect width="{W}" height="{H}" fill="{BG}"/>\n')
    f.write("\n".join(svg))
    f.write("\n</svg>\n")
img.save(out_png)
print("wrote", out_svg, "and", out_png)
