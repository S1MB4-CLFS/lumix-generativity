# LUMIX · Spin and pressure

A Generativity projection by Marek Paweł Bargiel, developed with Simba. 5 December 2026.

## Open it

Extract all three HTML files to the same folder and open **index.html** in a browser. On Android, extract it in Files or My Files, then open the extracted page with a browser. A messaging app or file preview may show only a still. The simulation runs locally, including in airplane mode. It uses no account, internet connection, device permissions, or installation.

**index.html** contains the three original drawings, the working simulation, and Marek’s explanation. The public offline ZIP also contains **pulse-order.html**, a separate 24-rotor experiment. **through-zero.html** replays recorded runs of that model. The data and controls are embedded in the page. The research repository also includes the illustrated PDF, separate figures, and the full research chapters.

## See what Marek means

The page opens on the fourteen-pair figure. Pause, select **1 pair**, then **2 pairs**, then **14 pairs**. Watch the four corners touch each circle. The outer rim occupies the same space while the construction goes deeper.

At fourteen pairs, hold **Left**. The dent is on the left in the front view and on the right in the back view. Read **Rim**, then **Inner ring**. Release and watch the figure recover. Hold **All sides** to send pressure inward from the whole rim.

Tap or hold either rim, or use two fingers for different sides at once. A center tap presses all sides. On a keyboard, focus a pressure button and hold Space or Enter. **Pressure** sets the strength. **Play/Pause** and **Reverse** control rotation, and the **−/+** buttons beside them change the zoom. Rotation can stay paused while pressure travels. If your device requests reduced motion, the simulation starts paused.

Choose **Compare speeds** for two front views. A starts at 440 RPM and B at 443 RPM. Both receive the same pressure at the same time. Choose **Live**, **30 Hz**, **60 Hz**, or **120 Hz** above the sliders. These are sampling rates. The screen’s own refresh rate determines how many distinct samples you can see.

Open **Exact speeds & frame controls** to set A or B up to **1,000,000 simulated RPM**. Pause, choose **Align phases**, then **Step 1 frame** to compare the drawings at the same instant. **Show phase marker** helps you follow one corner through a full turn. To compare identical runs, let the rings settle, enter the same RPM on both sides, and align them before applying pressure.

Changing the pair count returns the figure to its resting shape, upright at 1× zoom. Direction, speed, strength, and play/pause are retained. At one pair there is only one drawn circle, so the separate inner-ring reading shows a dash.

## Pulse order · 24 rotors

Select **Pulse order · 24 rotors** at the top of the page. Each run sends four 200 ms pulses to rotor 24, then waits 12 seconds after the last release. Forward and Reverse show the same command played in opposite directions.

1. Keep the default **1.70** strength and **210 · 380 · 780** start intervals. The marked corners end one quarter-turn apart. The original spring gives the same motor response to a later probe.
2. Choose **Modified · weak probe**, then **Modified · stronger probe**. The stronger probe makes the difference visible at rotor 1. The modification stays in place from the start of each run.
3. Return to **Original link** and select **1.75**. Both marks now finish together. The presets are dimensionless brake strengths.
4. **Recorded tests** shows results from the fixed study. Adjusting the controls only reruns the two live simulations. **Spin and pressure** returns to the original drawings.

## Through zero · 24 rotors

Open **Through zero** from either lab. Read each row from left to right. Phases 2 and 3 are the two starting positions. Both indicators round to 0 at the end of the first pause. Compare their final positions.

- Move the pause slider in 1 ms steps to examine all 451 recorded delays. The colored strip marks ranges of identical outcomes.
- Use a preset to select a tested pause. At **Keep**, change the middle interval of block 2 from 380 ms to 379 or 381 ms. The end positions merge. Away from the four presets, only the nominal timing was tested.
- The inset shows the largest angular deviation from the local zero. Rounding an angle to zero can hide motion elsewhere in the chain.

## The record

- **How_we_reached_this.pdf** is the illustrated companion for the Generativity paper. It traces “If you take care of you” through *then*, *when*, and *how*, the construction of the three images, and the decision to view a single pressure event from both sides.
- **figures/** contains the three original PNGs and the scalable fourteen-pair drawing.
- **index.html** contains the readable source, geometry, inputs, and drawing code together. There are no build steps or external dependencies.

The geometry fixes where shapes meet and how the back view mirrors the front. Neighboring layers are given damped springs so that the projection can respond over time. The spring response and its displayed percentages are properties of this simulation.
