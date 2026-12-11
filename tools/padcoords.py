import re, json

def parse_se(text):
    # simple s-expression parser
    pos = 0
    def parse():
        nonlocal pos
        while pos < len(text) and text[pos] in ' \t\n\r':
            pos += 1
        if text[pos] == '(':
            pos += 1
            lst = []
            while True:
                while pos < len(text) and text[pos] in ' \t\n\r':
                    pos += 1
                if text[pos] == ')':
                    pos += 1
                    return lst
                if text[pos] == '"':
                    pos += 1
                    s = []
                    while text[pos] != '"':
                        if text[pos] == '\\':
                            pos += 1
                        s.append(text[pos]); pos += 1
                    pos += 1
                    lst.append(''.join(s))
                elif text[pos] == '(':
                    lst.append(parse())
                else:
                    s = []
                    while pos < len(text) and text[pos] not in ' \t\n\r()':
                        s.append(text[pos]); pos += 1
                    lst.append(''.join(s))
        return None
    return parse()

tree = parse_se(open('/home/agent/workspace/testkicad/fan-qwen4/greenhouse/greenhouse.kicad_pcb').read())

def find_all(node, key):
    out = []
    if isinstance(node, list):
        if node and node[0] == key:
            out.append(node)
        for c in node:
            out.extend(find_all(c, key))
    return out

def get(node, key):
    for c in node:
        if isinstance(c, list) and c[0] == key:
            return c
    return None

def num(v):
    return float(v)

out = {}
for fp in find_all(tree, 'footprint'):
    refnode = get(fp, 'property')
    # reference property
    ref = None; val = None
    for c in fp:
        if isinstance(c, list) and c[0] == 'property' and len(c) > 1:
            if c[1] == 'Reference': ref = c[2]
            if c[1] == 'Value': val = c[2]
    at = get(fp, 'at')
    fx, fy = num(at[1]), num(at[2])
    rot = num(at[3]) if len(at) > 3 else 0.0
    pads = {}
    for p in find_all(fp, 'pad'):
        pname = p[1]
        pat = get(p, 'at')
        if not pat: continue
        px, py = num(pat[1]), num(pat[2])
        prot = num(pat[3]) if len(pat) > 3 else 0.0
        # footprint rotation
        r = rot % 360
        # combine pad-local rotation with footprint rotation via matrix
        import math
        a = math.radians(r)  # pad 'at' rotation affects shape, not position
        gx = fx + px*math.cos(a) + py*math.sin(a)
        gy = fy - px*math.sin(a) + py*math.cos(a)
        netn = None
        for c in p:
            if isinstance(c, list) and c[0] == 'net':
                netn = c[1]
        pads[pname] = (round(gx,3), round(gy,3), netn)
    out[ref] = {'value': val, 'origin': (fx, fy), 'rot': rot, 'pads': pads}

json.dump(out, open('/tmp/wiring/pads.json','w'), indent=1)
# verification against handout values
checks = [
    ('U1','1',(45,1.45)), ('U1','4',(70.4,3.99)), ('U1','12',(70.4,14.15)),
    ('R1','1',(64,51.913)), ('R1','2',(64,50.088)),
    ('J2','2',(8.08,44)), ('J5','3',(79.16,55)), ('Q1','3',(60.938,51)),
    ('R3','1',(29.5,42.91)),
]
ok = True
for ref, pn, expect in checks:
    got = out[ref]['pads'].get(pn)
    gx, gy = got[0], got[1]
    good = abs(gx-expect[0])<0.01 and abs(gy-expect[1])<0.01
    if not good: ok = False
    print(f"{ref}.{pn}: got ({gx},{gy}) expect {expect} {'OK' if good else 'MISMATCH'}")
print("ALL OK" if ok else "CHECK FAILED")
print("refs:", sorted(out.keys()))
