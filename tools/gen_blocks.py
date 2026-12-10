#!/usr/bin/env python3
"""fan-qwen4 component-level wiring diagram, grouped into functional blocks.
Net data: /tmp/fan_qwen4.net (netlist, 2026-12-10) + handout pin functions."""
from PIL import Image, ImageDraw, ImageFont

W, H = 2140, 1520
BG = "#ffffff"
C_VBAT="#8B0000"; C_12="#DC143C"; C_5="#FF8C00"; C_3V3="#B8860B"
C_GND="#000000"; C_SDA="#1E90FF"; C_SCL="#8A2BE2"; C_SIG="#555555"
C_BOX="#222222"; C_BOARD="#1a5276"

svg=[]; img=Image.new("RGB",(W,H),BG); drw=ImageDraw.Draw(img)
F="/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"; FB="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_fc={}
def font(s,b=False):
    k=(s,b)
    if k not in _fc: _fc[k]=ImageFont.truetype(FB if b else F,s)
    return _fc[k]
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
def line(pts,color=C_BOX,w=2):
    drw.line(pts,fill=color,width=w)
    p=" ".join(f"{x},{y}" for x,y in pts)
    svg.append(f'<polyline points="{p}" fill="none" stroke="{color}" stroke-width="{w}"/>')
def rect(x0,y0,x1,y1,stroke=C_BOX,w=2,fill=None):
    drw.rectangle([x0,y0,x1,y1],outline=stroke,width=w,fill=fill)
    f=f' fill="{fill}"' if fill else ' fill="none"'
    svg.append(f'<rect x="{x0}" y="{y0}" width="{x1-x0}" height="{y1-y0}"{f} stroke="{stroke}" stroke-width="{w}"/>')
def dot(x,y,color,r=5):
    drw.ellipse([x-r,y-r,x+r,y+r],fill=color)
    svg.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}"/>')
def text(x,y,s,size=13,bold=False,color="#111111",align="l"):
    drw.text((x,y),s,font=font(size,bold),fill=color,anchor=align+"m")
    anch={"l":"start","m":"middle","r":"end"}[align]
    bw=' font-weight="bold"' if bold else ""
    svg.append(f'<text x="{x}" y="{y}" font-family="DejaVu Sans, sans-serif" font-size="{size}"{bw} fill="{color}" text-anchor="{anch}" dominant-baseline="middle">{esc(s)}</text>')
def wire(pts,color,w=4): line(pts,color,w)
def block(x0,y0,x1,y1,title):
    rect(x0,y0,x1,y1,"#8a9bab",2,"#f7f9fb")
    text(x0+14,y0+20,title,15,True,"#34495e","l")
def port(x,y,color,label,align="l",dy=0,size=12,bold=False):
    dot(x,y,color,5)
    if align=="l": text(x+9,y+dy,label,size,bold,color,"l")
    elif align=="r": text(x-9,y+dy,label,size,bold,color,"r")
    else: text(x,y+dy,label,size,bold,color,"m")

