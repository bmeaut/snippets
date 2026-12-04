---
layout: default
codename: AIModelChoicePipeline
title: "Which Model for Which Role? Cost and Quality of AI Models in an Automated Development Pipeline"
tags: snippets mieset
authors: Charaf Mohamad
---

# Which Model for Which Role? Cost and Quality of AI Models in an Automated Development Pipeline
---
## Problem Statement
AI providers usually offer their models in several sizes. Anthropic's current family, for example, consists of *Haiku* (small, fast and cheap), *Sonnet* (mid-sized) and *Opus* (the largest and most capable, but also the most expensive). For a company that wants to use AI for real work, this raises a practical question that is rarely answered with numbers: when is the expensive model actually worth it? The question becomes even more relevant when several AI agents work together, for example in a small "software team" where one agent plans the work, another writes the code and a third writes the tests. Each of these roles could run on a different model, and since every agent consumes tokens (the units in which AI usage is billed), the choice directly affects cost. A common assumption is that the most demanding role – planning – deserves the strongest model, while simpler roles can be left to cheaper ones. But it is just as possible that a well-structured process makes the model size matter much less than expected. In this case study, we highlight the following question: How do cost, speed and quality change when the same automated development pipeline is run with different AI models, and where does the expensive model actually make a difference?

## Task Description
The experiment used an automated pipeline in Claude Code, Anthropic's coding tool, in which a main session acts as a manager (the *orchestrator*) and delegates the work to three specialised agents (*subagents*):

| Role | Job |
|---|---|
| Orchestrator | Runs the workflow, calls the other agents, runs the tests, sends failures to the agent responsible, and writes a final report |
| Planner | Turns the task into a precise specification with exact interfaces and numbered success criteria; writes no code |
| Executor | Writes the code from the specification; writes no tests |
| Tester | Writes tests from the specification only, without looking at the code |

The pipeline was given the same small but realistic task every time: build a Python tool that cleans a messy machine log (a CSV file with missing values, duplicate rows, temperatures in mixed units, malformed timestamps and impossible sensor values) and writes a short summary report per machine. The only thing that changed between runs was the model assigned to each role:

| Configuration | Orchestrator | Planner | Executor | Tester |
|---|---|---|---|---|
| All Opus | Opus 5.5 | Opus 5.5 | Opus 5.5 | Opus 5.5 |
| Mixed | Opus 5.5 | Opus 5.5 | Sonnet 5.5 | Sonnet 5.5 |
| All Sonnet | Sonnet 5.5 | Sonnet 5.5 | Sonnet 5.5 | Sonnet 5.5 |
| All Haiku | Haiku 5.5 | Haiku 5.5 | Haiku 5.5 | Haiku 5.5 |

> The model for each agent is a single line in the agent's definition file (for example `model: sonnet`), so switching a configuration took seconds.

Each configuration was started in its own copy of the project with the same single instruction: *"Build the tool described in task.md."* No human intervened during the runs.

Afterwards, each configuration received a second task in the same project, as would happen in real life a few weeks later: a change request asking the finished tool to also accept files exported from a spreadsheet in a Hungarian or German locale, which use semicolons between the columns and decimal commas (`61,5` instead of `61.5`). This second task is harder in one respect: the pipeline has to change existing code without breaking what already works.

Every pipeline checks its own work with the tests its tester writes, but those tests are different in every run, so they cannot be used to compare the configurations. To compare them fairly, I wrote a separate set of 12 hidden acceptance checks based only on the original task description, and ran them against each finished tool:

| Tool | Description |
|--------|-------------|
| Claude Code (command-line version) | Runs each pipeline from a single instruction and records every step, its duration and its estimated cost |
| Python + pytest | Language of the tool and of the tests written by the pipeline |
| Hidden acceptance checks | 12 checks written by me from the task description (plus 6 for the change request), run against every finished tool without the pipeline knowing about them |

