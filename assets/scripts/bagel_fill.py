#!/usr/bin/env python3
"""Insert an XYZ geometry into a BAGEL JSON template.

Usage:
    bagel_fill.py template.json geometry.xyz > input.json
    bagel_fill.py -f N template.json trajectory.xyz > input.json   (frame N, 1-based; default: last)

The template is an ordinary BAGEL input whose first block has
"title" : "molecule"; its "geometry" list (which may be empty) is replaced by
the atoms of the XYZ file (Angstrom; "angstrom" : true is enforced).
Everything else (basis, active space, optimize block, ...) is kept, so one
template per job type can be reused for every structure.
"""
import sys
import json
import argparse

TAG = "@@GEOMETRY@@"


def read_frames(path):
    frames, lines = [], open(path).read().splitlines()
    i = 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        n = int(lines[i].split()[0])
        atoms = []
        for l in lines[i + 2:i + 2 + n]:
            s = l.split()
            atoms.append((s[0].capitalize(), [float(x) for x in s[1:4]]))
        frames.append(atoms)
        i += n + 2
    return frames


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("template")
    p.add_argument("xyz")
    p.add_argument("-f", "--frame", type=int, default=0,
                   help="frame of a multi-frame XYZ (1-based, default: last)")
    a = p.parse_args()
    inp = json.load(open(a.template))
    frames = read_frames(a.xyz)
    geom = frames[a.frame - 1] if a.frame > 0 else frames[-1]
    mol = next(b for b in inp["bagel"] if b.get("title") == "molecule")
    mol["angstrom"] = True
    mol["geometry"] = TAG
    txt = json.dumps(inp, indent=2)
    pad = " " * 8
    rows = ",\n".join(
        f'{pad}{{ "atom" : "{el}", "xyz" : [ {x:14.8f}, {y:14.8f}, {z:14.8f} ] }}'
        for el, (x, y, z) in geom)
    txt = txt.replace(f'"{TAG}"', "[\n" + rows + "\n      ]")
    json.loads(txt)                      # sanity check
    print(txt)


if __name__ == "__main__":
    sys.exit(main())
