# LUMIX · Generativity

**[Open LUMIX · Spin and Pressure on GitHub Pages](https://s1mb4-clfs.github.io/lumix-generativity/)**

Press the left rim in **Front / back** and watch the dent appear on the right of the back view. Choose **Compare speeds** to give the 440 and 443 RPM drawings the same tap. Switch between **Live, 30, 60, and 120 Hz** to see how the sampling rate changes the motion.

Under **Exact speeds & frame controls**, enter up to **1,000,000 simulated RPM**, align the drawings, or step through the motion one frame at a time. The simulator opens without an account.

## [Pulse order · 24 rotors](https://s1mb4-clfs.github.io/lumix-generativity/pulse-order.html)

Play four equal 200 ms pulses forward and backward. At **1.70**, with start intervals of **210, 380 and 780 ms**, the marks on rotor 24 settle one quarter-turn apart relative to rotor 23. At **1.75** they finish together. Switch back to **1.70** and compare **Original link**, **Modified · weak probe** and **Modified · stronger probe** to see which differences reach the motor after 12 seconds of quiet.

This separate experiment uses a rotating chain. The Spin and Pressure projection above still uses the original 1, 2 and 14 drawings.

| Recorded test | Result in simulation |
| --- | --- |
| Original link, measured at the marked rotor | 19 vs 18 quarter-turns for all 3,993 forward/reverse pairs on the selected grid |
| Modified link, noisy motor readout, six orders | 672/768 correct on the AB adjacency task. Balanced accuracy was 90.625%, below the 95% target. |
| Forward/reverse subset of that same test | 255/256 correct |
| Original link or weak probe, same decoder | 50% balanced accuracy in either control |

[Read the method and limits](experiments/pulse-order/README.md) · [Fixed protocol](experiments/pulse-order/PROTOCOL.md) · [Grid](experiments/pulse-order/results/grid.csv) · [Decoder trials](experiments/pulse-order/results/trials.csv)

## [Through zero · 24 rotors](through-zero.html)

Two histories reach the same rounded reading on the final link. With the same three pulse blocks, changing only the pause can preserve the two starting phases, exchange them, or send both to phase 2 or both to phase 3. The display replays 451 measured delays in the simulation. Open **Through zero** from either lab, online or offline.

**Try the failure case.** At 1,935 ms, the original pair survives. Change the middle interval of the second block by just 1 ms in either direction and the pair merges. All 128 nominal three-operation runs matched their predictions. Only 9 of 27 timing variants in the second block kept the pair at that preset.

[Study guide and reproducibility](experiments/through-zero/README.md) · [Continuous histories](experiments/through-zero/continuous/README.md) · [Choice](experiments/through-zero/choice/README.md) · [Through zero](experiments/through-zero/hold/README.md)

## Where the model came from

Marek Paweł Bargiel began with a point. When he called it a *starting* point, the mark acquired a before and an after. His question for Generativity is what can survive that interval and change what comes next. This repository gives the question a drawing you can touch and a written record you can challenge.

## Run it offline

[Download the offline simulator (ZIP)](https://s1mb4-clfs.github.io/lumix-generativity/lumix-spin-and-pressure.zip), extract all three files together, and open **index.html** in a browser. Choose **Pulse order · 24 rotors** for the live chain or **Through zero** for the recorded delay scan. All three pages work offline. Anyone can use or pass on this copy.

Repository members can also [download the research edition](https://github.com/S1MB4-CLFS/lumix-generativity/archive/refs/heads/main.zip), which includes the named chain, evidence notes, and illustrated account.

1. Pause and select **1 pair**, **2 pairs**, then **14 pairs**. Each square touches its circle at all four corners. The outer rim stays the same size.
2. At fourteen pairs, hold **Left**. The front dents on the left and the back dents on the right. You are looking at the same event twice.
3. Hold **All sides**, then let go. Watch the rim and inner circle respond at different times. Change the speed, reverse the spin, or zoom in and try the same push again.

![Fourteen circle-and-square pairs sharing one center](figures/03-fourteen-pairs.svg)

## Read the work

| Start here | What it contains |
| --- | --- |
| [How we reached this](How_we_reached_this.pdf) | The illustrated, two-page account of “If you take care of you,” the three original figures, and the pressure experiment. |
| [From a point to LUMIX](docs/From-a-point-to-LUMIX.md) | The meaning of the glyphs in Marek’s vocabulary, the octahedral proposal, and the path from time and relation to a physical question. |
| [The named chain, 0–28](docs/Chain-0-to-28.md) | Every named position in the material and intelligence readings, the two clocks, and the distinction between a hinge in the numbering and an actual return. |
| [What the tests tell us](docs/Evidence-and-open-questions.md) | What the notebook trials found, what an imitator could copy, and what would count as evidence of inherited judgment. |
| [Offline controls and original images](docs/Offline-guide.md) | Phone and keyboard controls, the meaning of the readouts, and how to pass the projection to someone else. The original plates are in [figures](figures/). |

The work belongs to **Generativity**, the third part of the *Spine of Becoming*. The sequence runs Alignment → Communion → Generativity → Resonance. Marek originated the framework and directs its development. Simba helped document it and implement the projection. Historical review also involved Gemini. The original account covers the research through **5 December 2026**. The pulse-order experiment was added on **15 December 2026**. The three follow-up studies are dated **16 December 2026**.

To check an extracted copy with Python 3, run `python3 tools/verify.py` from the repository root. Run `node tools/verify_order.cjs` to exercise the order lab and its controls. Run `node tools/verify_zero.cjs` to check the delay controls against the simulation records. After editing the three research chapters in `docs/`, run `python3 tools/refresh_reader.py` with Pandoc installed to refresh their text in the live README. The browser application itself has no build step.