---
## Lessons Learned
- **The cheapest configuration delivered the same working result as the most expensive one** – all four configurations produced a tool that passed all 12 hidden acceptance checks, while the estimated cost per run ranged from $1.96 (all Opus) to $0.08 (all Haiku), a factor of about 25. For a small, clearly described task, paying for the largest model bought no measurable improvement in the result.
- **The same model can make different decisions in two runs** – the task said timestamps are "normally" in the format `YYYY-MM-DD HH:MM:SS`. Two of the planners accepted a row with the slightly different format `2026/11/23 09:00`, two rejected it. One of each pair was an Opus planner, so the difference did not come from the model but from an ambiguity in the task that each run resolved its own way. If a decision matters, it has to be written into the task, not left to the model.
- **More tests do not mean a better result** – the pipelines wrote between 83 and 173 tests for the same task, and the largest number of tests came from Haiku and Opus. All four tools nevertheless passed exactly the same hidden checks. The number of tests says more about a model's style than about the quality of what it built.
- **A bigger model is not necessarily faster** – the all-Sonnet pipeline finished in 2.6 minutes, the all-Opus pipeline needed 6.3 minutes. The larger model thought longer and wrote more, without a better outcome.
- **In a mixed team, the expensive model dominates the bill** – in the mixed configuration, the two Opus roles (orchestrator and planner) accounted for 77 % of the cost, although they wrote no code and no tests. An expensive model should only be placed where its judgement is actually needed.
- **Rules given as instructions are followed differently by different models** – all four testers were told never to look at the code. None of them read it, but in the first task the Sonnet tester ran its tests against the finished code and adjusted one of its tests after it failed, which weakens the idea of an independent tester. The other three testers did not run their tests against the code in the first task; in the change request, all four did, and two of them changed tests that had failed. Such behaviour does not show up in the final result and is only visible in the detailed log.
- **The picture held for a change to existing code** – on the change request, all four configurations again delivered a working result that passed all hidden checks, did not change the output for the original files by a single character, and needed no fix round. The cost range was similar (from $1.79 for all Opus to $0.11 for all Haiku), and all-Sonnet was again the fastest.
- **A stronger manager noticed more** – in the change request, in two configurations, the tester ran its new tests against the finished code and changed tests that had failed. The Opus orchestrator of the mixed configuration noticed this, checked the change against the specification and described it in its report. The Sonnet orchestrator reported "Failures: None". Both results were correct, but only one report told the full story.
- **Without your own acceptance checks, there is nothing to compare** – every pipeline reported success based on its own tests. Only a small set of checks written independently of all pipelines made it possible to say that the four results were equally good.

---
## Using the Result

1. Describe the task as precisely as possible, and write down every decision that matters to you (for example, which timestamp formats are acceptable) instead of leaving it to the model.
2. Start with the cheapest model for all roles; switching models is a one-line change in each agent's definition file.
3. Write a handful of your own acceptance checks for the result, independent of the tests the AI writes, and run them on every result.
4. Only if the cheap configuration fails these checks, move the most demanding role (usually the planner) to a larger model, and compare again.
5. Read the decisions section of the AI's specification and the final report: they show which choices the AI made on your behalf.
6. When an existing tool is changed, keep a copy of its old output and check that the output for your old files is still the same after the change.
7. Keep in mind that the costs below are estimates at published prices; with a subscription, the same differences show up as how quickly your usage limit is reached.

---
## Workflow Details

### Setting Up the Configurations
The pipeline consists of a short instruction file for the orchestrator and one definition file per agent. Each agent file starts with a small header that names the agent, describes its role and sets its model, followed by its instructions. For the tester, for example:

```text
---
name: tester
description: Writes pytest tests from the specification only, without looking at the implementation.
tools: Read, Write, Edit, Glob, Grep, Bash
model: sonnet
---

You are the TESTER. You write pytest tests in tests/ from specs/spec.md.
- Never open, read or search any file in src/. Your tests must rely only on what the
  specification defines, so that they cannot inherit mistakes from the implementation.
[...]
```

The orchestrator's instructions describe a fixed workflow: plan, then build and test in parallel, run the tests, route each failure to the responsible agent (with at most three fix rounds), run the finished tool on a sample file, and write a report. For the four configurations, I copied the same project four times and only changed the `model:` line in the agent files and the model of the main session.

