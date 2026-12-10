#!/usr/bin/env python3
"""Freerouting pipeline step 2: import the SES, add full-connect GND pours on
F.Cu and B.Cu, fill, save.

Usage: import_pour.py <stripped.kicad_pcb> <route.ses> <out_final.kicad_pcb>

KiCad 10 quirks handled here (verified 2026-12-10):
  - ImportSpecctraSES is ADDITIVE: the input board must be stripped of tracks
    first, otherwise existing geometry doubles.
  - SHAPE_POLY_SET.Append segfaults in this build: zones are text-inserted into
    the file, then filled via ZONE_FILLER.
  - The parser rejects (zone_connect 2), (connect_pads full) and
    (island_removal_mode 0) file tokens (LoadBoard returns None, silently):
    use SetPadConnection(ZONE_CONNECTION_FULL) / SetIslandRemovalMode(0) in
    memory before filling.
  - GND is routed by Freerouting at the Gnd03 class width (0.3 mm); those traces
    stitch the pours, so no isolated islands appear. Do NOT exclude GND from the
    autorouter (ignore_net_classes) — that leaves the pours disconnected and
    produces unconnected zone-island errors.
  - kicad-cli pcb drc silently re-reads a stale JSON if the board fails to load:
    always assert LoadBoard(...) is not None before trusting a DRC result.
"""
import re
import sys
import uuid

import pcbnew

ZONE_INSET = 0.5  # mm from the real board edge


def outline_bbox(path):
    txt = open(path).read()
    xs, ys = [], []
    for m in re.finditer(r'\(gr_line\n(.*?)\n\t\)', txt, re.S):
        body = m.group(1)
        if '"Edge.Cuts"' not in body:
            continue
        for coord in re.findall(r'\((?:start|end) ([\d.eE+-]+) ([\d.eE+-]+)\)', body):
            xs.append(float(coord[0]))
            ys.append(float(coord[1]))
    if not xs:
        raise SystemExit('no Edge.Cuts segments found')
    return min(xs), max(xs), min(ys), max(ys)


def main():
    strip, ses, out = sys.argv[1:4]
    b = pcbnew.LoadBoard(strip)
    assert b is not None, f'LoadBoard failed: {strip}'
    pcbnew.ImportSpecctraSES(b, ses)
    b.BuildListOfNets()
    tmp = out + '.tmp'
    b.Save(tmp)

    X0, X1, Y0, Y1 = outline_bbox(tmp)
    p0, p1 = X0 + ZONE_INSET, X1 - ZONE_INSET
    q0, q1 = Y0 + ZONE_INSET, Y1 - ZONE_INSET
    txt = open(tmp).read().rstrip()
    zs = ''
    for layer in ('F.Cu', 'B.Cu'):
        zs += (f'\n\t(zone\n\t\t(net "/GND")\n\t\t(layer "{layer}")\n'
               f'\t\t(uuid "{uuid.uuid4()}")\n'
               f'\t\t(polygon\n\t\t\t(pts (xy {p0:g} {q0:g}) (xy {p1:g} {q0:g}) '
               f'(xy {p1:g} {q1:g}) (xy {p0:g} {q1:g}))\n\t\t)\n\t)')
    txt = txt[:-1] + zs + '\n)\n'
    open(out, 'w').write(txt)

    b2 = pcbnew.LoadBoard(out)
    assert b2 is not None, 'zoned board failed to reload'
    for z in b2.Zones():
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(0)
    pcbnew.ZONE_FILLER(b2).Fill(list(b2.Zones()))
    b2.Save(out)
    print(f'import+pour ok -> {out}')


if __name__ == '__main__':
    main()