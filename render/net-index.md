# fan-qwen4 — per-net connection index (bench reference)

Generated 2026-12-10 (post fan tacho/PWM change, §0.11) from `greenhouse/greenhouse.kicad_pcb` (pad coordinates, rotation-corrected, verified against handout §0.7) and `greenhouse/greenhouse.kicad_sch` netlist.
Coordinates are board mm, origin top-left, +y down-board (KiCad convention).

## /VBAT  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| F1.1 | 24.5 | 16 | VBAT in |
| J1.1 | 14 | 4 | battery + |

## /FUSED_12V  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| F1.2 | 24.5 | 6.8 | FUSED_12V out |
| U6.1 | 38.5 | 2 | VIN+ (shunt in) |

## /+12V_IN  (4 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| D2.1 | 28 | 24 | SS34 anode (+12V_IN) |
| F2.1 | 31.5 | 16 | +12V_IN |
| U3.1 | 38.5 | 16.5 | Vin+ |
| U6.2 | 38.5 | 4.54 | VIN− (shunt out) |

## /VIN12  (4 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| C4.1 | 29.05 | 27.5 | VIN12 |
| D1.2 | 55 | 50.5 | SS14 cathode (VIN12) |
| D2.2 | 32 | 24 | SS34 cathode (VIN12) |
| J2.1 | 3 | 44 | fan + (VIN12, unswitched) |

## /VMOT  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| F2.2 | 31.5 | 6.8 | VMOT |
| U4.1 | 38.5 | 28.5 | VMOT |

## /+5V  (4 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J5.1 | 69 | 55 | +5V |
| J6.2 | 78 | 12.54 | 5V |
| U1.37 | 45 | 47.17 | 5V in (DevKit VIN) |
| U3.3 | 38.5 | 21.58 | Vout+ 5V |

## /+3V3  (12 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| C1.1 | 73.05 | 10 | +3V3 |
| J3.1 | 10.5 | 55 | 3V3 |
| J4.1 | 3 | 24 | 3V3 |
| J6.1 | 78 | 10 | 3V3 |
| J8.1 | 32 | 55 | 3V3 |
| R3.1 | 29.5 | 42.913 | pull-up +3V3 |
| R4.1 | 29.5 | 46.913 | pull-up +3V3 |
| R7.2 | 41.5 | 32.588 | +3V3 |
| U1.1 | 45 | 1.45 | 3V3 out (DevKit) |
| U4.3 | 38.5 | 33.58 | VCC 3V3 |
| U5.1 | 33 | 41 | VCC 3V3 |
| U7.1 | 26 | 38 | VDD 3V3 |

## /GND  (22 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| C1.2 | 74.95 | 10 | GND |
| C4.2 | 30.95 | 27.5 | GND |
| J1.2 | 19.08 | 4 | battery − |
| J3.2 | 15.58 | 55 | GND |
| J4.2 | 8.08 | 24 | GND |
| J5.2 | 74.08 | 55 | GND |
| J6.3 | 78 | 15.08 | GND |
| J7.1 | 3 | 34 | GND |
| J8.2 | 37.08 | 55 | GND |
| Q1.2 | 59.062 | 51.95 | source (GND) |
| Q2.2 | 47.062 | 51.95 | source (GND) |
| R2.2 | 62 | 55.912 | GND |
| R6.2 | 47.912 | 56.5 | GND |
| U1.2 | 70.4 | 1.45 | GND |
| U1.14 | 70.4 | 16.69 | GND |
| U1.27 | 45 | 34.47 | GND |
| U3.2 | 38.5 | 19.04 | GND |
| U3.4 | 38.5 | 24.12 | GND |
| U4.2 | 38.5 | 31.04 | GND |
| U5.2 | 33 | 43.54 | GND |
| U6.3 | 38.5 | 7.08 | GND |
| U7.2 | 26 | 40.54 | GND |

## /FAN_DRIVE  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| R1.1 | 64 | 50.087 | series gate |
| U1.4 | 70.4 | 3.99 | IO23 FAN_DRIVE |

