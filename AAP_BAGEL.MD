## 🚀 BAGEL: XMS-CASPT2 reference energies for 4a

[← back to the AAP overview](./AAP.MD)

XMS-CASPT2 is the reference method of this project: it describes S0, S1, S2 and the triplets on the same footing, including the S1/S0 seam. For a molecule of the size of 4a (39 atoms, ≈390 basis functions in cc-pVDZ) analytic XMS-CASPT2 gradients are expensive, so it is used in two ways: **single points at all MRSF critical points of 4a** plus optimisation of its key structures (S1 minimum, S1/S0 MECIs), and a **full set of optimisations on the model 4m** (4a without the acrylohydroxamic group, 30 atoms), where the same points are also optimised with MRSF and ADC(2). The BAGEL input format, the choice of the active space and the MECI optimisation are explained step by step for ethylene in [BAGEL.MD](./BAGEL.MD); read that first.

<details>
<summary><strong>⚙️ Running BAGEL through qjob and preparing inputs</strong></summary>

```bash
Bagel -c 32 -m 180 -t 72 sp_S0E.json
Bagel --debug sp_S0E.json        # show the job script only
Bagel -h                         # defaults of the WCSS profile (module BAGEL 1.2.2-foss-2021a)
```

BAGEL writes files with fixed names (`opt.log`, `opt_history.molden`, `casscf.log`, …), so use one directory per job.

BAGEL inputs are JSON with the geometry inline. The templates in [assets/aap/bagel](./assets/aap/bagel) have an empty geometry; [bagel_fill.py](./assets/scripts/bagel_fill.py) inserts any XYZ file (or a frame of a trajectory) into a template:

```bash
bagel_fill.py 03_xms_sp_singlets.tpl.json ../../oqp/meci_rot/meci_rot.xyz > sp_meci_rot_S.json
bagel_fill.py -f 1 03_xms_sp_singlets.tpl.json trajectory.xyz > first_frame.json
```

</details>

<details>
<summary><strong>🧪 1. HF orbitals and the active space</strong></summary>

4a has 79 doubly occupied orbitals. The minimal active space that describes E/Z isomerisation of an azo group contains the two nitrogen lone pairs (n<sub>+</sub>, n<sub>−</sub>), π<sub>NN</sub> and π*<sub>NN</sub>: CAS(6,4) with `nclosed` = 79 − 3 = 76. In planar 4a these orbitals mix with the π system of the rings, so CAS(6,4) is a starting point; extensions to CAS(10,8) or CAS(14,12) add the highest π and lowest π* ring orbitals (cost grows quickly; check the natural occupations — orbitals with occupations close to 2.0 or 0.0 can be dropped).

1. Run [01_hf.tpl.json](./assets/aap/bagel/01_hf.tpl.json) at `S0_E_mrsf.xyz` and open `hf.molden` (MOLDEN, Jmol, Avogadro). BAGEL numbers orbitals from 1, as MOLDEN does.
2. Find n<sub>+</sub>, n<sub>−</sub>, π<sub>NN</sub> (occupied) and π*<sub>NN</sub> (virtual) and put their numbers into `"active"`. **The values in the templates (`[76, 78, 79, 80]`) are only an example — they must be replaced by the numbers you find.**
3. Run the SA3-CASSCF ([02_casscf_sa3.tpl.json](./assets/aap/bagel/02_casscf_sa3.tpl.json)), look at `casscf.molden` and the natural occupations in `casscf.log`, and confirm that the active orbitals are the intended ones. Use the CASSCF orbitals of the E minimum to check the active space at the Z minimum and at a twisted structure (the orbitals must stay the same type along the isomerisation).

```json
{
  "title" : "casscf",
  "nstate" : 3,
  "nspin" : 0,
  "nact" : 4,
  "nclosed" : 76,
  "active" : [ 76, 78, 79, 80 ],
  "natocc" : true,
  "maxiter" : 200,
  "maxiter_micro" : 200
}
```

</details>

<details>
<summary><strong>🧪 2. XMS-CASPT2 single points</strong></summary>

Singlets ([03_xms_sp_singlets.tpl.json](./assets/aap/bagel/03_xms_sp_singlets.tpl.json)): SA3-CASSCF (S0, S1, S2) followed by

```json
{
  "title" : "smith",
  "method" : "caspt2",
  "ms" : "true",
  "xms" : "true",
  "sssr" : "true",
  "shift" : 0.2,
  "frozen" : "true",
  "maxiter" : 200
}
```

Triplets ([04_xms_sp_triplets.tpl.json](./assets/aap/bagel/04_xms_sp_triplets.tpl.json)) are the same with `"nspin" : 2` in the CASSCF block (BAGEL uses 2S). Run both at every structure from the MRSF table: S0 (E, Z), S1, T1, all MECIs and MECPs, the S0 transition states. Report the `MS-CASPT2 energy : state n` values relative to E-S0 and the CI vectors (state character). At an MRSF MECI the XMS-CASPT2 gap will not be exactly zero; a gap of ≈0.1–0.2 eV means the MRSF intersection is close to the XMS-CASPT2 one, a much larger gap means the two methods disagree about that region.

Keep the same active space, basis, number of states and level shift for all structures of the energy diagram.

</details>

<details>
<summary><strong>🧪 2a. Model 4m</strong></summary>

Templates for the model are in [assets/aap/bagel/model](./assets/aap/bagel/model): 57 doubly occupied orbitals, CAS(6,4) with `"nclosed" : 54`; the example `"active" : [ 54, 56, 57, 58 ]` must again be replaced after inspecting the orbitals. First optimise the S0 minimum of `4mE_cut.xyz` with ORCA ([00_S0_4m_opt.inp](./assets/aap/orca/00_S0_4m_opt.inp)), then run the same sequence (HF → SA3-CASSCF → XMS-CASPT2 single points → optimisations of S0, S1 and the S1/S0 MECIs) starting from the MRSF structures of 4m.

</details>

<details>
<summary><strong>✨ 3. XMS-CASPT2 optimisations</strong></summary>

S1 minimum ([05_xms_opt_S1.tpl.json](./assets/aap/bagel/05_xms_opt_S1.tpl.json), `"target" : 1`) and the S1/S0 MECI ([06_xms_meci_S1S0.tpl.json](./assets/aap/bagel/06_xms_meci_S1S0.tpl.json), `"target" : 0, "target2" : 1, "opttype" : "meci"`) as in [BAGEL.MD](./BAGEL.MD), always starting from the MRSF structure and in Cartesian coordinates (`"internal" : false`). Estimate the cost first: time one XMS-CASPT2 gradient (single optimisation step) and multiply by ~30–60 steps. Optimisation history goes to `opt.log` and `opt_history.molden`; convert the final structure to XYZ and compare it with the MRSF one using `aap_geom.py`.

</details>
