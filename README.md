# LUMIX · Generativity

**[Open the live README and use the model](https://lumix-nested-spin-mpb.marovw.chatgpt.site)**

Choose **1 pair**, **2 pairs**, or **14 pairs**. Hold the left rim and watch the same dent appear on the right in the back view. You can change the spin, reverse it, zoom, and press several sides at once. The project notes and the 0–28 chain open below the controls on that same page.

### Compare two presses here on GitHub

Open either recording to see the fourteen-pair model at 70% pressure with rotation paused. Both use the same hold time. The percentages show how far the rim and inner ring move inward relative to their own resting radii.

<details open>
<summary>Hold the left side, then release</summary>

![Front and back views of one left-side press. The dent appears on opposite edges and the inner ring continues responding after release.](figures/readme-pressure-left.gif)

</details>

<details>
<summary>Hold all sides, then release</summary>

![Front and back views of pressure around the entire rim. The outer ring contracts first, the inner ring follows, and both return toward rest after release.](figures/readme-pressure-all.gif)

</details>

## Where the model came from

Marek Paweł Bargiel began with a point. When he called it a *starting* point, the mark acquired a before and an after. His question for Generativity is what can survive that interval and change what comes next. This repository gives the question a drawing you can touch and a written record you can challenge.

## Run it offline

[Download the repository as a ZIP](https://github.com/S1MB4-CLFS/lumix-generativity/archive/refs/heads/main.zip), extract it, and open **index.html** in a browser. The same interactive README works offline, including the three drawings, their origin, the named chain and the research notes. The hosted edition is owner-only. An extracted copy can be passed to someone who has no account.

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

The work belongs to **Generativity**, the third part of the *Spine of Becoming*. The sequence runs Alignment → Communion → Generativity → Resonance. Marek originated the framework and directs its development. Simba helped document it and implement the projection. Historical review also involved Gemini. This repository preserves the conversation and research as of **5 December 2026** through a curated account.

To check an extracted copy with Python 3, run `python3 tools/verify.py` from the repository root. After editing the three research chapters in `docs/`, run `python3 tools/refresh_reader.py` with Pandoc installed to refresh their text in the live README. The browser application itself has no build step.
