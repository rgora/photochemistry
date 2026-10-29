## 🚀 MRSF-TDDFT with OpenQP: the 4a landscape

[← back to the AAP overview](./AAP.MD)

<details>
<summary><strong>📘 Why MRSF-TDDFT and how OpenQP numbers the states</strong></summary>

Mixed-reference spin-flip TDDFT (MRSF-TDDFT) starts from a high-spin (M<sub>S</sub> = +1) ROHF/ROKS triplet reference and generates the singlet (or triplet) states by spin-flipping excitations. The closed-shell ground state S0 is then one of the response states, so S0 and S1 are described on the same footing and the S1/S0 seam has the correct dimensionality — this is exactly what linear-response TDDFT and ADC(2) cannot do. MRSF also removes most of the spin contamination of the older SF-TDDFT. The standard functional is BHHLYP (50% HF exchange); the DTCAM family (e.g. DTCAM-AEE) is tuned for MRSF excitation energies and intersections and is worth a check at the key points. MRSF was introduced by Lee et al.[^1] and is the core method of OpenQP.[^2]

**In this project every MRSF calculation is done twice, with `functional=bhhlyp` and with `functional=dtcam-aee`**, in parallel directories (`oqp/bhhlyp/…`, `oqp/dtcam-aee/…`); the inputs in `assets/aap/openqp` use BHHLYP:
```bash
sed 's/^functional=bhhlyp/functional=dtcam-aee/' 05_meci_S1S0_rot.inp > ../dtcam-aee/meci_rot/05_meci_S1S0_rot.inp
```
The functional that reproduces ADC(2) and XMS-CASPT2 better (vertical energies, relative energies of minima and MECIs, MECI structures on the model 4m) is kept for the final picture.

What every MRSF input must contain:

```
[input]   method=tdhf
[scf]     type=rohf    multiplicity=3      # the triplet reference, NOT the state you want
[tdhf]    type=mrsf    multiplicity=1      # 1 = singlet manifold, 3 = triplet manifold
          nstate=N                          # number of response roots
```

State numbering (MRSF, singlet manifold): **root 1 = S0, root 2 = S1, root 3 = S2, …** Root 0 is the internal triplet reference and is not a physical state. In the triplet manifold root 1 is the lowest triplet, which OpenQP prints as `T0` (conventionally T1). OpenQP prints the physical labels in the log, e.g. `PyOQP Physical target state(s): S1/T0` — always check that line.

The input is a plain INI-like file; geometry either inline or as `system=file.xyz` (Å). On WCSS the build is `~/PD/opt/openqp/1.3.1` (OpenMP only, no MPI), called by the `Openqp` wrapper.

</details>

<details>
<summary><strong>⚙️ Running OpenQP through qjob</strong></summary>

```bash
cd ~/PD/AAP/4a/oqp/S0_E
cp ~/PD/AAP/4a/geom/4aE.xyz .
cp <tutorial>/assets/aap/openqp/01_S0_E.inp .
Openqp -c 16 -m 48 -t 120 -C '4aE.xyz' 01_S0_E.inp
```

- `-c` is the number of OpenMP threads, `-m` memory in GB. The profile defaults are 4 threads, 8 GB and 24 h; give `-t` for longer jobs (Slurm picks the partition from the wall time).
- An `.xyz` (or `.json`) file with the same base name as the input is copied automatically; any other file must be listed with `-C` (here `4aE.xyz`, because the input is `01_S0_E.inp`).
- Each job runs in its own scratch directory; results come back to `01_S0_E-qjob-<jobid>/`: the native log `01_S0_E.log`, `stdout.log`, `stderr.log`, `opt_status.txt`, the final geometry and the trajectory, Molden files.
- Scratch is removed on success and kept on failure.
- **A zero exit status does not mean the optimisation converged.** Read the end of the log and `opt_status.txt`.

To test an input quickly, take an interactive allocation and run it there:
```bash
sub-interactive                 # WCSS helper; see 'sub-interactive -h' for cores/memory/time
Openqp --local -c 4 -m 8 01_S0_E.inp
```

</details>

<details>
<summary><strong>🧪 1. S0 minima and vertical excitations</strong></summary>

