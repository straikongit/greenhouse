#!/usr/bin/env bash
# Freerouting auto-route pipeline for the fan board.
#
# Usage:  ./reroute.sh [outdir]          (default outdir: tools/out)
# Output: <outdir>/fan_route_final.kicad_pcb  — candidate board, DRC-verified.
# Install (after reviewing the DRC report):
#   cp <outdir>/fan_route_final.kicad_pcb ../greenhouse/greenhouse.kicad_pcb
#
# Requires: tools/freerouting-cli (see tools/README.md), kicad-cli, python3-pcbnew.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BOARD="$ROOT/greenhouse/greenhouse.kicad_pcb"
PRO="$ROOT/greenhouse/greenhouse.kicad_pro"
FR="$ROOT/tools/freerouting-cli"
OUT="${1:-$ROOT/tools/out}"
mkdir -p "$OUT"

[ -x "$FR" ] || { echo "ERROR: missing executable $FR — see tools/README.md" >&2; exit 1; }
[ -f "$BOARD" ] || { echo "ERROR: missing $BOARD" >&2; exit 1; }

# 1+2: strip tracks/vias/zones, shrink routing outline 0.5 mm, export DSN
python3 "$ROOT/tools/strip_export.py" "$BOARD" "$OUT/fan_route.kicad_pcb" "$OUT/fan_route.dsn"

# 3: autoroute. The .kicad_pro supplies hole clearance (250 um) and the min
# track width; the .rules file supplies per-class widths (power 0.6 / GND 0.3 /
# signal 0.2 mm). Design name in fan_route.rules must match the DSN stem.
"$FR" -de "$OUT/fan_route.dsn+$ROOT/tools/fan_route.rules+$PRO" -do "$OUT/fan_route.ses"

# 4+5: import into a fresh stripped copy, add GND pours, fill
python3 "$ROOT/tools/import_pour.py" "$OUT/fan_route.kicad_pcb" "$OUT/fan_route.ses" "$OUT/fan_route_final.kicad_pcb"

# 6: DRC (CLI writes <board>-drc.json next to the board; do not redirect stdout
# into the report file — it yields an empty file)
cd "$OUT"
kicad-cli pcb drc fan_route_final.kicad_pcb --format json --severity-all \
    --schematic-parity --all-track-errors > /dev/null 2>&1
python3 - "$OUT/fan_route_final-drc.json" << 'PY'
import json, sys
d = json.load(open(sys.argv[1]))
errs = [v for v in d['violations'] if v['severity'] == 'error']
warns = [v for v in d['violations'] if v['severity'] == 'warning']
unc = d.get('unconnected_items', [])
print(f"errors: {len(errs)}  warnings: {len(warns)}  unconnected: {len(unc)}  parity: {len(d.get('schematic_parity', []))}")
for v in errs[:20]:
    print('ERR:', v['type'], '|', v['items'][0]['description'][:120])
sys.exit(1 if errs or unc else 0)
PY
echo "OK — candidate: $OUT/fan_route_final.kicad_pcb"