# LUMIX · Through zero

[Open the offline replay](../../through-zero.html) · [Pulse Order](../pulse-order/README.md) · [Recorded results](results/)

After two different histories return the same reading, can the next command still distinguish them? The answer in this model depends on **what is measured and when**. The readings below come from a rotating 24-element chain at a 443 RPM reference. The label 0 rounds the difference between angles 23 and 24 to the nearest quarter turn, modulo four. It cannot describe all 24 angles and speeds.

## Three linked experiments

| Experiment | Observation | Limitation |
| --- | --- | --- |
| [Continuous histories](continuous/README.md) | Swapping the middle two of four command blocks can preserve or merge the motor responses left by earlier histories. | The full switch survived 82/128 tests with interval errors of up to 1 ms and 35/128 at 5 ms. |
| [Choice](choice/README.md) | At strength 1.528, phases 2 and 3 require opposite commands to reach 0 in one block. At 1.52925 a common command succeeds even while a different repeated command can stay at 2. | The search uses a fixed command alphabet. A four-block sequence also works from both at 1.528. |
| [Through zero](hold/README.md) | A single pause selects four operations on the two starting phases. The selected nominal timings composed correctly in all 128 runs. | The chain is still settling. An interval change of 1 ms within the second block can overwrite the distinction. |

## Try the timing test

The [replay](../../through-zero.html) has two rows, starting at phases 2 and 3. Every run gets three blocks of four pulses. During the pause after the first block, the final link in each run reads 0. The strengths are 1.534, 1.534 and 1.700. The last two blocks are each followed by 12 seconds of free running.

| First pause | Final phase from 2 | Final phase from 3 | At nominal timing |
|---:|---:|---:|---|
| 1,800 ms | 3 | 2 | Swap |
| 1,870 ms | 2 | 2 | Both 2 |
| 1,935 ms | 2 | 3 | Keep |
| 2,000 ms | 3 | 3 | Both 3 |

The [1 ms integration scan](results/bands.csv) and [0.25 ms integration scan](results/bands4.csv) agreed at 450 of 451 delays. The disagreement was at 2,090 ms. All four selected presets agreed down to 0.125 ms. Each of the [64 ordered triples](results/compose.csv) was tested from both starting phases with no reset. These are deterministic checks of selected conditions, with no claim of learning or hardware performance.

**Try to break it.** Select Keep. In the second block change the middle onset interval from 380 to 379 ms. Both runs reach 2. At 381 ms both reach 3. In the [full timing grid](results/stress.csv), only nine of 27 second-block variations preserved the pair. When only block 1 or only block 3 was perturbed, all 27 did.

**What survives after settling?** At 12 seconds the internal motor probe cannot resolve the pair. Relative to a shared external angle reference, the common command contributed about 8.918° to the difference in overall rotation. The [reference test](results/clock.csv) aligns the origins before applying the command. A uniform shift of every angle leaves the internal equations unchanged. The [state interventions](results/control.csv) and the external reference test therefore address different questions.

## Reproduce

From the root of the research repository, use Bash, Python 3, NumPy and GCC with C++17 and OpenMP. Each study uses the same [chain.cpp](../pulse-order/chain.cpp) as Pulse Order. The scripts use up to seven threads. The full replay may take several minutes.

```sh
bash experiments/through-zero/reproduce.sh
```

Pass one or more study names to run a subset. For example, to save the full set of generated CSVs for the delay study outside the repository, run

```sh
LUMIX_OUTPUT="$(mktemp -d)"
export LUMIX_OUTPUT
bash experiments/through-zero/reproduce.sh hold
echo "$LUMIX_OUTPUT"
```

Compilation, raw traces and study checks run in a temporary directory. The runner compares selected outputs with the checked-in records by trial key, independent of parallel row order. Discrete outcomes must match exactly. Continuous quantities use absolute tolerance 1e-6 and relative tolerance 1e-7. Near a switching boundary a small numerical change can shift an outcome. Report such differences with the compiler and step size.

The web page embeds recorded data for offline use. It does not integrate the model in the browser. After intentional updates to the saved scans, run `python3 tools/refresh_zero.py` from the repository root. Run `python3 tools/verify.py`, `node tools/verify_zero.cjs` and `node tools/verify_order.cjs` to check the portable pages, timing controls and original lab.
