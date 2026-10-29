## 🔆 Photochemistry of an arylazopyrazole photoswitch (AAP 4a)

This tutorial shows how to map the excited-state landscape of a "real" photoswitch — minima, conical intersections (MECIs), singlet–triplet crossings (MECPs) and thermal transition states — with four programs that complement each other:

| Program | Method | What we use it for |
|---|---|---|
| [OpenQP](./AAP_OPENQP.MD) | MRSF-TDDFT | main workhorse: all optimisations including S1/S0 MECIs, MECPs and S0 transition states |
| [ORCA](./AAP_ORCA.MD) | (TDA-)TDDFT, SF-TDA | S0 minima and frequencies, spectra, solvent (CPCM), spin–orbit coupling |
| [Turbomole](./AAP_TURBO.MD) | RI-ADC(2) | wavefunction check of excited-state minima and S2/S1, S1/T crossings |
| [BAGEL](./AAP_BAGEL.MD) | XMS-CASPT2 | multireference reference energies at all critical points; selected re-optimisations |

All jobs are submitted on WCSS (Bem2/Lem, Slurm) with the `qjob` wrappers `Orca`, `Turbomole`, `Openqp` and `Bagel`.

<details>
<summary><strong>🧪 The molecule</strong></summary>

Compound **4a** of Weston et al.[^1] is an N-methyl arylazopyrazole carrying a *para*-N-hydroxyacrylamide (hydroxamic acid) group on the phenyl ring, (E)-3-{4-[(1,3,5-trimethyl-1H-pyrazol-4-yl)diazenyl]phenyl}-N-hydroxyacrylamide, C<sub>15</sub>H<sub>17</sub>N<sub>5</sub>O<sub>2</sub>, 39 atoms, 158 electrons (79 doubly occupied orbitals). Analogues 4b and 4c carry benzyl and naphthyl groups at the pyrazole nitrogen. The arylazopyrazole switches themselves were introduced in Weston et al., JACS 2014.[^2] In DMSO, UVA light (≈365 nm) gives photostationary states with 93–97% Z, and 532 nm light gives 92–93% E.[^1]

Starting structures are in [assets/aap/geom](./assets/aap/geom) (PBE0-D4/def2-TZVP, vacuum):

| File | Content |
|---|---|
| `4aE.xyz` | E isomer, lowest conformer found so far (E2); **has one ≈40i cm⁻¹ mode — re-optimise first** |
| `4aE_conf1.xyz` | E isomer, other hydroxamic-acid conformer (E1), 3.3 kcal/mol above E2 |
| `4aZ.xyz` | Z isomer, lowest conformer (Z2), 13.8 kcal/mol above E2 (electronic energy) |
| `4aZ_conf1.xyz` | Z isomer, conformer Z1, 17.0 kcal/mol above E2 |
| `4a_rot_guess.xyz` | twisted structure (C–N=N–C ≈ −92°) from a TDA S1 scan: start for rotational MECI, T1, MECPs, S0 TS |
| `4a_inv_guess.xyz` | semi-inverted structure (C–N=N angle at N<sub>pz</sub> ≈ 154°): start for an inversion-type MECI |
| `4mE_cut.xyz` | model **4m** = 4a without the acrylohydroxamic group (1,3,5-trimethyl-4-phenylazopyrazole, C<sub>12</sub>H<sub>14</sub>N<sub>4</sub>, 30 atoms, 57 doubly occupied orbitals), cut from `4aE.xyz` with H on C17; **not optimised** |

Atom numbering (1-based, the same in all files): pyrazole N1–C2–C3–C4–N5 (C3 is the carbon bearing the azo group), azo N10 (pyrazole side, N<sub>pz</sub>) and N11 (phenyl side, N<sub>ph</sub>), phenyl ipso carbon C12. The key coordinates are:

- C3–N10=N11–C12 torsion (180° E, ≈0–15° Z, ≈90° rotation),
- C3–N10=N11 and N10=N11–C12 angles (≈115–125° at minima, → 180° for inversion; AAPs can invert at **either** nitrogen),
- twists of the two rings with respect to the azo plane.