STUB=48
def comp(x0,y0,x1,y1,ref,value,pins):
    """pins: list of (side, coord, num, netlabel, color). side L/R: coord=y; T/B: coord=x.
       Returns dict num -> stub endpoint (x,y)."""
    rect(x0,y0,x1,y1,C_BOX,2,"#ffffff")
    text((x0+x1)//2,y0+16,ref,14,True,"#111111","m")
    text((x0+x1)//2,y0+34,value,11,False,"#555555","m")
    ends={}
    for side,co,n,lab,c in pins:
        if side=="L":
            dot(x0,co,c); text(x0+10,co,f"{n}",11,True,"#111111","l")
            e=(x0-STUB,co); line([(x0-STUB,co),(x0,co)],c,3)
        elif side=="R":
            dot(x1,co,c); text(x1-10,co,f"{n}",11,True,"#111111","r")
            e=(x1+STUB,co); line([(x1,co),(x1+STUB,co)],c,3)
        elif side=="T":
            dot(co,y0,c); text(co,y0+16,f"{n}",11,True,"#111111","m")
            e=(co,y0-STUB); line([(co,y0-STUB),(co,y0)],c,3)
        else:
            dot(co,y1,c); text(co,y1-16,f"{n}",11,True,"#111111","m")
            e=(co,y1+STUB); line([(co,y1),(co,y1+STUB)],c,3)
        ends[str(n)]=e
    return ends

# ---- title ----
text(W//2,28,"fan-qwen4  —  component wiring diagram (all 34 footprints, by functional block)",24,True,"#111111","m")
text(W//2,56,"Solid lines = wires within a block.  Colored dots = ports (net continues in another block; target named).  GND is a copper pour — all GND pads common, not drawn.  Nets: netlist export 2026-12-10.",12,False,"#444444","m")

# ---- legend ----
rect(1380,80,2100,150,C_BOX,2,"#ffffff")
leg=[("VBAT",C_VBAT),("+12 V",C_12),("+5 V",C_5),("+3V3",C_3V3),("GND",C_GND),("SDA",C_SDA),("SCL",C_SCL),("signal",C_SIG)]
for i,(lab,c) in enumerate(leg):
    x=1400+(i%4)*180; y=103+(i//4)*28
    line([(x,y),(x+34,y)],c,4); text(x+42,y,lab,12,False,"#111111","l")

# ================= BLOCK 1 : INPUT POWER CHAIN =================
block(60,100,1330,380,"1 · INPUT POWER CHAIN  (battery → fuse → current sense → fuse)")
j1=comp(110,180,250,300,"J1","battery in · P5.08",[("R",210,"1","VBAT",C_VBAT),("B",180,"2","GND",C_GND)])
f1=comp(340,180,470,280,"F1","5 A blade fuse",[("L",210,"1","VBAT",C_VBAT),("R",210,"2","FUSED_12V",C_12)])
u6=comp(560,150,730,290,"U6","INA219 · current/voltage sense",[("L",210,"1","VIN+",C_12),("R",210,"2","VIN−",C_12),("B",585,"3","GND",C_GND),("B",645,"4","SCL",C_SCL),("B",705,"5","SDA",C_SDA)])
f2=comp(820,170,950,270,"F2","3 A blade fuse · motor",[("L",210,"1","+12V_IN",C_12),("R",210,"2","VMOT",C_12)])
wire([j1["1"],f1["1"]],C_VBAT)
wire([f1["2"],u6["1"]],C_12)
wire([u6["2"],f2["1"]],C_12)
port(180,j1["2"][1],C_GND,"GND (pack −)","l",size=11)
text(775,196,"+12V_IN",10,False,C_12,"m")
port(585,j1["3"][1] if False else 338,C_GND,"GND","l",size=11) if False else text(585,352,"GND",11,False,C_GND,"m")
text(645,352,"SCL → block 6",11,False,C_SCL,"m")
text(705,352,"SDA → block 6",11,False,C_SDA,"m")
port(f2["2"][0],f2["2"][1],C_12,"VMOT → U4.1 (block 2)","l",size=11)
text(300,330,"shunt between F1 and F2: INA219 measures pack voltage and charge/discharge current",12,False,"#444444","l")

# ================= BLOCK 2 : REGULATION & MOTOR SUPPLY =================
block(60,420,1330,740,"2 · REGULATION & MOTOR SUPPLY")
d2=comp(220,460,360,580,"D2","SS34 series diode",[("L",500,"1","+12V_IN",C_12),("R",500,"2","VIN12",C_12)])
c4=comp(450,460,590,580,"C4","10 µF bulk",[("L",500,"1","VIN12",C_12),("B",520,"2","GND",C_GND)])
u3=comp(670,460,830,600,"U3","LM2596 buck 12→5 V",[("L",500,"1","+12V_IN",C_12),("L",560,"2","GND",C_GND),("R",500,"3","+5V",C_5),("R",560,"4","GND",C_GND)])
u4=comp(670,605,830,725,"U4","TMC2208 stepper driver",[("L",630,"1","VMOT",C_12),("L",660,"2","GND",C_GND),("L",690,"3","+3V3",C_3V3),("R",640,"4","STEP",C_SIG),("R",680,"5","DIR",C_SIG)])
port(80,500,C_12,"+12V_IN ← block 1","l",size=11); wire([(80,500),d2["1"]],C_12)
wire([d2["2"],c4["1"]],C_12)
text(405,482,"VIN12",10,False,C_12,"m")
port(615,500,C_12,"","l") if False else None
dot(615,500,C_12); wire([(615,500),u3["1"]],C_12); text(615,525,"+12V in",10,False,C_12,"m")
port(c4["2"][0],c4["2"][1],C_GND,"GND","l",size=11)
port(u3["3"][0],u3["3"][1],C_5,"+5V → U1.37 (DevKit VIN), J5.1, J6.2","l",size=11)
port(u3["4"][0],u3["4"][1],C_GND,"GND","l",size=11)
port(u3["2"][0],u3["2"][1],C_GND,"GND","l",size=11)
text(646,614,"VMOT ← F2.2",10,False,C_12,"m")
port(u4["2"][0],u4["2"][1],C_GND,"","l") if False else text(646,646,"GND",10,False,C_GND,"m")
text(640,676,"+3V3 ← U1.1",10,False,C_3V3,"m")
port(u4["4"][0],u4["4"][1],C_SIG,"STEP ← U1.19 (IO26)","l",size=11)
port(u4["5"][0],u4["5"][1],C_SIG,"DIR ← U1.21 (IO27)","l",size=11)
text(1100,640,"motor coils land on the TMC2208",12,False,"#444444","l")
text(1100,660,"module terminals A1/A2/B1/B2 —",12,False,"#444444","l")
text(1100,680,"no board connector involved.",12,False,"#444444","l")
text(1100,500,"VIN12 rail feeds: J2.1 (fan +), D1.2 (flyback), C4.1",12,False,"#444444","l")

# ================= BLOCK 3 : FAN DRIVER =================
block(60,790,940,1190,"3 · FAN DRIVER — low-side switch + tacho/PWM, 12 V")
r1=comp(300,850,440,940,"R1","100 Ω series gate",[("L",895,"1","FAN_DRIVE",C_SIG),("R",895,"2","FAN_GATE",C_SIG)])
q1=comp(490,840,650,980,"Q1","AO3400 N-MOSFET",[("L",870,"1","G",C_SIG),("B",570,"2","S",C_GND),("R",900,"3","D",C_SIG)])
r2=comp(380,1010,520,1090,"R2","10 kΩ pulldown",[("L",1050,"1","FAN_GATE",C_SIG),("R",1050,"2","GND",C_GND)])
d1=comp(750,850,890,940,"D1","SS14 flyback",[("L",900,"1","FAN_SW",C_SIG),("R",900,"2","VIN12",C_12)])
port(100,895,C_SIG,"FAN_DRIVE ← U1.4 (IO23)","l",size=11); wire([(100,895),r1["1"]],C_SIG)
wire([r1["2"],(470,895),(470,870),q1["1"]],C_SIG)
wire([(470,895),(470,1050),r2["1"]],C_SIG)
port(r2["2"][0],r2["2"][1],C_GND,"GND","l",size=11)
text(579,1030,"GND (source)",11,False,C_GND,"l")
wire([q1["3"],d1["1"]],C_SIG)
dot(700,900,C_SIG); wire([(700,900),(700,1034)],C_SIG)
text(700,1048,"FAN_SW → J2.2 (fan −)",11,False,C_SIG,"m")
text(914,878,"VIN12",10,False,C_12,"m")
text(160,1116,"fan + unswitched (J2.1); MOSFET switches fan RETURN (J2.2).",12,False,"#444444","l")
text(160,1136,"D1 clamps the fan's inductive kick to VIN12.",12,False,"#444444","l")
text(160,1156,"FAN_TACH: J2.3 → U1.9 (IO34, input-only), R7 10 k pull-up to +3V3.",11,False,"#444444","l")
text(160,1176,"FAN_PWM: U1.20 (IO5, LEDC ≈25 kHz) → R8 1 k → J2.4. Floating PWM = full speed.",11,False,"#444444","l")

# ================= BLOCK 4 : MIST DRIVER =================
block(60,1200,940,1490,"4 · MIST DRIVER — low-side switch, 5 V")
r5=comp(300,1260,440,1350,"R5","100 Ω series gate",[("L",1305,"1","MIST_EN",C_SIG),("R",1305,"2","MIST_GATE",C_SIG)])
q2=comp(490,1250,650,1390,"Q2","AO3400 N-MOSFET",[("L",1280,"1","G",C_SIG),("B",570,"2","S",C_GND),("R",1310,"3","D",C_SIG)])
r6=comp(380,1420,520,1490,"R6","10 kΩ pulldown",[("L",1455,"1","MIST_GATE",C_SIG),("R",1455,"2","GND",C_GND)])
port(100,1305,C_SIG,"MIST_EN ← U1.16 (IO19)","l",size=11); wire([(100,1305),r5["1"]],C_SIG)
wire([r5["2"],(470,1305),(470,1280),q2["1"]],C_SIG)
wire([(470,1305),(470,1455),r6["1"]],C_SIG)
port(r6["2"][0],r6["2"][1],C_GND,"GND","l",size=11)
text(579,1440,"GND (source)",11,False,C_GND,"l")
wire([q2["3"],(740,1310)],C_SIG)
port(740,1310,C_SIG,"MIST_SW → J5.3","l",size=11)
text(560,1478,"mist − wire → J5.3, NOT GND",12,True,"#8B0000","l")

# ================= BLOCK 5 : ESP32 =================
block(1380,180,2100,745,"5 · ESP32-DevKitC (U1) — socketed 2×19 header")
rect(1600,230,1860,730,C_BOARD,3,"#eaf2f8")
text(1730,255,"U1",16,True,C_BOARD,"m")
text(1730,278,"ESP32-DevKitC 38-pin",12,False,C_BOARD,"m")
text(1730,300,"antenna overhangs above top edge",10,False,C_BOARD,"m")
lx=1600; rx=1860
lp=[("1","+3V3 out → rails",C_3V3,340),("37","+5V in ← U3.3",C_5,380),
    ("2,14,27","GND",C_GND,420),("26","IO4 WATER_LVL ↔ J7",C_SIG,460),
    ("13","IO32 ↔ J8.3/J6.10",C_SIG,500),("9","IO34 FAN_TACH ← J2.3 (R7 pull-up)",C_SIG,540)]
for n,lab,c,y in lp:
    dot(lx,y,c); line([(lx-STUB,y),(lx,y)],c,3); text(lx-STUB-8,y,lab,12,False,c,"r")
rp=[("4","IO23 FAN_DRIVE → block 3",C_SIG,340),("16","IO19 MIST_EN → block 4",C_SIG,380),
    ("19","IO26 STEP → U4.4",C_SIG,420),("21","IO27 DIR → U4.5",C_SIG,460),
    ("6","IO22 SCL → block 6",C_SCL,500),("12","IO21 SDA → block 6",C_SDA,540),
    ("29","IO13 → J6.5",C_SIG,580),("23","IO14 → J6.6",C_SIG,615),
    ("18","IO18 → J6.9",C_SIG,650),("15","IO33 → J6.11",C_SIG,685),("20","IO5 FAN_PWM → R8 → J2.4",C_SIG,715)]
for n,lab,c,y in rp:
    dot(rx,y,c); line([(rx,y),(rx+STUB,y)],c,3); text(rx+STUB+8,y,f"{n}  {lab}",12,False,c,"l")
text(1400,738,"IO16/IO17 spare (J6.7/8). Flash pins IO6–11 and strapping pins 0/2/12/15 never used. Full pin list: net-index.md.",11,False,"#444444","l")

# ================= BLOCK 6 : I2C BUS =================
block(820,770,2100,1130,"6 · I²C BUS — shared SDA/SCL, 4.7 kΩ pull-up pair")
scl_y, sda_y = 880, 930
line([(880,scl_y),(2060,scl_y)],C_SCL,4); line([(880,sda_y),(2060,sda_y)],C_SDA,4)
text(884,scl_y-14,"SCL",13,True,C_SCL,"l"); text(884,sda_y-14,"SDA",13,True,C_SDA,"l")
port(880,scl_y,C_SCL,"from U1.6 (IO22), U6.4","l",dy=18,size=11)
port(880,sda_y,C_SDA,"from U1.12 (IO21), U6.5","l",dy=18,size=11)
def pullup(x0,x1,ytop,ybot,ref,val,pinbus,busy):
    c=C_SCL if busy=="SCL" else C_SDA
    rect(x0,ytop,x1,ybot,C_BOX,2,"#ffffff")
    text((x0+x1)//2,ytop+14,ref,12,True,"#111111","m")
    mx=(x0+x1)//2
    dot(mx,ytop,C_3V3); line([(mx,ytop-30),(mx,ytop)],C_3V3,3)
    text(mx+9,ytop-30,"+3V3",11,False,C_3V3,"l")
    dot(mx,ybot,c); line([(mx,ybot),(mx,pinbus)],c,3)
pullup(940,1030,805,855,"R4","4.7 kΩ",scl_y,"SCL")
pullup(1080,1170,805,855,"R3","4.7 kΩ",sda_y,"SDA")
def tap(x0,x1,ref,val,p_scl,p_sda,note=""):
    rect(x0,990,x1,1100,C_BOX,2,"#ffffff")
    text((x0+x1)//2,1006,ref,13,True,"#111111","m")
    text((x0+x1)//2,1024,val,11,False,"#555555","m")
    xs=(x0+x1)//2
    dot(xs-20,990,C_SCL); wire([(xs-20,990),(xs-20,scl_y)],C_SCL)
    dot(xs+20,990,C_SDA); wire([(xs+20,990),(xs+20,sda_y)],C_SDA)
    text(xs-20,975,p_scl,10,False,C_SCL,"m"); text(xs+20,965,p_sda,10,False,C_SDA,"m")
    if note: text((x0+x1)//2,1046,note,11,False,"#444444","m")
tap(880,1020,"U5","DS3231 RTC · 0x68","3 SCL","4 SDA","+3V3 pin 1 · GND pin 2")
tap(1140,1280,"U7","ADS1115 · DNP","3 SCL","4 SDA","ADDR open (pin 5)")
tap(1400,1540,"J3","BME280 · 0x76","4 SCL","3 SDA","+3V3 pin 1 · GND pin 2")
tap(1660,1800,"J4","BME280 · 0x77","4 SCL","3 SDA","+3V3 pin 1 · GND pin 2")
port(2060,905,C_SIG,"free tap for future I²C devices (addresses 0x20–0x5F free)","r",size=11)
text(884,1118,"addresses fixed by hardware: BME280 0x76/0x77 via SDO link · DS3231 0x68 · INA219 0x40",11,False,"#444444","l")

# ================= BLOCK 7 : FIELD CONNECTORS =================
block(1380,1180,2100,1470,"7 · FIELD CONNECTORS & MOUNTING")
f7=[("J7 water level (P5.08 2-pin):","1 = GND · 2 = WATER_LVL → U1.26 (IO4). Float switch, no polarity."),
    ("J8 soil probe (P5.08 3-pin):","1 = +3V3 · 2 = GND · 3 = signal → U1.13 (IO32, ADC1)."),
    ("J2 fan (P5.08 4-pin):","1 = VIN12 (+) · 2 = FAN_SW (−, Q1) · 3 = FAN_TACH → IO34 (R7 pull-up) · 4 = FAN_PWM ← IO5 (R8)."),
    ("J5 mist (P5.08 3-pin):","1 = +5V · 2 = GND · 3 = MIST_SW (switched return via Q2)."),
    ("J3 / J4 BME280:","wired in block 6. J3 unit = 0x76 (SDO low), J4 unit = 0x77 (SDO high)."),
    ("H1–H4:","M3 mounting holes at (4,4), (86,4), (4,56), (86,56) — no wiring."),]
for i,(a,b) in enumerate(f7):
    y=1225+i*38
    text(1400,y,a,12,True,"#111111","l"); text(1400,y+16,b,12,False,"#444444","l")

# ================= BLOCK 8 : EXPANSION =================
block(820,1180,1330,1470,"8 · EXPANSION HEADER J6 (1×11, 2.54 mm)")
j6=[("1","+3V3",C_3V3),("2","+5 V",C_5),("3","GND",C_GND),("4","IO4 — unused (committed to water level)","#999999"),
    ("5","IO13 ← U1.29",C_SIG),("6","IO14 ← U1.23",C_SIG),("7","IO16 ← U1.24",C_SIG),
    ("8","IO17 ← U1.22",C_SIG),("9","IO18 ← U1.18",C_SIG),("10","IO32 ← U1.13 (shared with J8.3)",C_SIG),
    ("11","IO33 ← U1.15",C_SIG)]
for i,(n,lab,c) in enumerate(j6):
    y=1230+i*22
    dot(850,y,c,4); text(862,y,f"{n:>2}  {lab}",12,False,c,"l")

out_svg="/home/agent/workspace/testkicad/fan-qwen4/render/wiring-diagram.svg"
out_png="/home/agent/workspace/testkicad/fan-qwen4/render/wiring-diagram.png"
with open(out_svg,"w") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">\n')
    f.write(f'<rect width="{W}" height="{H}" fill="{BG}"/>\n')
    f.write("\n".join(svg)); f.write("\n</svg>\n")
img.save(out_png)
print("wrote",out_svg,"and",out_png)