## /FAN_TACH  (3 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J2.3 | 13.16 | 44 | fan tacho → IO34 |
| R7.1 | 41.5 | 34.413 | pull-up FAN_TACH |
| U1.9 | 45 | 11.61 | IO34 FAN_TACH (input-only) |

## /FAN_PWM_GPIO  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| R8.1 | 73.5 | 22.413 | series PWM (GPIO side) |
| U1.20 | 70.4 | 24.31 | IO5 FAN_PWM (LEDC) |

## /FAN_PWM  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J2.4 | 18.24 | 44 | fan PWM ← IO5 |
| R8.2 | 73.5 | 20.588 | fan PWM input |

## /FAN_GATE  (3 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| Q1.1 | 59.062 | 50.05 | gate |
| R1.2 | 64 | 51.912 | gate node |
| R2.1 | 62 | 54.087 | pulldown top |

## /FAN_SW  (3 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| D1.1 | 55 | 54.5 | SS14 anode (FAN_SW) |
| J2.2 | 8.08 | 44 | fan − switched (FAN_SW) |
| Q1.3 | 60.938 | 51 | drain (FAN_SW) |

## /MIST_EN  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| R5.1 | 50.087 | 54 | series gate |
| U1.16 | 70.4 | 19.23 | IO19 MIST_EN |

## /MIST_GATE  (3 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| Q2.1 | 47.062 | 50.05 | gate |
| R5.2 | 51.912 | 54 | gate node |
| R6.1 | 46.087 | 56.5 | pulldown top |

## /MIST_SW  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J5.3 | 79.16 | 55 | MIST_SW switched − |
| Q2.3 | 48.938 | 51 | drain (MIST_SW) |

## /SDA  (7 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J3.3 | 20.66 | 55 | SDA |
| J4.3 | 13.16 | 24 | SDA |
| R3.2 | 29.5 | 41.088 | SDA |
| U1.12 | 70.4 | 14.15 | IO21 SDA |
| U5.4 | 33 | 48.62 | SDA |
| U6.5 | 38.5 | 12.16 | SDA |
| U7.4 | 26 | 45.62 | SDA |

## /SCL  (7 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J3.4 | 25.74 | 55 | SCL |
| J4.4 | 18.24 | 24 | SCL |
| R4.2 | 29.5 | 45.088 | SCL |
| U1.6 | 70.4 | 6.53 | IO22 SCL |
| U5.3 | 33 | 46.08 | SCL |
| U6.4 | 38.5 | 9.62 | SCL |
| U7.3 | 26 | 43.08 | SCL |

## /STEP  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| U1.19 | 45 | 24.31 | IO26 STEP |
| U4.4 | 38.5 | 36.12 | STEP |

## /DIR  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| U1.21 | 45 | 26.85 | IO27 DIR |
| U4.5 | 38.5 | 38.66 | DIR |

## /WATER_LVL  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J7.2 | 8.08 | 34 | WATER_LVL |
| U1.26 | 70.4 | 31.93 | IO4 WATER_LVL |

## /IO32  (3 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J6.10 | 78 | 32.86 | IO32 |
| J8.3 | 42.16 | 55 | soil signal IO32 |
| U1.13 | 45 | 16.69 | IO32 soil ADC1 |

## /IO13  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J6.5 | 78 | 20.16 | IO13 |
| U1.29 | 45 | 37.01 | IO13 |

## /IO14  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J6.6 | 78 | 22.7 | IO14 |
| U1.23 | 45 | 29.39 | IO14 |

## /IO16  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J6.7 | 78 | 25.24 | IO16 |
| U1.24 | 70.4 | 29.39 |  |

## /IO17  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J6.8 | 78 | 27.78 | IO17 |
| U1.22 | 70.4 | 26.85 |  |

## /IO18  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J6.9 | 78 | 30.32 | IO18 |
| U1.18 | 70.4 | 21.77 | IO18 |

## /IO33  (2 pads)

| Pad | X (mm) | Y (mm) | Pin function |
|---|---|---|---|
| J6.11 | 78 | 35.4 | IO33 |
| U1.15 | 45 | 19.23 | IO33 |
