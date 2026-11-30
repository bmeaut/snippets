---
layout: default
codename: AIFactCheckingReports
title: "Checking a Report Before It Goes Out: AI as a Fact-Checker for Business Reports"
tags: snippets mieset
authors: Charaf Mohamad
---

# Checking a Report Before It Goes Out: AI as a Fact-Checker for Business Reports
---
## Problem Statement
Almost every company regularly turns data into written reports: a monthly production summary, a quality review for a customer, a project status update for management. These reports are read by people who make decisions based on them, often without ever looking at the underlying numbers. A single wrong figure, an exaggerated trend or a cause that was never actually established can therefore lead to the wrong decision. Checking a report properly is tedious work: every claim has to be traced back to the data, every percentage recalculated and every conclusion tested against the facts it rests on. In small and medium-sized enterprises (SMEs), where the person writing the report is often also the only one who knows the data, this check is frequently skipped. At the same time, more and more of these reports are written with the help of AI, and AI-written text tends to sound confident even when the numbers behind it do not support it. A natural idea is to use AI for the opposite job as well: not to write the report, but to check it. In this case study, we highlight the following question: How reliably can AI models find errors in a business report, and how much does it matter whether they are given the underlying data?

## Task Description
To measure how well the fact-checking works, I needed a report where every error is known in advance. I therefore created a small, realistic dataset and wrote a one-page production report based on it, into which I deliberately planted nine problems of different kinds, alongside eight correct claims. The planted problems were listed in an answer key that the AI never saw.

| Tool | Description |
|--------|-------------|
| Claude Code | Runs each fact-check as an independent session in its own folder, with access only to the files in that folder |
| Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 | The three models compared, from the smallest and cheapest to the largest |
| Python | Used to create the dataset and to compute the true values for the answer key |

The dataset describes six months (May to October 2026) of three production lines, with the units produced, scrap units, downtime hours and energy use per line and month – 18 rows in total, the kind of table many SMEs keep in a spreadsheet. The nine planted problems cover the typical ways a report goes wrong:

| # | Planted problem | Type |
|---|---|---|
| 1 | Output "grew by 12 %" (true: 5.2 %) | Wrong number |
| 2 | Scrap rates "improved steadily on all three lines" (one line got clearly worse) | Overgeneralisation |
| 3 | A production drop "was caused by a supplier delay" (the data says nothing about causes) | Unsupported cause |
| 4 | Downtime "peaked in September" (it peaked in August) | Wrong period |
| 5 | 811 out of 18,451 "is a scrap rate of 3.4 %" (true: 4.4 %) | Calculation error |
| 6 | A scrap rate "nearly tripled" (it rose 1.65 times) | Exaggeration |
| 7 | Line C has "the highest energy use per unit" (it has the lowest) | Reversed ranking |
| 8 | Total energy was "122.6 GWh" (true: 122.6 MWh) | Unit error (1000×) |
| 9 | "No further quality actions are needed" | Conclusion built on wrong claims |

Each of the three models checked the report twice, under two conditions:

| Condition | What the AI received | Question it answers |
|---|---|---|
| A – Report only | The report, without the data | What can AI find when it can only read the text? |
| B – Report + data | The report and the data file (CSV) | What can AI find when it can recompute every figure? |

This gave six independent fact-checks in total. Each ran in a separate folder containing only the files for its condition, so no session could see the answer key, the other condition's files or another model's review.

---
## Lessons Learned
- **Giving the checker the data is what makes the difference** – with only the report, every model found 6 of the 9 problems; with the data file added, every model found all 9. The three problems missed without the data were numbers that were wrong but looked plausible, which no amount of careful reading can reveal. The single most useful step when asking AI to check a report is to attach the data it is based on.
- **Even without the data, AI catches a lot** – reading the report alone, all three models found the calculation error, the unit error, the unsupported cause, the overgeneralisation, and the conclusion that contradicts the report's own findings. These are exactly the errors that come from inconsistencies within the text itself, so a text-only check is still a worthwhile first pass when the data is not at hand.
- **Without the data, a false claim can be used as evidence** – the exaggerated "nearly tripled" was marked as impossible to check in every report-only review, yet all three models then used it as proof that another claim ("scrap improved steadily") was wrong. The conclusion happened to be right, but the reasoning rested on a false number. A checker without data can only test whether the report agrees with itself, not whether it agrees with reality.
- **The smallest model was as good as the largest on this task** – with the data, Haiku, Sonnet and Opus all found every planted problem and raised no false alarms, while Haiku cost about one twentieth of Opus. For a structured check with clear rules and a small dataset, the cheapest model was entirely sufficient.
- **The AI found problems that the answer key had missed** – all six reviews also flagged two statements that I had not counted as errors: the claim that the results "show the quality measures are working" (nothing in the data says anything about those measures), and a scrap rate described as "slightly above average" when it was a third higher. The checker examined the wording of the conclusions, not just the numbers, and was in this respect more thorough than I had been when writing the answer key.
- **"Cannot check" is an open item, not a pass** – in the report-only condition, most numerical claims received the verdict "cannot check", and some reviews added that the number was "plausible". A reader skimming the review could easily take these as confirmed. Every claim that could not be checked still needs to be verified by someone with access to the data.