[01_S0_E.inp](./assets/aap/openqp/01_S0_E.inp) — S0 is root 1 of the MRSF singlet manifold:

```ini
# MRSF-TDDFT/BHHLYP/6-31G* S0 minimum of E-4a (MRSF root 1 = S0)
[input]
system=4aE.xyz
charge=0
runtype=optimize
method=tdhf
functional=bhhlyp
basis=6-31g*

[guess]
type=huckel

[scf]
type=rohf
multiplicity=3
maxit=200
conv=1e-7

[tdhf]
type=mrsf
multiplicity=1
nstate=4
maxit=100
conv=1e-6
zvconv=1e-6

[optimize]
istate=1
maxit=300
```

Do the same for Z ([01_S0_Z.inp](./assets/aap/openqp/01_S0_Z.inp)). Use the ORCA S0 minimum as the start (`S0_E.xyz` after the ORCA re-optimisation); call the MRSF minima `S0_E_mrsf.xyz` and `S0_Z_mrsf.xyz`. All MRSF excited-state energies are later referred to the MRSF E-S0 energy.

Vertical excitations at the S0 minimum: [02_vee_singlets.inp](./assets/aap/openqp/02_vee_singlets.inp) (`runtype=energy`, `nstate=8`) and [02_vee_triplets.inp](./assets/aap/openqp/02_vee_triplets.inp) (`[tdhf] multiplicity=3`, `nstate=6`). In the log find the table of states (energies, oscillator strengths) and the dominant configurations; identify S1 = nπ* (very weak at E, stronger at Z) and the bright ππ* state. Because S0 is a response root, the excitation energy S0→Sn is E(root n+1) − E(root 1) — OpenQP prints it in the `S0 -> Sn` lines.

</details>

<details>
<summary><strong>🧪 2. Excited-state minima: S1 and T1</strong></summary>

S1 ([03_S1_opt.inp](./assets/aap/openqp/03_S1_opt.inp)): `istate=2`, `nstate=5`. Run it twice:
- from `S0_E_mrsf.xyz` — a planar or slightly twisted nπ* minimum may exist on the E side,
- from `4a_rot_guess.xyz` — the twisted region where S1 usually goes down to the S1/S0 seam.

T1 ([04_T1_opt.inp](./assets/aap/openqp/04_T1_opt.inp)): triplet manifold, root 1:
```ini
[tdhf]
type=mrsf
multiplicity=3
nstate=4

[optimize]
istate=1
```
Start from the twisted guess; for azo switches the lowest triplet minimum is expected near C–N=N–C ≈ 90°. Run `aap_geom.py` on every final structure and keep a table: energy, C–N=N–C, both C–N=N angles, ring twists, state character.

</details>

<details>
<summary><strong>✨ 3. Conical intersections (MECI)</strong></summary>

`runtype=meci`, `istate`/`jstate` are the two roots (jstate > istate):

[05_meci_S1S0_rot.inp](./assets/aap/openqp/05_meci_S1S0_rot.inp):
```ini
[input]
system=4a_rot_guess.xyz
runtype=meci
...
[tdhf]
type=mrsf
multiplicity=1
nstate=4

[optimize]
istate=1          # S0
jstate=2          # S1
maxit=500
energy_gap=1e-5
```

Run three S1/S0 searches with different starts:

| Input | Start | Expected type |
|---|---|---|
| `05_meci_S1S0_rot.inp` | `4a_rot_guess.xyz` (or the twisted S1 minimum) | rotation, C–N=N–C ≈ 90° |
| `05_meci_S1S0_inv.inp` | `4a_inv_guess.xyz` | inversion/pedal at N<sub>pz</sub> |
| copy of the above | a guess with the N10=N11–C12 angle opened to ≈150° | inversion at N<sub>ph</sub> |

and the S2/S1 MECI ([06_meci_S2S1.inp](./assets/aap/openqp/06_meci_S2S1.inp): `istate=2`, `jstate=3`, `nstate=5`), starting from the S0 minimum or from a short S2 optimisation.

