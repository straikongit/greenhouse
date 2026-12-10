#!/usr/bin/env python3
"""Freerouting pipeline step 1: strip routing geometry, shrink the routing
outline, export the Specctra DSN.

Usage: strip_export.py <board.kicad_pcb> <out_stripped.kicad_pcb> <out.dsn>

Steps:
  1. Load the board, delete every track, via and zone (placement + outline kept).
  2. Rewrite Edge.Cuts inset by ROUTE_INSET mm from the real outline. Freerouting
     2.6.0 does not enforce copper-to-edge clearance during routing
     (freerouting/freerouting#558, open), so the routing boundary is shrunk
     instead; the final board keeps the real outline. All pads must sit at least
     ROUTE_INSET inside the real edge or they become unreachable (measured
     minimum pad-to-edge distance on this board: 0.95 mm, U1 pads 1/2).
  3. Export the Specctra DSN. The DSN file name stem must equal the rules-file
     design name (`(rules PCB <stem> ...)`), otherwise Freerouting logs a warning
     and ignores the rules (all traces come out at the default width).

KiCad 10 quirks handled here (verified 2026-12-10):
  - BOARD.Delete() works for tracks and zones (the Python helper pattern below).
  - DSN export drops trace widths; widths live in the .rules file instead.
"""
import re
import sys

import pcbnew

ROUTE_INSET = 0.5  # mm: keep autorouted copper this far from the real edge


def shrink_outline(path: str, inset: float) -> None:
    txt = open(path).read()
    blocks = []
    # match to the block's real close: a line with exactly one tab + ')'.
    # Nested blocks (stroke) close with two tabs, so they do not terminate it.
    for m in re.finditer(r'\(gr_line\n(.*?)\n\t\)', txt, re.S):
        body = m.group(1)
        if '"Edge.Cuts"' not in body:
            continue
        s = re.search(r'\(start ([\d.eE+-]+) ([\d.eE+-]+)\)', body)
        e = re.search(r'\(end ([\d.eE+-]+) ([\d.eE+-]+)\)', body)
        if s and e:
            blocks.append((body, (float(s.group(1)), float(s.group(2))),
                           (float(e.group(1)), float(e.group(2)))))
    if not blocks:
        raise SystemExit('no Edge.Cuts segments found')
    xs = [v for _, s, e in blocks for v in (s[0], e[0])]
    ys = [v for _, s, e in blocks for v in (s[1], e[1])]
    X0, X1, Y0, Y1 = min(xs), max(xs), min(ys), max(ys)

    def pt(x, y):
        if abs(y - Y0) < 1e-6:
            y = Y0 + inset
        elif abs(y - Y1) < 1e-6:
            y = Y1 - inset
        if abs(x - X0) < 1e-6:
            x = X0 + inset
        elif abs(x - X1) < 1e-6:
            x = X1 - inset
        return f'{x:g} {y:g}'

    for body, s, e in blocks:
        new = re.sub(r'\(start [\d.eE+-]+ [\d.eE+-]+\)', f'(start {pt(*s)})', body, count=1)
        new = re.sub(r'\(end [\d.eE+-]+ [\d.eE+-]+\)', f'(end {pt(*e)})', new, count=1)
        txt = txt.replace(body, new, 1)
    open(path, 'w').write(txt)


def main():
    src, out_pcb, out_dsn = sys.argv[1:4]
    b = pcbnew.LoadBoard(src)
    assert b is not None, f'LoadBoard failed: {src}'
    for t in list(b.GetTracks()):
        b.Delete(t)
    for z in list(b.Zones()):
        b.Delete(z)
    b.Save(out_pcb)
    # Shrink a COPY for the DSN only: the stripped board (imported by
    # import_pour.py) must keep the REAL outline, or the final board's
    # Edge.Cuts is 1 mm undersized and traces touching it fail
    # copper_edge_clearance.
    import shutil
    # LoadBoard detects format by extension: the copy must end in .kicad_pcb.
    if out_pcb.endswith('.kicad_pcb'):
        shrunk = out_pcb[:-len('.kicad_pcb')] + '_shrunk.kicad_pcb'
    else:
        shrunk = out_pcb + '_shrunk.kicad_pcb'
    shutil.copyfile(out_pcb, shrunk)
    shrink_outline(shrunk, ROUTE_INSET)
    b2 = pcbnew.LoadBoard(shrunk)
    assert b2 is not None, 'stripped board failed to reload after shrink'
    pcbnew.ExportSpecctraDSN(b2, out_dsn)
    print(f'strip+shrink+DSN ok -> {out_dsn}')


if __name__ == '__main__':
    main()