The script [aap_geom.py](./assets/scripts/aap_geom.py) prints all of them for any XYZ file or trajectory and gives a rough label (`planar-E`, `planar-Z`, `rot`, `inv-pz`, `inv-ph`):
```bash
aap_geom.py assets/aap/geom/*.xyz
```
```
file                         frame    CNNC   a_pz   a_ph     NN    t_pz    t_ph  type
4aE.xyz                          1   180.0  115.9  114.6  1.253  -180.0    -0.1  planar-E
4aZ.xyz                          1   -12.0  125.0  123.6  1.242   153.5   -49.9  planar-Z
4a_inv_guess.xyz                 1    -0.0  153.8  124.8  1.236   -94.0    -0.4  planar-Z
4a_rot_guess.xyz                 1   -91.6  121.4  123.1  1.285    -0.1     0.2  rot
```
</details>

<details>
<summary><strong>⚙️ Setting up the environment at WCSS</strong></summary>

### 1. qjob wrappers

The [qjob](https://github.com/rgora/qjob) scripts write and submit the Slurm job, copy files to the node-local scratch and back, and keep the output next to the input. Install them once:

```bash
mkdir -p ~/bin
git clone https://github.com/rgora/qjob.git ~/bin/qjob
ln -s ~/bin/qjob/bin/Orca ~/bin/Orca
ln -s ~/bin/qjob/bin/Turbomole ~/bin/Turbomole
```

The OpenQP and BAGEL bundles (`qjob-openqp`, `qjob-bagel`) are not public; copy them from my account (or ask me to put them into your `~/bin`):

```bash
cp -r ~rgora/bin/qjob-openqp ~rgora/bin/qjob-bagel ~/bin/
for app in Openqp:qjob-openqp Bagel:qjob-bagel; do
  w=${app%%:*} d=${app##*:}
  printf '#!/bin/bash\nexport QJOB_PROFILE=${QJOB_PROFILE:-wcss}\nexec "$HOME/bin/%s/bin/%s" "$@"\n' $d $w > ~/bin/$w
  chmod +x ~/bin/$w
done
```

Make sure `~/bin` is in `PATH` (in `~/.bashrc`: `export PATH=$HOME/bin:$PATH`). The wrappers use the `~/PD` link to the project directory (the OpenQP build lives in `~/PD/opt/openqp/1.3.1`), so `~/PD` must point to the project storage `/lustre/pd01/hpc-rgora-1721393588`.

Check that everything works without submitting anything:
```bash
Orca -h; Turbomole -h; Openqp -h; Bagel -h
Openqp --debug 01_S0_E.inp      # prints the job script, does not submit
```

### 2. Common options

All wrappers share the same options (`-h` shows the defaults of each program):

```
-c N        cores (Orca/Bagel: MPI ranks; Openqp/Turbomole smp: threads)
-m GB       memory per node          -t H        wall time in hours (or D-HH:MM:SS)
-p NAME     partition                -s TYPE:SIZE  TMPDIR (shm|local|lustre)
-C "FILES"  extra files copied to TMPDIR    -B "FILES"  files copied back
-v VER      program/module version   --name NAME  job name
--debug     print the job script only        --local  run here (inside an srun allocation)
```

Typical resources for 4a used in this tutorial:

| Job | Command |
|---|---|
| ORCA DFT/TDDFT opt | `Orca -c 16 -m 64 -t 72 job.inp` (`%maxcore 3000` × 16 = 48 GB < 90% of 64 GB) |
| OpenQP MRSF opt/MECI | `Openqp -c 16 -m 48 -t 120 -C 'geom.xyz' job.inp` |
| Turbomole ADC(2) opt | `Turbomole -c 16 -m 64 -t 120 jobex -level cc2 -c 300` |
| BAGEL XMS-CASPT2 single point | `Bagel -c 32 -m 180 -t 72 job.json` |

There is no need to give a partition: Slurm at WCSS chooses it from the wall time, so set `-t` sensibly (the `Openqp` profile defaults are only 4 threads, 8 GB and 24 h). Monitor jobs with `squeue -u $USER`, `sacct -j <jobid>`, cancel with `scancel <jobid>`.

### 3. Directory layout

Keep one directory per calculation (OpenQP and BAGEL write files with fixed names):

```
~/PD/AAP/4a/
  geom/                 start structures (copy assets/aap/geom here)
  orca/  S0_E/ S0_Z/ vee_E/ S1_E/ T1/ ciopt_sf/ soc_*/
  oqp/   bhhlyp/ dtcam-aee/   each with: S0_E/ S0_Z/ vee/ S1/ T1/ meci_rot/ meci_inv/ meci_S2S1/ mecp_S1T1/ mecp_S0T1/ ts_S0/
  tm/    S0_mp2/ S1_adc2/ T1_adc2/ vee_adc2/ ciopt_*/
  bagel/ hf/ sp_<structure>/ opt_*/
~/PD/AAP/4m/            the model: same layout (orca/ oqp/{bhhlyp,dtcam-aee}/ tm/ bagel/)
```
</details>

<details>
<summary><strong>🗺️ Workflow</strong></summary>

1. **S0 minima** of E and Z (ORCA, PBE0-D4/def2-TZVP; frequencies, no imaginary modes) → `S0_E.xyz`, `S0_Z.xyz`. → [ORCA](./AAP_ORCA.MD)
2. **Franck–Condon region**: vertical singlets and triplets with MRSF, TDA-TDDFT, ADC(2) and XMS-CASPT2; assign nπ* (S1) and ππ* (S2) at both isomers; compare with the experimental spectra.
3. **MRSF S0 minima** (needed as reference points on the MRSF surface) and **excited-state minima** S1, T1 (and T2 if it lies below S1). → [OpenQP](./AAP_OPENQP.MD)
4. **MECIs**: S1/S0 rotational (C–N=N–C ≈ 90°), S1/S0 inversion-type at N<sub>pz</sub> and at N<sub>ph</sub>, S2/S1. Check the type of each MECI with `aap_geom.py` (peaked/sloped character from the gradients at the MECI).
5. **MECPs and SOC**: S1/T1 and S0/T1 (and S1/T2); SOC matrix elements at the MECPs and at the S1 and T1 minima (ORCA).
6. **Thermal Z→E**: S0 transition states for rotation and inversion (MRSF; DFT for the closed-shell inversion TS), and the triplet route Z → S0/T1 MECP → T1 → S0/T1 MECP → E.
7. **Validation and choice of the MRSF functional**: every MRSF step is done with **two functionals, BHHLYP and DTCAM-AEE**; the one that agrees better with ADC(2) and XMS-CASPT2 is used for the final diagram. ADC(2) re-optimisation of excited-state minima and S2/S1 crossings → [Turbomole](./AAP_TURBO.MD); XMS-CASPT2 single points at every MRSF critical point and XMS-CASPT2 optimisation of the key structures → [BAGEL](./AAP_BAGEL.MD).
8. **Model 4m** (no acrylohydroxamic group): the same critical points optimised with MRSF (both functionals), ADC(2) **and** XMS-CASPT2 — a complete benchmark on each method's own geometries, which is affordable for 30 atoms. Comparing 4m with 4a at the MRSF/ADC(2) level shows what the push–pull substituent changes.
9. **Energy diagram**: all energies relative to E-S0 on one surface (one method, its own geometries), plus the cross-method table at MRSF geometries.

</details>

<details>
<summary><strong>⚠️ Things that bite</strong></summary>

- **State numbering differs between programs.** OpenQP (MRSF): root 1 of the singlet manifold is S0, root 2 is S1; the lowest triplet is printed as `T0`. ORCA TDDFT: `IRoot 1` is S1 (S0 is not a root), but in spin-flip mode root 1 ≈ S0. Turbomole ricc2: `(a 1)` is the first excited state. BAGEL: states counted from 0 (S0 = 0), orbitals counted from 1.
- **Ordinary TDDFT and ADC(2) cannot describe the S1/S0 intersection properly** (the ground state is not treated on the same footing as the excited states). Use MRSF (or SF-TDA in ORCA) for S1/S0 MECIs and treat ADC(2) S1/S0 crossings only as rough estimates.
- **A finished job is not a converged job.** Check `opt_status.txt` (OpenQP), `GEO_OPT_CONVERGED` (Turbomole), `THE OPTIMIZATION HAS CONVERGED` (ORCA); for MECIs and MECPs check that the energy gap actually went to zero.
- **Root flipping.** Follow the character of the state (nπ* vs ππ*) along an optimisation: NTOs in ORCA, the leading excitations in the OpenQP log, the CI vectors in BAGEL.
- **Conformers.** E2 and Z2 share the same hydroxamic-acid conformation; compare isomers within the same conformer family (or the global minima of both).

</details>

[^1]: C. E. Weston et al., *ACS Infect. Dis.* **2017**, 3, 152–161, [10.1021/acsinfecdis.6b00148](https://doi.org/10.1021/acsinfecdis.6b00148).
[^2]: C. E. Weston, R. D. Richardson, P. R. Haycock, A. J. P. White, M. J. Fuchter, *J. Am. Chem. Soc.* **2014**, 136, 11878–11881, [10.1021/ja505169m](https://doi.org/10.1021/ja505169m).
