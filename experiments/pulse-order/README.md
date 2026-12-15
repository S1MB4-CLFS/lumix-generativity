# LUMIX • Can the mark distinguish a command from its reverse?

Open [Pulse order](../../pulse-order.html) in a browser from the extracted repository. For the web version, use [GitHub Pages](https://s1mb4-clfs.github.io/lumix-generativity/pulse-order.html). Select 1.70, 210 · 380 · 780 ms and Original link. Compare the marks. Change to 1.75 for a failure. At 1.70 switch between modified weak and stronger probes to expose the distinction between a marked position and a signal at the far motor.

## What was found in the original model

Four 200 ms pulses start at 0, 210, 590 and 1370 ms. The reversed starts are 0, 780, 1160 and 1370 ms. Both finish at 1570 ms. Rising or falling intervals distinguish these two commands. There is one bit to be recovered under the promise that one of these two was used. Every run begins with the same known alignment and speed. Separate runs are reset. No claim about repeated writing from unknown starting states follows.

Since the second brake command is the exact time reverse of the first, its Fourier transform is the complex conjugate of the first times a unit phase factor. The commands have equal magnitude at every frequency. This applies to the commanded coefficient. Actual brake torque and work depend on speed. The directional behavior is compatible with ordinary dissipative dynamics.

At 443 RPM, c = 4, P = 1 and brake strength 1.70, the final link settles at 19 versus 18 accumulated quarter-turns. A mark on 24 relative to 23 shows 270° vs 180° of lag modulo 360°. A plain unmarked square cannot show this distinction. An ordinary motor probe after settling is blind to integer quarter-turns because the spring torque depends on sin(4d). The original chain already contains the order dependence. The proposed readout below adds a different capability.

The original-link grid has 11³ choices of start intervals (205–215, 375–385, 775–785 ms at integer steps) at three fixed gains (1.683, 1.700, 1.717). All 3,993 paired trials gave 19 vs 18. This is exhaustive on that discrete grid, not a guarantee between points. First-stage screening and protocol selection preceded this local grid. A 0.25 ms check of 161 pairs agreed with the 1 ms runs. See [paired grid results](results/grid.csv).

At the central spacings the original three strengths 0.7, 1.4, 2.8 gave 0 vs 0, 7 vs 7, 24 vs 24. At 1.75 both gave 19. The closest failures sampled in the strength sweep around 1.70 were 1.649 and 1.746. Changing speed alone to 437 or 449 RPM also broke the central result. See generated/limits.csv after reproduction. This is a deliberately chosen operating range. A separate exploratory screen of 1,200 other triplets at 1.40 found 526 different final orientations under reversal. None of those kept the exact same two winding counts at both 1.386 and 1.414. The screen filters survivors at each round. See generated/middle_scan.csv.

### A stopping rule before all visible motion ends

With the brake off, measure energy in the rotating frame. Write v for speed relative to the setpoint, d for adjacent angle difference, I = 0.001, K = 400. For the original model at P = 1,

    E = I Σ v²/2 + IK Σ (1 − cos(4d))/4
    dE/dt = −I (40 v₁² + 4 Σ (vᵢ − vᵢ₊₁)²) ≤ 0.

Crossing an adjacent spring maximum requires at least IK/2 = 0.20 J in that frame. Once total E is below this, no link can leave its current well during unforced relaxation. This is sufficient, not necessary. In the grid, the first 10 ms sample below a conservative 0.19 J occurred by 620 ms after the final release in every run. The nearest integer already matched the 4 s value. The proof concerns the equations. Crossing times are numerical estimates. The criterion uses full state and ceases to apply during externally driven probing.

## Proposed fixed readout

Only the final spring changes, before writing and throughout the trial. The term is a design choice. The 24-rotor model uses no biological calibration. Let u = (1 − cos(4d))/2 and x = π(u − 0.02)/0.33. With C = 16/(3√3), define h(u) as 0.33 C sin⁴(x)/(4π) for 0.02 < u < 0.35 and zero elsewhere. Replace the last link potential by

    V(d) = IK [ u + α h(u) cos(d − π/6) ] / 2,    α = 0.22.

The correction function in chain.cpp adds its derivative correction to the original torque. No code reads a stored label to change the spring. At equilibrium and near the barriers the modification vanishes exactly. Small enough motions have the same response law in every well, including the same linear stiffness. The extra term can distinguish orientations during larger excursions. Its derivative cannot introduce extra extrema in the active band. There |sin(4d)| ≥ 0.28, |h′| ≤ 1 and |h| ≤ 0.081, so the relative torque correction is bounded by 0.22(1 + 0.081/0.56) < 0.253.

After 12 s of quiet, probe rotor 24 for 100 ms. At nominal conditions the difference between motor traces is below 0.000001 mN·m for both the original spring with a 0.8 probe and the modified link with a 0.2 probe. With the modified spring and a 0.8 probe, the peak difference is 2.61634 mN·m. These numbers agree with a separate implementation using 23 angle differences and 24 speed errors with adaptive DOP853, in audit.py. The deterministic lab uses 0.5 ms RK4 and displays the peak difference. The trial classifier below uses a complete noisy trace.

## What the broader prediction got wrong

The exploratory screen considered 20 gap triplets, 76 brake strengths and six orders using a short relaxation. The locally recorded [protocol](PROTOCOL.md) fixed the subsequent prediction, controls and 95% target before running the random trials. This was internal, without external preregistration. The nominal triplet had an interesting pattern. Orders ABC and CAB had quadrant 3. All four others had quadrant 2. The test predicted whether the shortest gap directly preceded the medium gap.

128 random sets × six orders gave 768 simulations with a common ±1% write strength variation and ±5 ms interval variation per set. There were 118 unique gap triplets. A fixed nearest-template decoder saw only 2 s of motor torque sampled at 1 kHz, with independent Gaussian measurement noise of standard deviation 1 mN·m per sample. All other parameters stayed fixed. Both phases of each modified trial used the same time-independent final spring.

| Order | Correct out of 128 |
|---|---:|
| ABC | 128 |
| ACB | 84 |
| BAC | 108 |
| BCA | 97 |
| CAB | 128 |
| CBA | 127 |

The [trial records](results/trials.csv) include the labels, measured quadrants and predictions from all three conditions. The fixed decoder got 672/768 overall and 90.625% balanced accuracy. Only 53/128 sets got all six orders right. The primary target failed. The forward/reverse subset, specified as a secondary comparison, yielded 255/256. No read changed the final quadrant in these 768 cases. The failed CBA input at 785, 375, 215 ms and 1.7164360328640103 went to quadrant 3. The failure already existed before decoding. Two of the other order groups sometimes went to quadrant 1 outside the assumed two templates. The original and weak-probe controls each returned 50% balanced accuracy with the same decoder. These are simulated outcomes with assumed sensor noise. No physical sensitivity or superiority to an electronic timer has been demonstrated.

## Prior art and status

Mechanical sequence recognition and mechanical readout have precedents. The specific link function and local timing protocol here are engineering proposals for LUMIX. Priority is unverified.

- L. J. Kwakernaak and M. van Hecke, [Counting and Sequential Information Processing in Mechanical Metamaterials](https://doi.org/10.1103/PhysRevLett.130.268204), Physical Review Letters (2023). Their devices respond to drive magnitude sequences.
- A. Watkins et al., [Wave-based reading of mechanical memory in multistable mass-in-mass metamaterials](https://arxiv.org/abs/2609.07889), preprint (2026). Boundary excitation and state-dependent stiffness enable readout.

## Reproduction

The original LUMIX research kit supplied the rotating-frame solver (source chain.cpp SHA-256 `15b427f9e116a443d0f10c4473809786bfc6146b05751cb764260ff5ac30278b`). The solver in this folder shares the same RK4 steps between the two variants. Setting α to zero disables the extra spring term. The stopping threshold tracks the stiffness scale P during the exploratory sweep, at 95% of the actual barrier. The main grid uses P = 1 throughout.

From the repository root on Linux with Python 3.11+, NumPy, SciPy, g++ with OpenMP and Node.js, run

```sh
node tools/verify_order.cjs
cd experiments/pulse-order
python3 reproduce.py
python3 audit.py
```

The first script tests the actual browser code against presets and probe controls in a simulated DOM. The Python runs rebuild the full grid, screen, seeded trials, control traces and finer-step comparisons in the ignored `generated/` directory. The audit compares the two committed CSV files to newly computed values, independently classifies the saved motor traces, and checks the central setting with an adaptive solver. Only `python3 audit.py --write` replaces the tracked summaries.

- In `results/grid.csv`, the intervals are start-to-start. The columns ending in q record the nearest quarter-turn after 4 s. Bound times are in milliseconds after release. The generated fullgrid and gridcheck tables include energies and unrounded angles.
- In `results/trials.csv`, each row records the input, the target for immediate AB adjacency, the modified link’s settled quadrant, and the three binary predictions. Balanced accuracy averages the positive and negative class accuracies. The generated main, refinement, original and weak tables include signed decoder scores. The clean traces in `generated/motor.npz` follow main row order.
- The fixed decoder for the negative controls uses the same two templates as the strong modified probe. It predicts the positive class on every control trial. The 50% balanced score alone cannot establish that all other decoders would fail. The symmetry of the original link separately explains the equal responses at rest.