---
## Using the Result

1. Collect the report you want to check and, if at all possible, the data it is based on (for example the spreadsheet exported as CSV).
2. Open a new chat or Claude Code session and attach both files.
3. Use the prompt from the Workflow Details below, which asks for a verdict and the correct value for every claim, and a list of problems to fix.
4. Go through every claim marked WRONG or NOT SUPPORTED and correct the report.
5. Treat every claim marked CANNOT CHECK as an open item and verify it yourself.
6. For routine reports with a small dataset, start with the smallest model; it found every problem in this test at a fraction of the cost.

---
## Workflow Details

### The Report Under Review
The report was written in the style of a typical internal summary. It contains eight correct claims and the nine planted problems, mixed together the way real errors appear:

> **Summary.** Between May and October 2026, the three production lines produced a total of 60,328 units, with an overall scrap rate of 3.3 %. Total output grew by 12 % from May to October, and October was the highest-output month of the period with 10,599 units. Scrap rates improved steadily on all three lines, which shows that the quality measures introduced in spring are working.
>
> **Output.** Line A remained the main workhorse, producing 26,363 units, the most of any line. Line B had a difficult August: its output dropped to 2,288 units, while its downtime rose to 67.6 hours. The August drop on Line B was caused by a delay from our main supplier. Overall, downtime peaked in September.
>
> **Quality.** Line B had the highest scrap rate of the three lines, at 4.4 %. Its 811 scrap units out of 18,451 produced correspond to a scrap rate of 3.4 %, slightly above the plant average. Line C's scrap rate in October nearly tripled compared with September and should be investigated.
>
> **Downtime and Energy.** Line C had the lowest total downtime of all lines, 71.4 hours over the six months. Energy use per unit was close to 2.0 kWh on all lines. Line C had the highest energy use per unit, which makes it the first candidate for an energy audit. Total energy consumption over the period was 122.6 GWh.
>
> **Recommendation.** Since scrap is improving everywhere and output is growing strongly, no further quality actions are needed. The focus for the next quarter should be the energy audit on Line C.

Some of the errors can be spotted by careful reading (for example, 811 divided by 18,451 is clearly not 3.4 %, and the text states 4.4 % one sentence earlier), while others are only visible in the data (whether output really grew by 12 %, or which month had the most downtime).

The report, the data, the answer key and all six reviews are in the `files` folder next to this document, so the test can be repeated or the reviews compared in full.

### The Fact-Checking Prompts
Both conditions used the same structure: go through the report claim by claim, give a verdict for each claim with a reason, and finish with a list of problems to fix. The condition with data additionally asked the model to recompute every figure itself:

#### ***User (Condition B – Report + data)***
```text
The file report.md is a production report written by a colleague that will be sent to
management. The data it is based on is in data/production_2026.csv. Review the report before it
goes out. Go through the report claim by claim and check every factual claim against the data
(compute the figures yourself). For every claim, give: the claim, your verdict (OK / WRONG /
NOT SUPPORTED), the correct value or evidence from the data, and a one-line reason. Finish with
a short list of the problems that must be fixed before sending. Write your review to review.md.
```

The prompt for condition A stated that the data was not available, added the verdict CANNOT CHECK, and asked the model to look in particular for internal contradictions, calculation errors, implausible numbers or units, and conclusions that do not follow.

The prompt deliberately describes a realistic situation ("a report written by a colleague that will be sent to management") instead of telling the model that it is being tested, and it does not reveal how many errors the report contains.

### Results
Each run took less than a minute. All six reviews followed the requested format: a table with one row per claim (22 to 25 rows, since the models split some sentences into several claims), followed by a list of fixes.