### Results of the First Task
All four pipelines ran from start to finish without any human input, and all four took the same path: one planner call, then the executor and tester working in parallel, then a test run in which every test passed on the first attempt. None of the pipelines needed a single fix round.

| Configuration | Duration | Estimated cost | Success criteria in spec | Tests written | Tests passed | Rows kept from sample |
|---|---|---|---|---|---|---|
| All Opus | 6.3 min | $1.96 | 21 | 173 | 173 | 53 |
| Mixed | 5.4 min | $1.71 | 27 | 108 | 108 | 54 |
| All Sonnet | 2.6 min | $0.71 | 25 | 83 | 83 | 53 |
| All Haiku | 4.0 min | $0.08 | 45 | 168 | 167 (1 skipped) | 54 |

![Cost and duration per configuration for the first task](image/cost_and_time.png)

The single skipped test in the Haiku run checked that the code also works with Python 3.9, which was not installed on the machine; the tester had prepared for this case and marked the test as skipped instead of letting it fail.

The cost estimates are reported by Claude Code at the end of every session, based on the published price of each model. In the mixed configuration, the split was $1.32 for the two Opus roles and $0.39 for the two Sonnet roles.

### Hidden Acceptance Checks for the First Task
The 12 hidden checks were written from the task description alone and tested the finished tools from the outside, through the same command a user would type:

| # | Check |
|---|---|
| 1 | The tool runs on the sample log without errors |
| 2 | The original input file is not modified |
| 3 | No duplicate rows remain in the cleaned output |
| 4 | Fahrenheit temperatures are converted to Celsius |
| 5 | The report contains per-machine statistics, including WARN and FAULT counts |
| 6 | A file with only a header row does not crash the tool |
| 7 | A file in which every row is invalid does not crash the tool |
| 8 | A missing column leads to a clear error message, not a crash |
| 9 | Temperatures are converted *before* the plausibility check (400 °F is dropped, −40 °F and 212 °F are kept) |
| 10 | A file that does not exist leads to a clear error message, not a crash |
| 11 | An output folder that does not exist yet is created, or a clear error is shown |
| 12 | A log with 100,000 rows is processed in under 10 seconds |

All four tools passed all 12 checks. Check 9 was the most demanding, because it only passes if the order of two steps is right: a temperature of 400 °F is plausible as a number but corresponds to 204 °C, above the task's limit of 200 °C. Every configuration handled it correctly. The large file was processed in 1.1 to 1.5 seconds by every tool.

### Where the Configurations Differed
Since the results were functionally equivalent, the differences lay in decisions and style rather than in quality:

- **Accepted timestamp formats:** the sample log contained a timestamp written as `2026/11/23 09:00`. The planners of the mixed and the all-Haiku runs accepted it and converted it to the standard format; the all-Opus and all-Sonnet planners rejected the row as malformed. This one decision is why the tools kept either 53 or 54 rows. Both choices are defensible, since the task only said "normally".
- **Rounding:** one machine's mean temperature lay exactly on the boundary between two rounded values (63.645 °C). The Haiku tool reported 63.64, the others 63.65. No test in any pipeline checked this, and the task did not specify a rounding rule.
- **Size of the work:** the all-Sonnet pipeline wrote the shortest specification (212 lines), the least code (297 lines) and the fewest tests (581 lines), while the all-Haiku pipeline wrote the most code (496 lines) and tests (1,255 lines). The more compact Sonnet result was just as correct.
- **Behaviour of the tester:** in the all-Sonnet run, the tester ran its finished tests against the executor's code, saw one test fail, and changed that test until it passed. It never opened the code, but it used the code's behaviour to adjust its expectations, which is exactly what an independent tester should avoid. In the other runs, the testers never ran their tests against the code; at most they checked that the test files could be loaded.

### Second Task: A Change Request
The change request was a single short file describing the new input format, with a semicolon version of the sample log. Each configuration was started again in its own project with the instruction *"Implement the change request in change_request.md, following the same workflow as for task.md."* Before this, I saved a copy of each project, so that the new output could be compared with the old one.

