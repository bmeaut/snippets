---
layout: default
codename: AIAgentPipelineHowTo
title: "Building an AI Software Team: Automating a Planner, Executor and Tester Pipeline with Claude Code"
tags: snippets mieset
authors: Charaf Mohamad
---

# Building an AI Software Team: Automating a Planner, Executor and Tester Pipeline with Claude Code
---
## Problem Statement
Many small and medium-sized companies have tasks that are too small to justify a software project but too annoying to keep doing by hand: a log file that has to be cleaned every week, a spreadsheet that has to be converted before it can be imported, a report that is assembled from the same three exports every month. AI coding assistants can now write such tools, but when they are used as a single chat, the person in front of the screen still has to do most of the managing: explain the task, check the code, ask for tests, notice when something was forgotten, and repeat. A different approach is to let the AI organise itself like a small team, in which a manager hands the work to specialists that each have one clear job: one agent plans, one writes the code, and one writes the tests without looking at the code, so that its tests are an independent check. Claude Code, Anthropic's coding tool, supports this directly through so-called subagents. For a company without software developers, the open questions are how much effort such a setup takes, what it actually does when it runs, and how far its result can be trusted. In this case study, we highlight the following question: How can a small company set up an automated AI pipeline with a manager, a planner, an executor and a tester, and what does such a pipeline deliver on a simple, realistic task?

## Task Description
The goal was to build the pipeline step by step, run it on a simple example task without any human input, and then give it a change request, as would happen in real life a few weeks later.

The pipeline consists of four roles. In Claude Code, the main session (the one you type into) acts as the manager, which I call the *orchestrator*. The other three are *subagents*: separate AI assistants that the orchestrator can call, each with its own instructions, its own list of allowed tools and its own AI model.

| Role | Model | Job |
|---|---|---|
| Orchestrator | Opus 5.5 | Runs the workflow, calls the other agents, runs the tests, decides who has to fix a failure, keeps a log and writes a final report. Writes no code itself. |
| Planner | Opus 5.5 | Turns the task into a precise specification (a document that says exactly what the tool must do) with numbered success criteria. Writes no code. |
| Executor | Sonnet 5.5 | Writes the code from the specification. Writes no tests. |
| Tester | Sonnet 5.5 | Writes automated tests from the specification only, without looking at the code. |

The larger model (Opus) was used for the roles that make decisions, and the mid-sized model (Sonnet) for the roles that produce code. Whether this split is worth its price is a separate question that is not covered here.

The example task was a typical small chore in a production company: a Python tool that cleans a messy machine log and writes a summary for the weekly production meeting. The log is a CSV file (a plain text table that any spreadsheet program can open) with a timestamp, a machine name, a temperature with its unit, a pressure and a status (OK, WARN or FAULT). I wrote a sample log of 62 rows and deliberately put the usual problems into it: missing values, stray spaces, two duplicated rows, one machine reporting in Fahrenheit instead of Celsius, malformed timestamps, and impossible sensor values such as 999 °C or a negative pressure.

| Tool | Description |
|--------|-------------|
| Claude Code | Anthropic's AI coding tool. It runs as a desktop app, in a terminal or in an editor, and supports subagents |
| Python + pytest | Language of the generated tool, and the standard tool for running automated tests in Python |
| Markdown files | The task, the specification, the log and the final report are all plain text files that anyone can open |

---
## Lessons Learned
- **The setup is four short text files, not a software project** – the whole pipeline is defined by one instruction file for the orchestrator (about 50 lines) and one file per subagent (10 to 20 lines each). No programming is needed to set it up, and the same files can be reused for the next task.
- **A strict division of labour makes the work checkable** – because the executor and the tester both worked only from the specification, and neither saw the other's work, a passing test means that two independent readings of the specification agree. In the first run, the specification contained 27 success criteria, the tester wrote 108 tests, and all of them passed on the first attempt.
- **Passing on the first attempt proves less than it seems** – the orchestrator itself pointed this out in its final report: if the specification is wrong, the code and the tests are wrong in the same way, and the tests still pass. This is why the orchestrator also recounted the dropped rows by hand and recalculated the statistics separately, and why you should run your own check on the result.
- **The planner makes decisions on your behalf, and writes them down** – the task said timestamps are "normally" in one format. The planner decided to accept a slightly different spelling (`2026/11/23 09:00`) and listed this, along with eight other choices, in a "Decisions" section of the specification. These decisions are exactly what a human should read, since they change the result (here, whether one row is kept or dropped).
- **"Do not look at the code" is an instruction, not a lock** – Claude Code can limit which *tools* an agent may use (for example, reading or writing files), but not which *folders* it may read. The tester's independence therefore rests on its instructions. It never opened the code, but in the change request it ran its tests against the finished code and adjusted two of its own test rows after they failed. This is only visible in the detailed log.
- **A change request goes through the same process as the original task** – when asked to support semicolon-separated files with decimal commas, the pipeline updated the specification, extended the code and added 70 new tests, while all 108 old tests kept passing. The orchestrator also confirmed that the old output did not change by a single character.
- **The final report is the most valuable output for a non-programmer** – it lists every step, every agent call, every failure and every open doubt in plain language. In the first run it listed nine open issues, such as files with an unusual text encoding, that a human can decide on without reading any code.

