## 🚀 Turbomole: RI-ADC(2) check of the 4a excited states

[← back to the AAP overview](./AAP.MD)

ADC(2) is a wavefunction method that is cheap enough for full optimisations of 4a and is independent of the choice of functional. It describes the nπ* and ππ* states and the S2/S1 and S1/T crossings well, but **not the S1/S0 intersection**: the ground state is MP2, so near the seam the S1–S0 gap and the topology are unreliable. The general Turbomole workflow (`x2t`, `define` scripts, `ricc2`, `jobex`, CIOpt) is described in [TURBO.MD](./TURBO.MD); here are the inputs for 4a.

<details>
<summary><strong>⚙️ Running Turbomole through qjob</strong></summary>

Turbomole runs in the current directory (one calculation per directory); the options after the program name are passed to the program:

```bash
Turbomole --local x2t S0_E.xyz > coord     # preparation, no Slurm
Turbomole --local define < s0_mp2_svp.def
Turbomole -c 16 -m 64 -t 120 jobex -level cc2 -c 300
Turbomole -c 16 -m 64 -t 24 --init ricc2   # --init: run dscf/ridft first
Turbomole --env                            # shows the module and environment commands
```

The output goes to `<dir>_<program>.log`. The default module is `turbomole` (check `module avail -i turbomole`; choose another version with `-v`). `--local` is fine for `x2t` and `define`; anything heavier goes to the queue.

</details>

<details>
<summary><strong>🧪 1. Ground state (MP2) and vertical excitations (ADC(2))</strong></summary>

The define scripts are in [assets/aap/turbomole](./assets/aap/turbomole). They use frozen core, RI with the matching `cbas`, and the def2-SVP basis for optimisations; the blank lines matter.

```bash
mkdir -p ~/PD/AAP/4a/tm/S0_mp2 && cd ~/PD/AAP/4a/tm/S0_mp2
Turbomole --local x2t ../../geom/S0_E.xyz > coord
Turbomole --local define < s0_mp2_svp.def
Turbomole -c 16 -m 64 -t 72 jobex -level cc2 -c 300
```

Vertical excitations at the MP2 minimum with def2-TZVP ([vee_adc2_tzvp.def](./assets/aap/turbomole/vee_adc2_tzvp.def): 6 singlets, 4 triplets, oscillator strengths and excited-state properties):

```bash
mkdir ../vee_adc2 && cd ../vee_adc2
cp ../S0_mp2/coord .
Turbomole --local define < vee_adc2_tzvp.def
Turbomole -c 16 -m 64 -t 24 --init ricc2
```

In `vee_adc2_ricc2.log` look at the excitation energy table, the dominant single excitations (n→π*, π→π*) and the `%(T1)` / `||T2||` diagnostics — a large doubles contribution signals a state ADC(2) cannot describe well. For a comparison with MRSF and TDDFT at a common geometry, repeat the vertical excitations at the ORCA S0 minimum as well.

</details>

<details>
<summary><strong>🧪 2. S1 and T1 minima</strong></summary>

S1 ([s1_adc2_svp.def](./assets/aap/turbomole/s1_adc2_svp.def), `geoopt adc(2) (a 1)`):
```bash
mkdir -p ~/PD/AAP/4a/tm/S1_adc2 && cd ~/PD/AAP/4a/tm/S1_adc2
Turbomole --local x2t ../../oqp/S1/S1_opt.xyz > coord      # start from the MRSF S1 minimum
Turbomole --local define < s1_adc2_svp.def
Turbomole -c 16 -m 64 -t 120 jobex -level cc2 -c 300
```
T1 ([t1_adc2_svp.def](./assets/aap/turbomole/t1_adc2_svp.def), `geoopt adc(2) (a{3} 1)`) from the MRSF T1 minimum, in the same way.

Converged runs leave `GEO_OPT_CONVERGED`; `t2x > opt.xyz` gives the trajectory for `aap_geom.py`. Watch the S1–S0 gap printed in each cycle: when it drops below ≈0.3 eV ADC(2) has entered the region it cannot describe, and the optimisation should be stopped there (report the structure as "ADC(2) reaches the S1/S0 seam region", not as a minimum).

</details>

<details>
<summary><strong>🧪 2a. Model 4m</strong></summary>

For the model 4m (4a without the acrylohydroxamic group) repeat steps 1–2 and the S2/S1 search with the same define scripts, starting from the MRSF structures of 4m. Together with the MRSF and XMS-CASPT2 optimisations of 4m this gives a benchmark in which every method is evaluated on its own geometries.

</details>

<details>
<summary><strong>✨ 3. Crossings with CIOpt</strong></summary>

Turbomole has no built-in intersection optimiser; use CIOpt with the penalty-function method, exactly as described in [TURBO.MD](./TURBO.MD) ("Location of uracil MECPs using ADC(2) method"):

```bash
xyz2ciopt.py -a start.xyz       # creates Control.dat, templates and adcmp2.sh
```

For 4a edit the `define` blocks in `adcmp2.sh`: basis def2-SVP, `memory 8000`, `nexc` large enough to contain both states. Useful ADC(2) crossings:

| Crossing | Upper / lower state | Reliability |
|---|---|---|
| S2/S1 (ππ*/nπ*) | ADC(2) S2 / ADC(2) S1 | good |
| S1/T2, S1/T1 | ADC(2) singlet / ADC(2) triplet (edit the templates to read the triplet energy and gradient) | good |
| S1/S0 | ADC(2) S1 / MP2 S0 | qualitative only |

</details>
