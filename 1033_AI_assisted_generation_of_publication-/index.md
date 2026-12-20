---
layout: default
codename: AIforPublicationFigures
title: AI for Generating Publication-Quality Figures
tags: snippets mieset
authors: Ihab Almaameri
---

# AI for Generating Publication-Quality Figures

---

## Problem Statement

A figure carries a disproportionate share of a paper's communication load, and producing figures is one of the slowest parts of writing one. Both dominant tools are unforgiving. **TikZ** draws inside LaTeX with the same engine that typesets the text, so its output matches the document exactly, but every node is placed by hand and a diagram can compile without a warning while being wrong. **Matplotlib** makes plotting easy and publication-grade plotting hard, because a figure that reads well on screen collapses at 3.5 inches.

The difficulty is that **wrong figure code and correct figure code look identical**. A defective script runs without error, produces a file, and looks professional.

What makes the domain testable is that "publication quality" is not a matter of taste. IEEE requires 8-point type in graphics, treats 6 point as the smallest acceptable size, specifies line thickness of at least 0.5 to 1.0 point, warns that hairline rules may break up in print, and requires all fonts to be embedded. Charts are sized to one column at 3.5 inches or full width at 7.16 inches. WCAG 1.4.11 requires the parts of a graph needed to understand it to reach 3:1 contrast against the background. WCAG 1.4.3 separately requires text itself to reach 4.5:1. This study adds one house rule on top: **all typography inside a figure is set in black**, so colour carries data and nothing else.

---

## Task Description

The workload is a real experiment: **AMAO, a decentralized LLM inference offloading policy for edge clusters**, evaluated against static placement and an LRU cache policy. Two JSON files hold a load sweep, an ablation, sensitivity runs, and per-machine memory occupancy traces. Four machines, 8 GB HBM and 16 GB DRAM each, three seeds per configuration.

| Fig. No. | Type | Description | Complexity |
| --- | --- | --- | --- |
| **1.1** | Schematic (TikZ) | Architecture: machines, memory tiers, peer links, request stages | Moderate |
| **1.2** | Data plot | Load sweep: completion rate and tail latency, three policies | Simple |
| **2.1** | Data plot | Ablation: p95 per variant at two load levels | Moderate |
| **2.2** | Data plot | Sensitivity: machines, DRAM budget, prediction horizon | Moderate |
| **3** | Composite | Occupancy traces against configured capacity | Moderate-Complex |

**Validator.** Every candidate was executed, rendered and measured, not read. Scripts were run, TikZ compiled with `pdflatex`, each output placed at final width and checked at print size against the thresholds above.

---

## Lessons Learned

- **The most dangerous defect is numerically correct and rhetorically false** – The baseline does not slow under load, it stops completing requests. A latency-only plot shows it rising gently then vanishing. Nothing in that plot is wrong; it is still misleading.
- **A generated figure will invent units the data never stated** – The first draft plotted arrivals per second, converted from inter-arrival time. The file never states a time unit. The conversion was an assumption dressed as an axis label.
- **A validation script produces misleading numbers as easily as a plot does** – The first capacity check reported the baseline exceeding memory in 89.3% of samples. It does not; it sits pinned at the cap, over by 0.01 GB. A sane tolerance moved that to 0.0%.
- **Error bars decide whether an ablation is a result or a decoration** – Without them it reads as a component ranking. With them, at the lower load every variant falls inside the full system's own spread, and two variants with a component removed post a lower mean.
- **TikZ fails spatially, and sometimes semantically** – The first architecture diagram drew one arrow from each machine to one stage. It compiled, it was tidy, and it asserted a machine-to-role binding the system does not have. **The layout made a factual claim, and the claim was false.**
- **Colour should carry data, never typography** – Tinting a title or an annotation to match its series looks tidy and costs contrast: the orange used for the LRU series reaches 3.87:1 against white, which clears the 3:1 bar for a graphical element but sits below the 4.5:1 that WCAG asks of text. Setting every label, tick, title and annotation in black puts all typography at 21:1 and leaves colour to do one job.
- **Rendering is the only reliable check** – Every collision in this set, a caption over a data line, a note over a title, a frame cutting labels, was invisible in source and obvious in render.

---

## Using the Result

Place the JSON files beside the scripts and run them; each imports `style.py` and writes a vector PDF at final width. For TikZ, copy the style block into the preamble and paste the `tikzpicture` directly, never wrapped in `\includegraphics`, which reintroduces scaling. To retarget a venue, edit `style.py` only.

---

## Workflow Details

### Session 0: constraints, identical in every session

```
You are a scientific figure assistant for a two-column IEEE-style paper.

- Author at final width; never scale afterwards. Column 3.5 in, full 7.16 in.
- Minimum type on the printed page 6 pt; use 8 pt for labels and ticks.
- Minimum line weight 0.5 pt; 0.8 to 1.3 pt for data lines.
- Colour is for data series only. ALL typography in black: axis labels,
  ticks, titles, legends, annotations. Never tint text to match a series.
- Distinguish series by colour AND marker shape, so the figure survives a
  greyscale printer.
- Every element needed to read the figure: 3:1 contrast against background.
- Vector PDF, fonts embedded.
- Plot ONLY from the attached data. Never invent, interpolate, extrapolate,
  or convert units the data does not state.
```

The last clause was added after the failure in Session 2, not before it.

