# LUMIX · Through zero

Exploratory simulation, 16 December 2026. The central question was whether reaching the same phase zero removes the history that brought the chain there. The selected timing bands and logic operations were found during exploration. The test of the resulting three-operation sequences came afterwards.

## What remained

Two prepared histories gave the same rounded phase of the last link. While the chain was still settling, the delay before the next block selected all four possible output maps for a one-bit input. The states 2 and 3 represent the two values. The chain received identical input for both histories, with no history-dependent controller. The external programmer chooses the delay. This is a deterministic property of the modified model. It does not show learning or establish that a physical device would behave the same way.

| Free time after the first block | Input 2 ends at | Input 3 ends at | Operation |
|---|---:|---:|---|
| 1,800 ms | 3 | 2 | Invert |
| 1,870 ms | 2 | 2 | Set to 2 |
| 1,935 ms | 2 | 3 | Preserve |
| 2,000 ms | 3 | 3 | Set to 3 |

The two histories were each within 0.028° of local zero at these delays. The label zero is a rounded angle measurement. Other angles and velocities were still changing. The full chain never entered one identical state and then spontaneously split.

## Exact experiment

The unchanged [solver](https://github.com/S1MB4-CLFS/lumix-generativity/blob/331987fed52b087869e8c7b553f6dea743ca9b73/experiments/pulse-order/chain.cpp) has Git blob hash 538f8d55f684629fb97cdd4c21ca863c6725e11b. The last of 23 links is orientation-sensitive with alpha 0.22. The motor runs continuously at a reference of 443 rpm. Each phase is the relative angle of rotors 23 and 24 rounded to the nearest quarter turn, modulo four. F and R are four 200 ms brake commands with onset spacings of 210, 380, 780 ms and 780, 380, 210 ms respectively. A block lasts 1,570 ms. Specified pauses begin at the end of the last pulse.

1. Prepare the two chains from alignment by R or F at strength 1.700 followed by four common F blocks at 1.700. Allow 12 s free running after each. The final unwrapped lags are 94 and 95 quarter turns.
2. Apply R at 1.534 to each chain, then let each run freely for the selected delay. Record the rounded phase. Do not reset or round the simulated state.
3. Apply R at 1.534 again. Allow 12 s free running. The output pair now uses phases 0 and 1.
4. Apply the same R at 1.700 and wait 12 s. This translates 0 and 1 back to the usable input alphabet 2 and 3. The next operation starts here.

All three blocks are identical across the two histories within each test. Only the first pause changes across the four operations. In the composition test all 64 ordered triples were run from both inputs with no reset, for 128 trajectories. Every intermediate and final prediction agreed. At the very end an independent noiseless motor read, a 100 ms brake at strength 0.8 with a 2 s trace at 1 kHz, decoded all 128 final outputs by nearest template. No intermediate probe guided a choice. The preserve operation was also repeated ten times consecutively.

## Timing limits

Scanning 1,700–2,150 ms at 1 ms spacing found several intervals for the same operation. Reducing the integration step from 1 to 0.25 ms changed one of 451 outcomes at 2,090 ms. All four representative delays reproduced at integration steps of 1, 0.5, 0.25 and 0.125 ms. The boundaries are sampled estimates.

For each block in isolation, each of the three onset intervals was varied by −1, 0 or +1 ms in all 27 combinations, shared by both histories. Across all four operations every perturbation of block 1 alone or block 3 alone preserved the paired result. The middle block was sensitive. Preserve and invert each succeeded in only 9 of 27 combinations. In those two tests the middle spacing of block 2 selected the outcome even as the other spacings varied. At 379 ms both inputs ended at 2. At 380 ms the selected operation worked. At 381 ms both ended at 3. The first and third spacings remain nominal for the simple single-interval comparison. No random measurement noise or hardware tolerances are implied.

## What carries the distinction

Immediately before the second block, numerical interventions tested the roles of residual motion and displacement. Removing all speed errors alone preserved all four outcomes. Flattening all angle offsets to quarter-turn wells relative to the first rotor alone did too. Removing both together sent both preparations to phase 3 at all four delays. Setting the final link to its exact well also preserved all four operations. This implicates the remaining distributed motion and deformation. These state edits are diagnostic interventions, separate from the untouched runs.

At a full 12 s of settling after block 1, both histories reached a lag of 108 quarter turns. At strength 1.534, relative angles and speeds were indistinguishable at numerical precision, and a later motor probe had a peak separation below 0.000001 mN·m. The common angle offset of the whole chain between the two histories was about −11.159°. Before the action it was already about −20.077°. The move to zero itself therefore contributed about +8.918° to that difference. The solver uses only angle differences and speeds. A uniform rotation cannot change the later response to an identical command. A synchronized external reference is necessary to use this remaining global offset after settling.

For a separate reference-based test, subtract the angle of rotor 1 from every angle of its own chain immediately before the first R. This sets a common origin without changing internal dynamics. After 12 s, classify the co-rotating angle of rotor 1 above −392.4795° as input 2 and below it as input 3. The threshold is the midpoint of the nominal angle shifts. Choose R or F at 1.700 accordingly. The controller restored the starting phase in 162 of 162 deterministic cases across three strengths, 27 matched interval settings and both inputs. A fixed F always produced 3, a fixed R always produced 2. This separate experiment explicitly uses an outside reference and selects the final command. It is distinct from the four delay-selected operations.

## Reproduction and data guide

From the repository root, run `bash experiments/through-zero/reproduce.sh hold`. See the [study guide](../README.md) for dependencies, the [saved comparisons](../results/) and how to keep all generated CSV files. Rows may be emitted in different order. nh means Runge–Kutta substeps per millisecond. Phase pairs list the output from starting phase 2 first, then from 3. Residual is the largest of speed error in rad/s and link deviation from integer quarter turns after settling. It is a mixed-unit numerical check.

- design.txt gives the initial prediction. experiment.h and gate.h define the protocol. chain.cpp is the model.
- scout.csv, free.csv and early.csv are exploratory, including abbreviated settling screens. The conclusions use the full replays.
- bands.csv and bands4.csv contain the complete 1 and 0.25 ms integration scans. repeat.csv includes the ten-cycle check and a separate shorter protocol at 570 ms.
- control.csv lists intact and intentionally modified states. compose.csv records all composed trajectories. stress.csv includes every tested timing deviation.
- audit.csv, motor.csv and clock.csv record global rotation, motor traces and the external reference test. The audit also checks the phase shift by integrating the difference of drive torque signals. Values in degrees use the co-rotating frame. The 2 and 3 suffixes label the two histories.
