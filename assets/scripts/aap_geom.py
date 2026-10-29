#!/usr/bin/env python3
"""Key internal coordinates of an arylazopyrazole (AAP) photoswitch.

Usage:
    aap_geom.py [-a Cpz,Npz,Nph,Cph] [-p Cpz2] [-r Cph2] file.xyz [file2.xyz ...]

Reads plain or multi-frame XYZ files (ORCA *_trj.xyz, OpenQP and BAGEL
trajectories converted to XYZ) and prints, for each frame:

    CNNC   torsion Cpz-Npz=Nph-Cph (180 = E, 0 = Z, ~90 = rotation)
    a_pz   bond angle Cpz-Npz=Nph  (~113-120 at minima, ~180 = inversion at N_pz)
    a_ph   bond angle Npz=Nph-Cph  (~180 = inversion at N_ph)
    NN     N=N bond length (Angstrom)
    t_pz   torsion Nph=Npz-Cpz-Cpz2 (twist of the pyrazole ring)
    t_ph   torsion Npz=Nph-Cph-Cph2 (twist of the phenyl ring)
    type   rough label: planar-E, planar-Z, twisted-Z, rot, inv-pz, inv-ph

Defaults are the 1-based atom numbers of compound 4a in the files of this
tutorial (C3 = pyrazole C4, N10/N11 = azo, C12 = phenyl ipso, C2 and C13
ring neighbours).  For other numbering give -a/-p/-r explicitly.
"""
import os
import sys
import argparse
import numpy as np


def read_xyz(path):
    frames = []
    with open(path) as f:
        lines = f.read().splitlines()
    i = 0
    while i < len(lines):
        if not lines[i].strip():
            i += 1
            continue
        n = int(lines[i].split()[0])
        title = lines[i + 1].strip()
        xyz = np.array([[float(x) for x in l.split()[1:4]]
                        for l in lines[i + 2:i + 2 + n]])
        frames.append((title, xyz))
        i += n + 2
    return frames


def angle(a, b, c):
    u, v = a - b, c - b
    cosang = np.dot(u, v) / np.linalg.norm(u) / np.linalg.norm(v)
    return np.degrees(np.arccos(np.clip(cosang, -1.0, 1.0)))


def torsion(a, b, c, d):
    b0, b1, b2 = a - b, c - b, d - c
    b1 /= np.linalg.norm(b1)
    v = b0 - np.dot(b0, b1) * b1
    w = b2 - np.dot(b2, b1) * b1
    x = np.dot(v, w)
    y = np.dot(np.cross(b1, v), w)
    return np.degrees(np.arctan2(y, x))


def label(cnnc, apz, aph):
    if apz > 160:
        return "inv-pz"
    if aph > 160:
        return "inv-ph"
    t = abs(cnnc)
    if t > 150:
        return "planar-E"
    if 60 < t < 120:
        return "rot"
    if t < 30:
        return "planar-Z"
    return "twisted-Z" if t < 60 else "twisted-E"


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("-a", "--azo", default="3,10,11,12",
                   help="Cpz,Npz,Nph,Cph (1-based) [3,10,11,12]")
    p.add_argument("-p", "--pz", type=int, default=2,
                   help="pyrazole ring atom bonded to Cpz [2]")
    p.add_argument("-r", "--ph", type=int, default=13,
                   help="phenyl ring atom bonded to Cph [13]")
    args = p.parse_args()
    c1, n1, n2, c2 = (int(x) - 1 for x in args.azo.split(","))
    rp, rh = args.pz - 1, args.ph - 1

    print(f"{'file':28s} {'frame':>5s} {'CNNC':>7s} {'a_pz':>6s} {'a_ph':>6s} "
          f"{'NN':>6s} {'t_pz':>7s} {'t_ph':>7s}  type")
    for path in args.files:
        for k, (title, x) in enumerate(read_xyz(path), 1):
            cnnc = torsion(x[c1], x[n1], x[n2], x[c2])
            apz = angle(x[c1], x[n1], x[n2])
            aph = angle(x[n1], x[n2], x[c2])
            nn = np.linalg.norm(x[n1] - x[n2])
            tpz = torsion(x[n2], x[n1], x[c1], x[rp])
            tph = torsion(x[n1], x[n2], x[c2], x[rh])
            print(f"{os.path.basename(path)[:28]:28s} {k:5d} {cnnc:7.1f} {apz:6.1f} {aph:6.1f} "
                  f"{nn:6.3f} {tpz:7.1f} {tph:7.1f}  {label(cnnc, apz, aph)}")


if __name__ == "__main__":
    sys.exit(main())