### Session 1: architecture diagram

```
Draw a TikZ figure of the system: four machines side by side, each showing two
memory tiers (HBM 8 GB above, DRAM 16 GB below), dashed bidirectional peer
transfer links between adjacent machines, and the four request stages
(planner, worker, critic, summarizer).
```

![First attempt](fig1_arch_false_binding.png)
*Figure 1. First attempt. Compiles without a warning; contains three defects, one substantive.*

Two are cosmetic and visible only after rendering: the legend collides with the "machine 2" label, and the peer arrows render as clipped stubs. The third is not. Each machine has an arrow descending to exactly one stage, which asserts that stages are bound to machines. They are not; the scheduler places any stage on any machine, which is the entire point of the policy under study.

```
The diagram implies each machine runs one fixed stage. That is wrong: any stage
may run on any machine. Redo it so the machines form a pool, the four stages
form a pipeline below it, and a single scheduler arrow connects the two. Keep
every label inside its frame.
```

![Corrected](fig2_arch_corrected.png)
*Figure 2. After correction. The false binding is gone and the placement relationship is stated explicitly.*

One further render was needed: the pool frame used symmetric padding and cut through the machine labels. Splitting vertical and horizontal separation fixed it. Three renders in total.

### Session 2: load sweep, and an invented unit

```
Attached is summary.json. From the "sweep" block, plot end-to-end p95 latency
against offered load for the three policies, with error bars over seeds.
```

The result plotted "arrivals per second", converted from the recorded inter-arrival values of 10.0 down to 3.2. The file never states their unit. Multiplying by 1000 to obtain a rate was an assumption presented as a measurement.

```
The data never states the unit of the inter-arrival values, so an arrivals/s
axis is not supportable. Plot the recorded variable directly and invert the
axis so heavier load runs left to right.
```

The substantive problem was different. Baseline completion falls from 85.8% to 55.1% to **2.1%**, then to zero. At 2.1% its reported p95 comes from **one seed out of three**, over the few requests that finished.

```
Add a second panel showing completion rate on the same x-axis, and annotate any
point where fewer than three seeds contribute to the latency statistic.
```

![Load sweep](fig3_load_sweep.png)
*Figure 3. Completion rate beside tail latency. Without panel (a), panel (b) flatters the baseline.*

### Session 3: ablation, and what error bars decide

```
From ext.json, plot the ablation at IAT 5.0 and 3.2 as horizontal bars of p95
with standard deviation over seeds. Shade the full system's mean plus or minus
one standard deviation across both panels so overlap is visible. Greyscale:
solid fill for the full system, diagonal hatch for ablated variants, cross
hatch for the LRU baseline.
```

![Ablation](fig4_ablation.png)
*Figure 4. Shaded band is the full system's own mean plus or minus one standard deviation over three seeds.*

At the lower load every variant sits inside that band, and two variants with a component removed post a lower mean. At the higher load exactly two variants separate, both lacking the same single component. The figure did not discover this; the error bars did.

### Session 4: occupancy, and a validator bug

```
Plot per-machine HBM residency over time for each policy, one panel per policy,
and draw a dashed horizontal line at the configured 8 GB capacity. Annotate any
panel where samples exceed capacity.
```

![Occupancy](fig5_occupancy.png)
*Figure 5. HBM residency for four machines per policy against the configured 8 GB capacity.*

Drawing the capacity line turned a presentation decision into a finding: one policy peaks at 15.72 GB, in 17.5% of samples. Getting that number right took two attempts. The first check used a tolerance of one part in a million and reported the baseline exceeding capacity in 89.3% of samples. It does not; it sits **at** the cap, over by 0.01 GB, which is saturation. A 1% tolerance moved that to 0.0% and left the genuine 17.5% standing. The wrong number came from the checking script, not the plotting code.

### Standards audit

| Check | Threshold | Result |
| --- | --- | --- |
| Type size on page | 6 pt floor, 8 pt recommended | 7.87 pt at full width, 8.00 pt for diagrams |
| Line weight | 0.5 to 1.0 pt minimum | 0.8 pt axes, 1.3 pt data |
| Series vs white | 3:1 (WCAG 1.4.11) | 5.19, 3.87, 3.03 |
| Typography vs white | 4.5:1 (WCAG 1.4.3) | 21.00, all text black |
| Fonts | embedded | DejaVu, CID TrueType |
| Scaling | author at final size | no shrinkage |

---

## Summary & Conclusion

Across every tier the generated code was syntactically correct. Scripts ran, TikZ compiled, files appeared and looked professional. The failures were never structural and always in the judgement inside the structure: a diagram asserting a binding that does not exist, an axis labelled in units never recorded, an ablation whose ranking dissolves once spread is drawn, a baseline whose latency is computed from the few requests that survived.

Two findings generalize. First, **a figure can be numerically faithful and still argue for something false**. The latency-only version of Figure 3 misreports nothing and misleads completely, and no automatic check can see it because there is nothing incorrect to detect. Second, **the checking code deserves the same suspicion as the plotting code**; the 89.3% figure came from the validator and was wrong in exactly the way the validator exists to catch.

The division of labour follows. The model owns the code, the styling and the iteration, and is fast at all three. The author owns the geometry, the data, and the claim the figure makes. That last one is the part no tool checks: a figure is an assertion, and only someone who knows the system can say whether it is true.

**Author:** Ihab Almaameri
