# LUMIX | Which rhythm keeps the past readable?

16 December 2026 · Exploratory simulation of the 24-rotor model · No apparatus or biological measurements

Two histories produced different responses to a later motor test. A subsequent 16-pulse sequence preserved that distinction. Swapping the middle two blocks of that sequence brought the histories to the same final-link orientation and removed the detectable motor difference. The result depends on the operating point and on the time available to settle.

[Recorded phase pairs and motor comparisons](../results/paired.csv)

## What changed in the experiment

The chain runs at 443 rpm. Each history starts from one of the four settled orientations of the last link. Its full angles and velocities continue from one block to the next. No rounding, phase resets or reinitialization occur between blocks. Each test is a separate deterministic replay or a copy of the same state for comparison.

The solver is the existing [pulse-order model](https://github.com/S1MB4-CLFS/lumix-generativity/blob/331987fed52b087869e8c7b553f6dea743ca9b73/experiments/pulse-order/chain.cpp), Git blob 538f8d55f684629fb97cdd4c21ca863c6725e11b. The previously introduced orientation-sensitive term operates on link 23–24 throughout each modified run, with alpha = 0.22. Its coefficient is zero in the original-chain control. The term makes the four orientations mechanically distinguishable during sufficient displacement. The particular switching sequence emerged from searching the model. No rule in the integrator names either sequence.

## Exact protocol

- Each block contains four identical 200 ms brake commands. F has onset spacings 210, 380, 780 ms. R reverses them. The last pulse ends at 1,570 ms. Each block is followed by 12 seconds of free running.
- A = FRFRRFFR and B = FRRFFRFR. Both contain four F and four R blocks, 32 pulses, the same initial FR and final FR. Excluding the final quiet period, one entire brake command waveform is the time reverse of the other. Their Fourier magnitudes agree by construction. The code verifies reversal sample by sample. Equal command waveforms up to reversal do not guarantee equal mechanical work because braking depends on speed.
- Brake strength is 1.528 in model units. Each final read uses a 100 ms brake of strength 0.8 on the far end. Drive torque at rotor 1 is sampled at 1 kHz for 2 seconds starting at read onset. The peak gap is the maximum absolute difference between the two motor traces, with units mN·m. Allow 10 seconds more to check that the probe alone leaves the settled orientation intact. Intermediate comparisons use separate runs or copies and never insert a probe unless specified.
- Phase is the nearest quarter turn of the 23–24 angle difference, modulo four. The settling check is the maximum of absolute speed error in rad/s and distance from an integer quarter turn over all links. The check is below 1e-6 for all main comparisons after 12 seconds of free running. It is a numerical diagnostic with mixed units.
- The test concerns information recoverable by the specified motor measurement. A merge may retain different whole-turn counts in the unwrapped log. It does not demonstrate the loss of every record in the system.

## Why the swap works

At 1.528 the transition maps from the strength screen are as follows. The continuous replays independently check the paths used in the result.

| Settled phase | After F | After R |
|---|---|---|
| 0 | 1 | 1 |
| 1 | 2 | 2 |
| 2 | 2 | 0 |
| 3 | 0 | 1 |

A finishes at 0 and B at 2 from any of the four starts tested. The first common F brings the pair to 1 and 2. At that point F sends both to 2. R sends one to 2 and the other to 0. This one transition explains the fork. The following block balances the command counts, and both branches end with R.

| Follow-up after A and B | Final pair | Peak motor gap at 0.5 ms integration |
|---|---|---|
| No further writes | 0, 2 | 7.312685 mN·m |
| FRFR | 0, 2 | 7.312685 mN·m |
| FFRR | 1, 1 | below 0.000001 mN·m |
| FRFR ten times | 0, 2 | 7.312685 mN·m |
| FFRR once, then FRFR nine times | 2, 2 | below 0.000001 mN·m |

The two long branches end with the same 144 pulses. With 160 additional pulses the peak separation occurs 733 ms after read onset in the retained pair. At 1.700, both histories return to their shared starting phase. At 1.528 with alpha = 0, no motor difference is resolved. At 1.528 with alpha = 0.22 a weaker 0.2 read fails to resolve the distinct 0 and 2 orientations. The 1.589 rows are a separate six-block comparison.

## A weak probe can change what happens next

At the end of A and B, apply a 100 ms probe or spend the same time free running. Then wait the indicated time after probe release and run FRFR. Finally compare using the standard 0.8 read. At the tested 900, 950 and 1,000 ms delays, the unprobed phase paths are 1220 and 2012. With a 0.2 or 0.8 early probe the paths become 1220 and 3120. The nearest phases before FRFR remain 0 and 2 in both cases. Residual motion matters to the next transition. At 1,900 ms the original pair of paths returns in all tested cases. These are sampled delays, not a universal safe interval. Each result was checked at all four starts with 1, 0.5 and 0.25 ms integration steps. A passive observation of the numerical state exerts no force. The intervention here is a physical input in the model.

## How fragile is it?

The candidate was selected after exploring 601 brake strengths from 0.900 to 2.100 at spacing 0.002. The screen used 2.5 seconds of free running as a shortcut. All reported continuous replays use 12 seconds. A separate sensitivity test perturbs each onset interval by an integer drawn uniformly within the indicated bounds. The second history is the exact time reverse of the perturbed first history. Within a trial the tails use the same four perturbed blocks, swapping only the middle two. Trials balance the four starting phases. Distinct means peak gap above 1 mN·m. Merged means below 1e-6 mN·m. All recorded comparisons fall in one of these two ranges. There is no injected detector noise.

| Interval errors | Pairs tested | Distinct after histories | Also distinct after FRFR | Full switch including a merge after FFRR |
|---|---:|---:|---:|---:|
| Up to 1 ms | 128 | 111 | 94 | 82 |
| Up to 5 ms | 128 | 100 | 68 | 35 |

The full switch column measures distinguishability, allowing the actual output phases to change. The perturbation test covers the initial 16-pulse fork. The 160-pulse follow-up used nominal timing only. A separate fixed-offset test reused one set of interval offsets across all blocks. It gave 41/48 at 1 ms and 19/48 at 5 ms. Varying strength alone by up to 0.1% or 1% gave 45/48 and 14/48. These are descriptive results for these samples. The operating point is sensitive, and the search does not establish novelty outside this model.

## Verification

From the repository root, run `bash experiments/through-zero/reproduce.sh continuous`. See the [study guide](../README.md) for dependencies, the [saved comparisons](../results/) and how to keep all generated CSV files.

- The solver uses fourth-order Runge–Kutta. nh = 1, 2 and 4 means 1, 0.5 and 0.25 ms respectively. For the independent timing errors, nh = 1 and 2 yielded identical final outcome counts. One perturbed history, trial 195, differed in intermediate phases across refinements and converged to the same recorded endpoint. Libraries and machine precision can affect near-threshold cases.
- nominal, tails and stress each have a CSV with one row per replay and a binary array of drive torque in the same order, 2,000 consecutive native little-endian float64 samples per row. The path field records phases after each block. A dash in the word column denotes a reference read from a prepared phase. paired.csv lists the comparative metrics. motor.csv contains directly readable traces for the main comparison at start 0 and nh = 2.
- sweep.csv holds the initial search. The i*.csv files contain exploratory probe-delay scans using short settling. The 12-second checks are in disturb.csv. jitter1.csv and jitter2.csv contain every randomized timing trial, including failures. robustness.csv summarizes results. The short-screen results alone should not be used as evidence of settling.