The default search (`meci_search=auto`) starts with a penalty function and switches to the BaekA algorithm[^3] if it stalls. In the convergence table watch the column with the gap: a converged MECI has a gap below `energy_gap` **and** small gradients. If the gap stalls at a finite value the search has found a minimum of the mean energy, not an intersection — restart from another guess. Different starting points converging to the same structure (compare with `aap_geom.py`, RMSD) is a good sign.

</details>

<details>
<summary><strong>🔀 4. Singlet–triplet crossings (MECP) and thermal TS</strong></summary>

`runtype=mecp` needs two states of different multiplicity, given by `istate/imult` and `jstate/jmult` (roots within each manifold):

[07_mecp_S1T1.inp](./assets/aap/openqp/07_mecp_S1T1.inp):
```ini
[input]
system=S1_opt.xyz
runtype=mecp
...
[tdhf]
type=mrsf
multiplicity=1
nstate=5

[optimize]
istate=2          # S1  (singlet root 2)
imult=1
jstate=1          # T1  (triplet root 1, printed as T0)
jmult=3
maxit=500
energy_gap=1e-5
```

and [07_mecp_S0T1.inp](./assets/aap/openqp/07_mecp_S0T1.inp) (`istate=1`, `imult=1`, `jstate=1`, `jmult=3`) started from the T1 minimum. Near a twisted azo geometry the S0/T1 crossing is usually very close to the T1 minimum; it controls the triplet-mediated thermal Z→E isomerisation and the return from T1 to S0. Again: check that the gap is really zero at the end — the search converges to a minimum of the energy even when the two surfaces do not cross in that region.

Spin–orbit coupling at the MECPs is computed with ORCA ([05_soc_sp.inp](./assets/aap/orca/05_soc_sp.inp)); OpenQP 1.3.1 also has `runtype=soc` (see `examples/SOC/H2O_BHHLYP_SOC.inp` in the installation), which gives SOC at the MRSF level — worth comparing with ORCA at a few points.

Thermal Z→E transition states on S0 ([08_ts_S0.inp](./assets/aap/openqp/08_ts_S0.inp)): `runtype=ts`, `istate=1`. The rotational TS of an azo compound has strong biradical character, which MRSF describes properly (closed-shell DFT does not); the inversion TS is closed-shell and can also be checked with DFT in ORCA. Start from `4a_rot_guess.xyz` and `4a_inv_guess.xyz`, then confirm every TS with a numerical Hessian ([09_hess_S0.inp](./assets/aap/openqp/09_hess_S0.inp), `[hess] state=1`): exactly one imaginary frequency along the isomerisation coordinate. The numerical MRSF Hessian of 4a needs ≈ 6 × 39 gradients, so keep it for TSs and a few minima.

</details>

<details>
<summary><strong>📊 5. What to collect</strong></summary>

For every structure: final energy of all roots (singlet and triplet manifolds at the same geometry: run a singlet and a triplet `runtype=energy` job on each final structure), the structure (`*.xyz` in the results directory), the key coordinates from `aap_geom.py`, the character of the states, and for MECIs the gradient difference and the energy gap. Put everything into one table (energies relative to E-S0 at MRSF) — this is the backbone of the photochemical scheme; ADC(2) and XMS-CASPT2 numbers are added as further columns.

</details>

The inputs were checked against OpenQP 1.2.1 (pip package; the MECP and MECI keywords and the state labels were tested on ethylene). WCSS runs 1.3.1 — if an input is rejected, compare it with the examples in `~/PD/opt/openqp/1.3.1/examples` (e.g. `OPT/C2H4_BHHLYP-MRSFTDDFT_MECP_OQP.inp`, `..._MECP_PENALTY.inp`, `..._MECP_SQP.inp` for the MECP variants).

[^1]: S. Lee, M. Filatov, S. Lee, C. H. Choi, *J. Chem. Phys.* **2018**, 149, 104101.
[^2]: V. Mironov et al., *J. Chem. Theory Comput.* **2024**, OpenQP: A Quantum Chemical Platform Featuring MRSF-TDDFT with an Emphasis on Open-Source Ecosystem.
[^3]: S. Baek, S. Lee, M. Filatov, C. H. Choi, *J. Phys. Chem. A* **2021**, 125, 1994.