---
## Using the Result

1. Install Claude Code and open the project folder in it (see *Setting Up Claude Code* below). A paid Claude plan is required.
2. Write the task as a short Markdown file: what the input looks like, what the tool must do, and the constraints. Put a realistic sample file with the typical problems next to it.
3. Create the three agent files in `.claude/agents/` and the orchestrator's instructions in `CLAUDE.md`. All files used in this case study are in the `files` folder next to this document and can be copied and adapted: move the three files from `files/agents/` into `.claude/agents/` in your project, and `CLAUDE.md` into the project folder itself.
4. Start the pipeline with a single instruction, for example *"Build the tool described in task.md."*, and let it run.
5. Read three things when it is done: the "Decisions" section of the specification, the open issues in the final report, and the output of the tool on your own sample file.
6. Check the result yourself with a few cases you know the answer to, independent of the tests the AI wrote.
7. For later changes, write a short change request file and give the pipeline the same kind of instruction; the specification, the code and the tests are then updated together.

---
## Workflow Details

### Setting Up Claude Code
Claude Code is available in several forms. The easiest for someone who has never used it is the Claude desktop app:

1. Install the Claude desktop app and sign in. Claude Code requires a paid plan (Pro, Max, Team or Enterprise).
2. Open the **Code** tab, choose **Local**, and select the project folder (here, a folder containing `task.md` and `data/sample_log.csv`).
3. Choose the model for the main session. This becomes the orchestrator's model.
4. Choose how much the AI may do without asking. Claude Code asks for permission before it edits files or runs commands, unless a more permissive mode is selected. For a pipeline that should run on its own, a mode that accepts file edits automatically is needed; for a first try, it is fine to stay in the default mode and approve each step.

The same pipeline can also be started from a terminal with a single command, which is useful for running it repeatedly or on a schedule:

```text
claude -p "Build the tool described in task.md." --model opus
```

Here `-p` means that Claude Code runs the instruction from start to finish without waiting for further input and then exits. In this case study, every run was started this way, and the full record of each run (every message, tool call and its cost) was saved to a file for evaluation.

### The Agent Files
A subagent is a Markdown file in the folder `.claude/agents/` inside the project. The file starts with a short header between two `---` lines, followed by the agent's instructions in plain language. The header has four fields:

| Field | Meaning |
|---|---|
| `name` | The name the orchestrator uses to call the agent |
| `description` | When the agent should be used; the orchestrator reads this to decide whom to call |
| `tools` | Which tools the agent may use, e.g. `Read`, `Write`, `Edit` for files, `Bash` for running commands |
| `model` | Which AI model the agent runs on, e.g. `opus`, `sonnet` or `haiku` |

The planner, for example, was defined like this:

```text
---
name: planner
description: Turns a task description into a precise, testable specification. Use for planning and for updating the specification when it is unclear or wrong.
tools: Read, Write, Edit, Glob, Grep
model: opus
---

You are the PLANNER. You write specifications; you never write implementation code or tests.

A separate executor implements your specification, and a separate tester writes tests from it
without ever seeing the code. The specification is therefore the only contract between them, so:

- Define the exact module layout, function names, signatures, return types and data formats.
- Define the behaviour for every edge case mentioned in the task, including error behaviour.
- End with a numbered list of measurable success criteria that can be turned directly into tests.
- Where the task leaves a decision open, make a reasonable choice and state it explicitly in a
  "Decisions" section.
```

The planner has no `Bash` tool, so it cannot run anything; it can only read and write documents. The executor's instructions say to follow the specification exactly, not to change it, and to report concerns instead of silently working around them. The tester's most important rule is: *"Never open, read or search any file in src/"* (the code folder), and to compute expected values from the specification rather than by running the code. Both were given `Bash` so that they can run Python. Agent files can also be created interactively by typing `/agents` in Claude Code.

