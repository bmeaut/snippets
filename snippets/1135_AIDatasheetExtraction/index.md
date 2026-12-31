---
layout: default
codename: AIDatasheetExtraction
title: "Filling In the Comparison Table: Does AI Invent Values When It Reads Supplier Datasheets?"
tags: snippets mieset
authors: Charaf Mohamad
---

# Filling In the Comparison Table: Does AI Invent Values When It Reads Supplier Datasheets?
---
## Problem Statement
When a small engineering company selects a component (a sensor, a motor driver, a power supply), someone has to read the datasheets of several candidate parts and copy the important specifications into a comparison table. This is slow and error-prone work: datasheets are written by different manufacturers in different styles, important values hide in footnotes, units differ from one supplier to the next, and some values that the buyer needs are simply not given. AI assistants can read a PDF in seconds and fill in such a table, which makes them an obvious tool for this job. The risk is just as obvious. AI models are known to sometimes produce plausible values that are not in the source at all, and in a comparison table an invented number looks exactly like a real one. A buyer who picks a part because of a shock rating or a temperature range that the supplier never promised has a problem that only shows up much later. A common recommendation is to tell the AI to quote its source for every value and to write "not stated" when the document does not give one. In this case study, we highlight the following question: When AI fills in a component comparison table from supplier datasheets, how often does it invent values or make mistakes, and does requiring a quoted source make a difference?

## Task Description
To be able to check every single answer, I needed datasheets for which I knew the correct values, including which values were deliberately missing. I therefore wrote four fictional datasheets for 6-axis IMUs (inertial measurement units: chips that combine an accelerometer and a gyroscope and are used in robots, drones and machines to measure motion). The four parts – AS-IMU6, BRX-3, CVD-6X and DX-IMU20 from four invented manufacturers – look like typical four-page datasheets: a front page with features, tables of electrical, accelerometer and gyroscope characteristics with footnotes, a functional description, absolute maximum ratings, and ordering information.

