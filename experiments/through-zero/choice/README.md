# LUMIX · The same destination from two histories

This computational experiment follows the continuous 24-rotor test. The directly testable question is whether learning which history occurred helps select an action that reaches a target phase. Here the target is 0 on the last link, measured in quarter turns modulo four. In the rotating frame, a return to phase 2 can include several complete turns. Each statement about a loop refers to this sampled orientation.

## Prediction and result

The predicted routes are in plan.txt. They were derived from the previous single-block maps. The new experiments test these predictions on continuous histories. All runs begin aligned. At strength 1.700 apply R or F followed by four identical F blocks in both histories. After those 16 common pulses the last link has accumulated 94 or 95 quarter turns, giving phases 2 and 3. From here the test varies the next commands. There are no resets between blocks.

| Brake strength | F from 2 | R from 2 | F from 3 | R from 3 |
|---|---:|---:|---:|---:|
| 1.52800 | 2 | 0 | 0 | 1 |
| 1.52925 | 2 | 0 | 0 | 0 |
| 1.53000 | 3 | 0 | 0 | 0 |

At 1.528, phase 1 can be reached in one block from phase 3 alone, and phase 2 from phase 2 alone. Both can reach 0 but require opposite choices. A motor measurement selected the successful single block for each. The read adds a pulse and two seconds of observation. Without measuring, three fixed four-block sequences land on 0 from either history, FFFR, RFFR and RRFR. No shorter common sequence works among these commands at this fixed strength, spacing and final observation time. This search does not address stopping at an earlier visit to 0 or changing the allowed controls.

The fine scan was exploratory. At 1.52925, R reaches 0 from both histories even as twelve F blocks keep returning to phase 2 when started there. All four integration steps replicate this example. At 1.530, twelve F blocks from 2 cycle through 3, 0, 1 and 2 three times. The first shared R success occurs at 1.52923 on both scanned grids. The first F departure from 2 occurs at 1.52930 or 1.52929 depending on integration step. These are sampled values, not exact physical constants.

## Sensitivity

Changing each of the three spacings by −1, 0 or +1 ms gives 27 combinations. The same timing offsets are applied to both histories during the test command. Preparations remain nominal. At 1.528, R from phase 2 and F from phase 3 work in all 27 cases. At 1.530 a common R succeeds in 18 of 27 pairs. At 1.532, 1.534 and 1.536 a common R succeeds in all 27 pairs at each setting. The interior point 1.52925 was tested at nominal timing only. The row counts describe a deterministic grid, not a success probability.

## Model and reproduction

F and R each contain four 200 ms brake pulses. F uses onset intervals of 210, 380 and 780 ms. R reverses them. Between blocks the motor continues to run for 12 seconds with the brake released. The existing phase-sensitive LUMIX model at 443 rpm uses alpha 0.22 on the last link. The solver is the unchanged chain.cpp from the prior LUMIX archive, Git blob 538f8d55f684629fb97cdd4c21ca863c6725e11b. The single-block read test applies a 100 ms pulse at strength 0.8 and records 2,000 motor torque samples at 1 kHz from probe onset. It selects the closer of two noiseless reference traces obtained from phases 2 and 3. No measurement noise is added. The no-read paths receive no probe. No claim is made about a physical device, human cognition or a general mechanism of understanding.

From the repository root, run `bash experiments/through-zero/reproduce.sh choice`. See the [study guide](../README.md) for dependencies, the [saved comparisons](../results/) and how to keep all generated CSV files. The CSV row order can vary with parallel execution. The column nh is RK4 steps per millisecond. Residuals are the maximum of speed error in rad/s and link offset from an integer quarter turn at settling checks. The path column lists successive settled phases. The lag columns retain full quarter-turn counts.

- routes.csv records all 30 fixed words through four blocks at 1.528, long repeats, the 1.530 controls and the motor-based decision. Negative template distances denote a skipped read.
- detail.csv covers the 201-setting scan, plus endpoint timing sensitivity at both 1 and 0.5 ms integration steps.
- window.csv contains the interior check at 1, 0.5, 0.25 and 0.125 ms integration steps and the wider R timing checks at 0.5 ms.