### The Orchestrator's Instructions
The orchestrator's instructions are placed in a file called `CLAUDE.md` in the project folder. Claude Code reads this file automatically at the start of every session, so the main session knows that it is the manager. The file defines the folder layout (where the specification, the code, the tests and the reports go) and a fixed workflow:

1. **Plan:** the planner reads `task.md` and writes `specs/spec.md`.
2. **Build and test in parallel:** the executor and the tester are started at the same time, and each is given only the path to the specification, not the other's work.
3. **Run the tests:** the orchestrator runs all tests itself.
4. **Route failures:** for each failing test, the orchestrator reads the test, the specification and the code, and decides whose fault it is. If the code does not do what the specification says, it goes back to the executor; if the test does not match the specification, to the tester; if the specification is unclear, to the planner, after which both other agents are told what changed. At most three such fix rounds are allowed.
5. **Run the tool** on the sample file and check that the output looks sensible.
6. **Report:** write a final report with every step, every agent call, every failure and where it was sent, and all open issues.

After every step, the orchestrator adds a line to a running log, and it is told not to ask the user questions but to make reasonable decisions and record them. This last rule is what allows the pipeline to run unattended.

### Run 1: Building the Tool
The pipeline was started with the instruction *"Build the tool described in task.md."* and finished after 5.4 minutes, at an estimated cost of $1.71 (Claude Code reports an estimate at the end of every session, based on the published price of each model; with a subscription, this shows up as part of the usage limit instead).

| Step | Who | Outcome |
|---|---|---|
| 1 Plan | Planner | Specification of 498 lines: 6 code files, 8 reasons for dropping a row, 5 possible exit codes, 27 numbered success criteria, and the expected result on the sample (62 rows read, 54 kept, 8 dropped) |
| 2a Build | Executor | 408 lines of Python in 6 files; reported 3 gaps in the specification |
| 2b Test | Tester | 108 tests in 802 lines; did not open the code |
| 3 Test run | Orchestrator | 108 of 108 passed on the first attempt |
| 4 Fix rounds | – | none needed (0 of 3) |
| 5 Tool run | Orchestrator | 62 read, 54 kept, 8 dropped; input file unchanged |
| 6 Report | Orchestrator | Final report with 9 open issues |

Since no test failed, the routing step was never needed. What stood out was how much checking the orchestrator did on its own initiative. Before the code was even written, it recounted the problem rows in the sample by hand and confirmed the planner's expected result. After the tool had run, it recalculated the per-machine statistics with a separate script, checked a few conversions by hand (133.1 °F → 56.17 °C), and compared a checksum of the input file before and after the run to prove that the input had not been modified, which was one of the requirements of the task.

The summary report written by the tool looked like this (shortened):

| Machine | Measurements | Temp mean (°C) | Temp min (°C) | Temp max (°C) | WARN | FAULT |
|---|---:|---:|---:|---:|---:|---:|
| M1 | 16 | 66.16 | 58.00 | 74.70 | 2 | 1 |
| M2 | 18 | 44.38 | 40.50 | 48.60 | 0 | 1 |
| M3 | 20 | 63.65 | 55.44 | 74.56 | 3 | 1 |

The 8 dropped rows were 2 duplicates, 2 rows with a missing value, 1 malformed timestamp, 2 impossible temperatures and 1 negative pressure – exactly the problems planted in the sample, except for the timestamp written as `2026/11/23 09:00`, which the planner had decided to accept and convert.

The open issues in the final report were written for a human to decide on. Examples:

- a file in an unusual text encoding (not UTF-8) causes an unhandled error instead of a clear message, because the specification did not say what should happen;
- the cleaned file no longer contains the original temperature unit, since all values are now in Celsius;
- the tool can only be started with an extra setting (`PYTHONPATH=src`), because it is not installed as a package;
- *"Passing on the first run proves less than it seems"*: the tests and the code share any mistake in the specification.

### Run 2: A Change Request
To see how the pipeline handles a change to an existing tool, I wrote a short change request: some colleagues open the logs in a spreadsheet program set to a Hungarian or German locale, which saves them with semicolons between the columns and decimal commas instead of decimal points (`61,5` instead of `61.5`). The tool should recognise this format automatically, and the cleaned output should always use the original format. A semicolon version of the sample log was provided.

The pipeline was started again in the same folder with the instruction *"Implement the change request in change_request.md, following the same workflow as for task.md."*

It finished after 5.2 minutes at an estimated cost of $1.56, of which $1.26 was for the two Opus roles (orchestrator and planner) and $0.30 for the two Sonnet roles.

Before changing anything, the orchestrator ran the existing 108 tests to record the starting state, and it checked that the semicolon sample was a line-by-line translation of the original sample. From this it concluded that the cleaned output of both files should be identical down to the last character, and it asked the planner to make this a success criterion.