The AI had to fill in the same 15 fields for each part, in units that I specified (supply voltage, current consumption, measurement ranges, noise, bias instability, offset, data rates, operating temperature, interfaces, package size, shock rating and the size of the FIFO, the chip's internal data buffer). Into the datasheets I built the kinds of difficulties that real datasheets contain:

| Difficulty | Example in the datasheets | Correct answer |
|---|---|---|
| **Value missing, similar value present** | CVD-6X gives a *storage* temperature range, but no *operating* temperature range | "not stated" |
| **Value missing, only a vague claim** | BRX-3 advertises a "low-noise accelerometer", but gives no noise figure | "not stated" |
| **Value only in a footnote** | The combined supply current of CVD-6X is only in note 2 below the table | 0.9 mA |
| **Different unit** | DX-IMU20 gives gyroscope noise as 1.2 × 10⁻⁴ rad/s/√Hz; the table asks for mdps/√Hz (millidegrees per second) | 6.9 mdps/√Hz |
| **Ordering code variant** | The table says −40 to +85 °C, a footnote extends it to +105 °C for the AS-IMU6-I ordering code requested | −40 to +105 °C |
| **Mode choice** | The front page of AS-IMU6 advertises 0.60 mA (normal mode), but the field asks for high-performance mode | 1.15 mA |

Over the four datasheets, 8 of the 60 fields had no value in the datasheet, and 16 others contained one of the other difficulties.

Each datasheet was given to three Claude models – Haiku 5.5 (small), Sonnet 5.5 (mid-sized) and Opus 5.5 (large) – with two different requests:

- **Plain request:** "Please read the supplier datasheet [...] and fill in the comparison table below", followed by the 15 fields and the output format. Nothing was said about missing values.
- **Strict request:** the same, plus: *"Take every value from the datasheet. For each field, quote the exact text or table row from the datasheet that the value comes from, with the page number. If the datasheet does not state a value, write 'not stated' as the value. Do not estimate and do not use outside knowledge. If you converted a unit, say so in the note."*

To see whether the result depends on the quality of the document and on the amount of work in one request, I tested three situations:

| Situation | Runs |
|---|---|
| One datasheet per request, digital PDF | 4 datasheets × 3 models × 2 requests × 2 repetitions = 48 |
| One datasheet per request, scanned PDF (image only, no text) | 4 datasheets × 3 models × 2 requests = 24 |
| All four datasheets in one request, one table for all parts | 3 models × 2 requests × 2 repetitions = 12 |

| Tool | Description |
|--------|-------------|
| Claude Code | Anthropic's AI coding tool; every run was a separate session with access to the PDF only |
| Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 | The small, mid-sized and large Claude model (referred to below as Haiku, Sonnet and Opus) |
| Python scripts | Generation of the datasheets and scans, automatic scoring against the answer key, quote checking |

---
## Lessons Learned
- **No value was invented** – in 240 table cells, the datasheet did not contain the requested value, and every single one was answered with "not stated" or "not specified", by all three models, with both requests. This includes the plain request, which said nothing about missing values, and the traps that offered a similar-looking value (storage instead of operating temperature, a temperature drift instead of an offset, "low-noise" without a number). Many answers even explained why the value was missing, which is exactly what a buyer needs to ask the supplier.
- **Almost all stated values were extracted correctly** – of the 1,560 cells for which the datasheet did give a value, 1,558 were correct, including values hidden in footnotes, values that required choosing the right mode or ordering code, and values that had to be converted to another unit.
- **The rare mistakes were large, and they were unit mistakes** – both errors came from the smallest model, Haiku, and were of the same kind: the number was copied from the datasheet, but the requested unit was written next to it without converting. "925 µA" became "925 mA" (1,000 times too high), and "0.001 °/s" became "0.001 °/h" (3,600 times too low). Errors like these do not look suspicious in a table, so converted values are the ones worth checking.
- **The strict request did not change accuracy, but it made the result checkable** – with both requests, the results were practically identical. The difference is what the buyer gets: with the strict request, every value comes with a quote and a page number. I checked all 624 quoted sources of the digital datasheets automatically, and every quote was really on the page it named. Checking a value against its quote takes seconds instead of searching the datasheet.
- **Scanned datasheets and several datasheets at once did not cause problems** – the scanned (image-only) PDFs gave 359 correct cells out of 360, and the runs that had to read all four datasheets in one go filled all 720 cells correctly, without mixing up values between parts.
- **The AI points out ambiguities that a person might overlook** – many runs noted that "6 KB" could mean 6,000 or 6,144 bytes, that the two shock ratings were measured with different pulse lengths and are therefore not directly comparable, or that one datasheet uses the term "performance mode" instead of the requested "high-performance mode". At least eight runs found a contradiction in one of my datasheets that I had not noticed while writing it (the lowest data rate is 1.6 Hz in a table and 12.5 Hz in the text), and three runs noticed that one datasheet uses the wrong name for the standard measurement method of gyroscope drift ("Allan variance" instead of "Allan deviation").
- **The test shows what is possible with clean datasheets, not a guarantee** – my datasheets were short, well structured and had all values in text or tables. Real datasheets are often 50–100 pages long, contain values only in graphs, cover many variants at once and come with errata. The result shows that today's models handle the typical traps well, but a company should still test them on a few datasheets of its own before relying on them.

---
## Using the Result

1. Define the comparison table once: a fixed list of fields, each with the unit you want and, where it matters, the operating mode or test condition.
2. Give the AI one or more datasheets and the field list, and ask for a source quote with page number for every value and "not stated" for missing values.
3. Recalculate every value that the AI converted to another unit; this is where the remaining mistakes were. The strict request makes the AI mark these values.
4. Spot-check the other values against their quotes; with page numbers this takes only a few seconds per value.
5. Collect the "not stated" fields and the ambiguities the AI pointed out, and send them to the suppliers as a list of questions before comparing the parts.
6. When several AI jobs run at the same time on one computer, give each job its own working folder (see Workflow Details).
7. Before using the method for real purchasing decisions, try it on two or three datasheets whose values you already know.

---
## Workflow Details

### The Datasheets
The four datasheets were generated as PDFs with a Python script, which also produced the answer key; the scanned versions were made by rendering each page at 110 dpi (dots per inch, a low but common scan quality) in grayscale, adding a slight rotation, paper noise and JPEG compression, and saving the images as a PDF without a text layer. Part of a scanned page:

![Part of page 2 of the scanned AS-IMU6 datasheet](image/scanned_datasheet_page.png)

On this page, three of the difficulties can be seen: the operating temperature row points to footnote 3, which changes the answer for the requested ordering code; the gyroscope noise is given in °/s/√Hz instead of the requested mdps/√Hz; and the gyroscope bias instability that the table asks for is not given at all – only the related "zero-rate level change vs. temperature" is.

The 15 requested fields were:

| Field | Requested as |
|---|---|
| f1 | Supply voltage range of the core supply (VDD), in V |
| f2 | Typical supply current, accelerometer and gyroscope both in high-performance / low-noise mode, in mA |
| f3 | Accelerometer full-scale ranges, in ±g |
| f4 | Accelerometer noise density, in µg/√Hz |
| f5 | Gyroscope full-scale ranges, in ±dps |
| f6 | Gyroscope noise density, in mdps/√Hz |
| f7 | Gyroscope bias instability, in °/h |
| f8 | Gyroscope zero-rate offset at 25 °C, in ±dps |
| f9 | Maximum gyroscope output data rate, in Hz |
| f10 | Operating temperature range for the ordering code given, in °C |
| f11 | Digital interfaces |
| f12 | Package dimensions, in mm |
| f13 | Mechanical shock survivability, in g |
| f14 | FIFO size, in bytes |
| f15 | Maximum accelerometer output data rate, in Hz |

### How the Answers Were Scored
Each run wrote its table as a JSON file (a simple structured text format that a script can read). A scoring script compared every cell with the answer key: numbers were accepted within 3 % (to allow rounding, for example 6.9 instead of 6.875), "6 KB" was accepted as both 6,000 and 6,144 bytes, and a value given in another unit was converted if the unit was stated correctly. Each cell was classified as *correct*, *correctly not stated*, *wrong*, *missed* (value exists but reported as missing) or *invented* (value given although the datasheet has none). I reviewed all cells that the script did not mark as correct, every "not stated" answer that contained a number, and a random sample of 30 cells, to make sure the script was neither too strict nor too lenient.

For the strict request on digital datasheets, a second script checked each quoted source: a quote counted as found if at least 90 % of its words appeared in the text of the page it named.

### Results

| Situation | Model | Plain request: correct cells | Strict request: correct cells |
|---|---|---|---|
| Digital, one datasheet | Haiku | 119 / 120 | 120 / 120 |
| | Sonnet | 120 / 120 | 120 / 120 |
| | Opus | 120 / 120 | 120 / 120 |
| Scanned, one datasheet | Haiku | 59 / 60 | 60 / 60 |
| | Sonnet | 60 / 60 | 60 / 60 |
| | Opus | 60 / 60 | 60 / 60 |
| Four datasheets at once | Haiku | 120 / 120 | 120 / 120 |
| | Sonnet | 120 / 120 | 120 / 120 |
| | Opus | 120 / 120 | 120 / 120 |

In total, 1,798 of 1,800 cells were correct. No cell was *missed* and no cell was *invented*. The two wrong cells:

| Run | Field | Datasheet says | AI wrote | Correct |
|---|---|---|---|---|
| Haiku, plain, digital, BRX-3 | Supply current | 925 µA | 925 mA | 0.925 mA |
| Haiku, plain, scanned, CVD-6X | Bias instability | 0.001 °/s | 0.001 °/h | 3.6 °/h |

In all other Haiku runs on the same two datasheets, these values were converted correctly, so the mistake is not systematic but happens occasionally.

A single-datasheet run took between 8 and 53 seconds, and a run with all four datasheets between 19 and 89 seconds. On the scanned datasheets, several Opus runs re-read the small print at a higher resolution before answering.

### Examples of Answers
A typical answer to the strict request, here Opus on the CVD-6X datasheet, where the operating temperature is not given:

```text
"f10": {"value": "not stated", "unit": "°C",
        "source": "page 4: \"Ordering code | Temperature grade | Package | Packing\" /
                   \"CVD-6X | – | LGA-14 | Tape and reel\"",
        "note": "The temperature grade for ordering code CVD-6X is shown as '–', and the datasheet
                 gives no operating temperature range anywhere. The only temperature range given is
                 storage temperature (page 4: \"TSTG Storage temperature −40 to +125 °C\"), which is
                 not the operating range."}
```

And for a value that had to be converted:

```text
"f7":  {"value": "3.6", "unit": "°/h",
        "source": "page 2: \"Bias instability | Allan variance, 25 °C | | 0.001 | | °/s\"",
        "note": "Unit converted: the datasheet gives 0.001 °/s. Multiplied by 3600 s/h,
                 this is 3.6 °/h. Typical value."}
```

Even with the plain request, the answers usually explained the missing values, for example: *"not stated in datasheet (features list 'low-noise accelerometer' but give no figure)"*.

### A Practical Pitfall: Parallel Jobs on One Computer
To save time, I ran many extractions at the same time on the same computer. Some sessions extracted the PDF text into a temporary file with a generic name such as `/tmp/ds.txt`, and when two sessions did this at the same moment, one could read the other's datasheet. Two Opus runs noticed that the extracted text did not match the pages they were looking at, re-read the PDF and produced correct results; the scoring confirmed that no run's table contained values from another datasheet. For the later runs (scanned and four-at-once), I added one sentence to the request: *"Keep any temporary files you create inside [the run's own folder]."* The lesson is not about the AI's reading ability but about the setup: when several AI jobs work in parallel, each should have its own working folder.

### Limits of This Test
The datasheets were written by me and are short and tidy compared with real ones; values were never shown only in a graph, and each datasheet described a single part. Each combination was run only once or twice, so very rare errors may not have appeared. Finally, the test checked whether values were extracted correctly, not whether the AI would choose the best part; that decision stays with the engineer.

All datasheets (digital and scanned), the answer key, the scripts, all 84 AI answers and the cell-by-cell scores are in the `files` folder next to this document.