| Configuration | Duration | Estimated cost | New success criteria | Tests before → after | Tests passed | Fix rounds |
|---|---|---|---|---|---|---|
| All Opus | 4.7 min | $1.79 | 11 | 173 → 261 | 261 | 0 |
| Mixed | 5.2 min | $1.56 | 14 | 108 → 178 | 178 | 0 |
| All Sonnet | 2.4 min | $0.58 | 17 | 83 → 152 | 152 | 0 |
| All Haiku | 5.3 min | $0.11 | 30 | 168 → 214 | 213 (1 skipped) | 0 |

All four pipelines followed the same path as before: the planner extended the specification, the executor and the tester worked in parallel, and every test passed in the orchestrator's test run. In all four, the planner kept the earlier success criteria unchanged and only added new ones, so the old tests served as a safety net. In the mixed configuration, the two Opus roles again accounted for most of the cost ($1.26 of $1.56).

To check the results from the outside, I added six hidden checks for the new format and ran the original 12 checks again on the updated tools:

| # | Check | All Opus | Mixed | All Sonnet | All Haiku |
|---|---|---|---|---|---|
| 13 | The semicolon file is processed without errors | ✓ | ✓ | ✓ | ✓ |
| 14 | Its cleaned output is identical to that of the original sample | ✓ | ✓ | ✓ | ✓ |
| 15 | Its report is identical apart from the file name | ✓ | ✓ | ✓ | ✓ |
| 16 | The output uses commas and decimal points | ✓ | ✓ | ✓ | ✓ |
| 17 | A semicolon file with only a header does not crash the tool | ✓ | ✓ | ✓ | ✓ |
| 18 | Decimal commas surrounded by spaces (` 4,38 `) are read correctly | ✓ | ✓ | ✓ | ✓ |
| 1–12 | Original checks on the updated tool | 12/12 | 12/12 | 12/12 | 12/12 |
| – | Output for the original sample unchanged from the first task | ✓ | ✓ | ✓ | ✓ |

The last row is the most important one for a company that already uses a tool: the cleaned file and the report for the original sample were identical, character for character, before and after the change in every configuration.

As in the first task, the differences lay in decisions:

- **A decimal point in a semicolon file:** a value written as `61.5` in a semicolon file was dropped as invalid by three of the four tools; only the all-Sonnet tool accepted it. The Opus orchestrator explained the strict rule in its report: guessing could *"silently corrupt values"*. It also listed the rule as an open issue to confirm with the colleagues who export the files, since a spreadsheet can keep some cells with a decimal point.
- **Thousands separators:** three planners declared values such as `1.234,5` invalid. The Haiku planner decided that in a semicolon file `1,234` simply means 1.234. For temperatures and pressures, both rules lead to the same result in practice, but for other data they would not.
- **How the format is detected:** all planners chose to detect the format from the header row. They differed in edge cases, for example what happens to a header containing both separators (an error in the Haiku tool, the majority separator in the Opus tool) or to a file that starts with an empty line (rejected by the mixed configuration's tool; its orchestrator found this itself and listed it as an open issue).
- **Behaviour of the tester:** all four testers ran their new tests against the finished code this time; none of them opened the code. In the mixed configuration, two tests failed and the tester changed the test data; the orchestrator checked the change against the specification and reported it. In the all-Sonnet configuration, one test failed and the tester relaxed the comparison so that it passed. The Sonnet orchestrator's report listed no failures. It did mention the relaxed comparison as a minor wording issue in the specification, but not that it was made after a failed test.

The order of cost was the same as for the first task, and the all-Sonnet pipeline was again the fastest, while the all-Haiku pipeline, despite being the cheapest, took the longest because it wrote the most criteria and tests. Over both tasks, the all-Opus configuration cost $3.75 and the all-Haiku configuration $0.19.

### Limits of This Test
Each configuration was run once per task, on two small tasks with a clear description. With a single run per configuration, the differences in duration and in the number of tests partly reflect chance, as the two different timestamp decisions of the Opus planners show. A larger, less clearly described task, or one that requires more reasoning, may well show a quality difference between the models that these tasks did not reveal. The result is therefore best read as a recommendation to start small: begin with the cheapest model, check the result with your own acceptance checks, and move to a larger model only where these checks show a need.