| Step | Who | Outcome |
|---|---|---|
| 0 Baseline | Orchestrator | 108 of 108 old tests pass; semicolon sample confirmed as a translation of the original |
| 1 Plan | Planner | Specification extended from 498 to 706 lines: a rule for detecting the format, rules for decimal commas, 8 new decisions and 14 new success criteria (28–41); criteria 1–27 unchanged |
| 2a Build | Executor | Changes in 4 of the 6 code files (408 → 453 lines); reported one gap in the specification |
| 2b Test | Tester | One new test file with 70 tests; the old tests were left untouched |
| 3 Test run | Orchestrator | 178 of 178 passed (108 old + 70 new) |
| 4 Fix rounds | – | none needed (0 of 3) |
| 5 Tool run | Orchestrator | Both sample files: 62 read, 54 kept, 8 dropped, with identical output; the output of the original sample is unchanged from run 1 |
| 6 Report | Orchestrator | Change-request section added to the final report, with 8 open issues |

Three details from this run are worth noting.

First, the planner was asked by the orchestrator to keep everything that already worked stable, and it did so by only *adding* to the specification. All earlier success criteria, error codes and the report format stayed the same, which is why the 108 old tests could be kept as they were and served as a safety net against breaking existing behaviour.

Second, the tester did not follow its role as strictly as in the first run. Because the executor had already finished, the tester ran its new tests against the finished code before reporting back. Two of its tests failed, and it changed the two test rows involved. The orchestrator noticed this in the log, checked the change against the specification and recorded in its report that the correction followed the specification and was *"not an adjustment to fit the code"*. In this case the tester was right, but the example shows why the orchestrator's check matters: a tester that adapts its tests to the code is no longer an independent check. The tester also reported "55 new tests", while 70 were actually collected; the orchestrator corrected the number in its report.

Third, the executor pointed out a gap that no test caught: the format is detected from the very first line of the file, so a semicolon file that starts with an empty line is misread and rejected. The orchestrator reproduced the problem with a test file of its own, but did not start a fix round, because no test failed and the specification did not cover the case. Instead, it listed the problem as the first open issue, together with a suggested fix. As the most important follow-up, it noted that spreadsheet exports in a Hungarian or German locale are often saved in an older Windows text encoding rather than UTF-8, which the tool still cannot read – an issue it had already raised in the first run, and which the change request makes more likely to occur in practice.

### Checking the Result Independently
Every pipeline checks itself with the tests its own tester wrote. To check the result from the outside, I wrote a separate set of acceptance checks from the task description alone and ran them against the finished tool through the same command a user would type.

| # | Check | After run 1 | After run 2 |
|---|---|---|---|
| 1 | The tool runs on the sample log without errors | ✓ | ✓ |
| 2 | The original input file is not modified | ✓ | ✓ |
| 3 | No duplicate rows remain in the cleaned output | ✓ | ✓ |
| 4 | Fahrenheit temperatures are converted to Celsius | ✓ | ✓ |
| 5 | The report contains per-machine statistics with WARN and FAULT counts | ✓ | ✓ |
| 6 | Files with only a header, with only invalid rows, or with a missing column do not crash the tool | ✓ | ✓ |
| 7 | Temperatures are converted *before* the plausibility check (400 °F = 204 °C is dropped; −40 °F and 212 °F are kept) | ✓ | ✓ |
| 8 | A file that does not exist leads to a clear error message, not a crash | ✓ | ✓ |
| 9 | A log with 100,000 rows is processed in under 10 seconds | ✓ (1.4 s) | ✓ (1.5 s) |
| 10 | The semicolon sample gives exactly the same cleaned file and report as the original sample | – | ✓ |
| 11 | The cleaned output uses commas and decimal points | – | ✓ |
| 12 | Decimal commas with surrounding spaces (` 4,38 `) are read correctly | – | ✓ |

All checks passed. One case revealed a decision that a user might not expect: in a semicolon file, a value written with a decimal *point* (`61.5`) is not accepted but dropped as an invalid number. This is consistent with the specification, which treats a file as either one format or the other, but it is the kind of rule that should be confirmed with the colleagues who actually produce these files.

### Limits of This Test
The example task was small and clearly described, and the pipeline was run once per task. On a larger task, or one with a less precise description, failures are more likely, and the routing step, which was not needed here, becomes important; three fix rounds may then not be enough. The separation between executor and tester relies on instructions, not on technical barriers, and the logs show that it is not always followed to the letter. Finally, the pipeline's own tests, however many, are no replacement for a few checks written by someone who knows what the result should be.
