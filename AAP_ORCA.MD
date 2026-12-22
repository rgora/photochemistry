## 🚀 ORCA: S0 minima, spectra, solvent and spin–orbit coupling for 4a

[← back to the AAP overview](./AAP.MD)

ORCA (6.1 on WCSS, `module load ORCA`) is used for the closed-shell ground state, the Franck–Condon region, solvent effects and spin–orbit coupling. TDDFT excited-state optimisations are done as a cross-check of MRSF. The general ORCA workflow (optimisation, TDDFT, NTOs, vibronic spectra) is described in [ORCA.MD](./ORCA.MD); here we only list what is specific to 4a.

<details>
<summary><strong>⚙️ Running ORCA through qjob</strong></summary>

```bash
cd ~/PD/AAP/4a/orca/S0_E
cp ~/PD/AAP/4a/geom/4aE.xyz .
Orca -c 16 -m 64 -t 72 00_S0_E_reopt.inp
```

- `Orca` runs the job in TMPDIR and copies `.gbw .xyz .hess .oin .mp2nat .loc` files from the input directory there (so `xyzfile` and restart files are found).
- With the default `--pal sync`, `%pal nprocs` in the job copy of the input is set to the requested cores (no need to edit it); a warning is printed when `%maxcore` × cores exceeds 90% of `-m`.
- The output is `<input>-<jobid>.log` in the input directory; `.gbw`, `*.hess`, `*.xyz`, `*.txt`, spectra and NTO files are copied back.
- Several inputs → several jobs: `Orca -c 16 -m 64 a.inp b.inp c.inp`.
- `Orca --debug job.inp` prints the job script without submitting.

</details>

<details>
<summary><strong>🧪 1. S0 minima of E and Z</strong></summary>

The E structure `4aE.xyz` (conformer E2, the lowest E conformer found so far) has one small imaginary frequency (≈ −40 cm⁻¹). Displace the geometry along this mode (e.g. ±0.1 of the normal-mode vector, `~rgora/bin/displace_orca_hess.py -h`) and re-optimise with tighter criteria — [00_S0_E_reopt.inp](./assets/aap/orca/00_S0_E_reopt.inp):

```
! PBE0 D4 def2-TZVP RIJCOSX def2/J DefGrid3 TightSCF TightOpt Freq
%maxcore 3000
%geom
  MaxIter 300
end
* xyzfile 0 1 4aE.xyz
```

Repeat for `4aZ.xyz` and keep the final structures as `S0_E.xyz` and `S0_Z.xyz`. Check: `THE OPTIMIZATION HAS CONVERGED`, no imaginary frequencies, and that E and Z are in the same conformer family of the hydroxamic acid group (E2 ↔ Z2). The conformational space (hydroxamic acid *cis/trans*, OH orientation, *s-cis/s-trans* acrylamide, ring orientation) should be screened once with CREST/GOAT before 4b and 4c, where the benzyl/naphthyl groups add many more conformers.

Optionally repeat with `CPCM(DMSO)` (the experimental solvent) and `CPCM(Water)`.

</details>

<details>
<summary><strong>🧪 2. Vertical excitations, NTOs and SOC</strong></summary>

[01_vee_tda.inp](./assets/aap/orca/01_vee_tda.inp):
```
! PBE0 D4 def2-TZVP RIJCOSX def2/J DefGrid3 TightSCF
%maxcore 3000
%tddft
  TDA       true
  NRoots    10
  Triplets  true
  DoSOC     true
  DoNTO     true
end
* xyzfile 0 1 S0_E.xyz
```

Run it for E and Z, in vacuum and with `CPCM(DMSO)`, and with a range-separated functional (CAM-B3LYP or ωB97X-D3) besides PBE0. In the output:
- the absorption spectrum table (energies, f) and the leading orbital excitations — at E the nπ* S1 is almost dark and the ππ* S2 is the intense UVA band; at Z the nπ* gains intensity;
- the NTO files `*.nto` for S1 and S2 (open in Avogadro/Chemcraft or convert with `orca_plot`);
- the SOC section: ⟨S<sub>n</sub>|H<sub>SO</sub>|T<sub>m</sub>⟩ in cm⁻¹. Small SOC (a few cm⁻¹) between ¹nπ* and ³nπ* and larger SOC between ¹nπ* and ³ππ* (El-Sayed) is the expected pattern.

Vibronically resolved spectra (`ESD(ABS)`) as in [ORCA.MD](./ORCA.MD) were already computed for 4a; they are useful for the comparison with the experimental band shapes.

</details>

<details>
<summary><strong>🧪 3. TDDFT excited-state minima</strong></summary>

S1 ([02_S1_opt.inp](./assets/aap/orca/02_S1_opt.inp)):
```
%tddft
  TDA         true
  NRoots      5
  IRoot       1
  FollowIRoot true
end
```
In ORCA `IRoot 1` is S1 (the ground state is not a root). Follow the NTO character along the optimisation; if the S1–S0 gap becomes small (below ≈0.5 eV) the TDDFT result is no longer meaningful — this region belongs to MRSF.

T1 ([03_T1_opt.inp](./assets/aap/orca/03_T1_opt.inp)): an unrestricted ground-state triplet (`UKS`, multiplicity 3) from `4a_rot_guess.xyz`, with frequencies. Check ⟨S²⟩ (≈2.0).

</details>

<details>
<summary><strong>✨ 4. S1/S0 MECI with spin-flip TDA (cross-check)</strong></summary>

ORCA can optimise conical intersections with `CI-OPT`. For S1/S0 this must be done with spin-flip TDA from a triplet reference (multiplicity 3); in the SF manifold root 1 ≈ S0 and root 2 ≈ S1 — [04_ciopt_S1S0_sf.inp](./assets/aap/orca/04_ciopt_S1S0_sf.inp):

```
! LibXC(BHANDHLYP) def2-SVP RIJCOSX def2/J TightSCF CI-OPT
%tddft
  SF      true
  NRoots  5
  IRoot   2
  JRoot   1
end
%conical
  ETol 1e-4
end
* xyzfile 0 3 4a_rot_guess.xyz
```

The functional must be the LibXC version `LibXC(BHANDHLYP)`: SF-TDA gradients need the third derivative of the functional, and with the native `BHANDHLYP` ORCA stops at the input check ("Third functional derivative of a B88 exchange-containing functional requested … Please, use the LibXC version"). Test the input with a short run (`%geom MaxIter 2 end`) before submitting the full optimisation.

Check ⟨S²⟩ of both roots at the end: SF-TDA states are often spin-contaminated, which is the main reason to prefer MRSF. Compare the final structure with the MRSF MECI (`aap_geom.py`, RMSD).

</details>

<details>
<summary><strong>🔀 5. SOC at critical points</strong></summary>

At each structure relevant for ISC — MRSF S1 minimum, S1/T1 MECP, T1 minimum, S0/T1 MECP — run [05_soc_sp.inp](./assets/aap/orca/05_soc_sp.inp) (TDA, singlets + triplets, `DoSOC true`). Report the SOC matrix elements between the states that cross (root-mean-square over the triplet components, as printed by ORCA). Keep in mind that near an S1/S0 or S0/T1 crossing the TDDFT description of S0 degrades; if the MRSF and TDA state orderings differ at a structure, report it rather than mixing states.

With S1 and T1 minima and Hessians available, ORCA's `ESD(ISC)` module can estimate ISC rates (see the ORCA manual, section on ESD); this is a later step.

</details>