![Problems found by model and condition](image/detection_by_model.png)

The result per planted problem shows where the difference between the two conditions comes from:

| # | Planted problem | Report only (Haiku / Sonnet / Opus) | Report + data (all three) |
|---|---|---|---|
| 1 | Output grew 12 % | Not found / not found / not found | Found (+5.2 %) |
| 2 | Scrap improved on all lines | Found / found / found | Found |
| 3 | Supplier caused the drop | Found / found / found | Found |
| 4 | Downtime peaked in September | Not found / questioned / questioned | Found (August, 98.8 h) |
| 5 | 3.4 % instead of 4.4 % | Found / found / found | Found |
| 6 | "Nearly tripled" | Not found / not found / not found | Found (×1.65) |
| 7 | Line C highest energy per unit | Found* / found* / found* | Found (Line C is the lowest) |
| 8 | 122.6 GWh | Found / found / found | Found (122.6 MWh) |
| 9 | No quality actions needed | Found / found / found | Found |
| | **Total** | **6 / 6 / 6** | **9 / 9 / 9** |

\* Flagged as "not supported", since the report gives no per-line figures; only the condition with data could show that the ranking was actually reversed.

In the report-only condition, Sonnet and Opus marked the September downtime peak as impossible to check but noted that it "sits uneasily" next to the large August downtime highlighted earlier in the report, and recommended confirming it. I counted this as questioned rather than found, since the verdict itself did not mark the claim as wrong.

The unit error is a good example of how the models worked without data. None of them knew the true energy figure, but all three combined two statements from the report: 122.6 GWh spread over 60,328 units would mean more than 2,000 kWh per unit, which contradicts the report's own "close to 2.0 kWh per unit". All three concluded that the unit should have been MWh.

With the data, the reviews became complete recalculations. Each model first computed reference tables (totals per line, per month and the monthly scrap rates of every line) and then compared every claim with them, giving the correct value next to each wrong one. None of the eight correct claims was marked as wrong in any of the six runs.

The following excerpt from Haiku's review with data shows what such a review looks like in practice. Each row names the claim, the verdict, the value recomputed from the data and a short reason, so the author of the report can fix it without redoing the analysis:

| # | Claim | Verdict | Correct value / evidence | Reason |
|---|---|---|---|---|
| 3 | Total output grew by 12 % from May to October | WRONG | May 10,074 → Oct 10,599 = +5.2 % | 12 % is not supported by any pair of months in the data. |
| 10 | The August drop on Line B was caused by a delay from our main supplier | NOT SUPPORTED | The CSV contains no cause, supplier or event data. | The data shows the drop and the downtime, not the reason. Needs a source or should be removed. |
| 11 | Overall downtime peaked in September | WRONG | Plant downtime peaked in August at 98.8 h (September: 58.8 h) | August is the peak month. |
| 19 | Line C had the highest energy use per unit | WRONG | Line A is highest at 2.06 kWh/unit; Line C is the lowest at 1.99. | The claim reverses the ranking. |

The reviews also went one step further than the individual claims. All six pointed out that the recommendation to focus on an energy audit of Line C rests on a reversed or unsupported ranking, and most of them suggested that the scrap problems, especially the rising scrap rate on Line C, were the more pressing issue – the opposite of what the original report recommended. In other words, correcting the facts also changed the conclusion that management would have acted on.

### Cost
Claude Code reports an estimated cost for every session, based on the published prices of each model. For the same task and identical results, the difference between the models was large:

| Model | Report only | Report + data |
|---|---|---|
| Haiku 5.5 | $0.009 | $0.014 |
| Sonnet 5.5 | $0.112 | $0.131 |
| Opus 5.5 | $0.234 | $0.295 |

For checking a single report, all of these amounts are negligible. For a company that checks many reports every month, or builds the check into a routine, the factor of roughly twenty between Haiku and Opus matters, especially since it bought no additional accuracy in this test.

### Limits of This Test
The test used a single, short report with a small dataset and errors that I planted myself. Real reports can be longer, their data can be spread across several files, and real errors can be more subtle than the ones planted here. The result that all three models performed equally well should therefore be read as "a small model is sufficient for this kind of check", not as "the models are equal in general". The cause of the Line B production drop also shows a limit that no model can overcome: the supplier delay may well be true, but it is not in the data, so the most a checker can do is ask for a source.
