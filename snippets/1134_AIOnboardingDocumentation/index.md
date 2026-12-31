---
layout: default
codename: AIOnboardingDocumentation
title: "Letting AI Write the Onboarding Guide: How Accurate Is AI-written Documentation of Existing Code?"
tags: snippets mieset
authors: Charaf Mohamad
---

# Letting AI Write the Onboarding Guide: How Accurate Is AI-written Documentation of Existing Code?
---
## Problem Statement
In many small and medium-sized companies, an important piece of software is understood by exactly one person: the engineer who wrote it. The code works, but the documentation is thin, outdated or missing, and the knowledge of how the parts fit together lives in that person's head. When a new colleague joins, or when the author leaves, the company pays for it with weeks of reading code and asking questions. Writing good documentation is exactly the kind of work that is always postponed, because it takes days and brings no new features. AI coding assistants can read a whole code base in minutes and write a readable overview of it, so it is tempting to let them write the onboarding guide. The danger is obvious: a guide that sounds confident but contains wrong details is worse than no guide, because a newcomer has no way of knowing which sentences to trust. Before a company relies on such documentation, it needs to know how accurate it really is, what kinds of mistakes it contains, and how those mistakes can be found without the author re-reading everything. In this case study, we highlight the following question: How accurate is onboarding documentation that AI writes for an existing, non-trivial code base, and what is the most efficient way to check it?

## Task Description
The test object was a real system of my own: DACE, a ROS 2 system that lets a team of ground robots explore an unknown building together, which I developed for my BSc thesis. ROS 2 (Robot Operating System 2) is a widely used open-source framework in which a robot's software consists of small programs (*nodes*) that exchange messages over named channels (*topics*). The details of the system are not important for this case study; what matters is that it is a realistic code base of about 14,000 lines of C++ and Python in five packages of my own (plus a modified copy of an open-source mapping library), with configuration files, launch files and an evaluation framework, and that its central algorithm, a decentralised auction in which the robots agree on who explores where, is not trivial to explain.

I gave the same request to three Claude models – Haiku 5.5 (small), Sonnet 5.5 (mid-sized) and Opus 5.5 (large) – each working in its own copy of the repository in Claude Code:

> *"A new engineer is joining the project next week and has never seen the code. Write onboarding documentation for them [...]. Cover: 1. What the system does. 2. The packages and what each one contains. 3. The nodes, the topics and messages they use, and how data flows between them. 4. How the coordination (the auction) works step by step, including how robots join, leave or fail. 5. The most important parameters and their default values. 6. How to build it, run a simulation and run an evaluation. 7. Known limitations or pitfalls. [...] Base everything on the repository and do not invent details. Length: 1,500 to 2,500 words."*

Each model wrote the guide twice: once with exactly this request, and once with an additional rule: *"For every technical statement (names, numbers, default values, behaviour), add a reference to the file it comes from, with the line number where possible."* This tests whether forcing the AI to point to its sources makes the documentation more accurate.

Checking six documents of about 2,300 words each by hand would have taken me days, which defeats the purpose. The checking was therefore done in two layers:

| Layer | Who | What |
|---|---|---|
| 1. Claim-by-claim check | A separate Claude session (Opus) per document, which had not written any of the documents | Splits the document into individual factual claims, checks each one against the original repository and records a verdict with the file and line as evidence |
| 2. Spot check | Me | Re-checking every claim judged *wrong*, a random sample of claims judged *correct*, and every repository problem that a document reported |

| Tool | Description |
|--------|-------------|
| Claude Code | Anthropic's AI coding tool; each document and each check was a separate session with access to the repository |
| Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 | The small, mid-sized and large Claude model (referred to below as Haiku, Sonnet and Opus) |
| DACE repository | The code base being documented (ROS 2, C++ and Python, about 14,000 lines plus a modified open-source mapping library) |

---
## Lessons Learned
- **AI-written documentation of existing code can be remarkably accurate** – across the six documents, the checker found 1,230 checkable claims. 1,192 of them (97 %) were correct, 35 were partly correct and only 3 were wrong; not a single claim was invented. The best document (Sonnet with references) had 190 claims, all correct. For a newcomer, these guides would have been a solid starting point rather than a risk.
- **The mistakes are subtle, not invented** – none of the errors was a made-up function or a wrong file name. They were almost all about conditions and exceptions: a behaviour described as always happening that only happens when a certain setting is switched on, a default value from the configuration file confused with the default in the code, or one of two similar rules in the same file applied to the wrong situation. These are exactly the details that a newcomer cannot spot and that cost the most time later.
- **Asking for references did not make the documents more accurate, but it made them checkable** – the documents with references were not consistently better than those without (Haiku and Sonnet improved slightly, Opus became slightly worse). What changed was the checking effort: with a file and line number next to a statement, verifying it takes seconds. The references themselves were not perfect: between 1 % and 3 % pointed to the wrong place, and between 4 % and 7 % of the claims had none.
- **The model mattered less than expected** – even the smallest model, Haiku, produced a usable guide with 94 % correct claims. Sonnet was the most accurate in both conditions, and its referenced version had no inaccurate claim at all. All documents covered at least 14 of 15 key facts that I had defined from the code beforehand.
- **AI documentation also finds problems in the code** – in the section on limitations, the documents reported real inconsistencies that are easy to overlook: an example in the evaluation README that refers to an experiment file that does not exist, a launch file (the file that starts the robot's programs together) that prepares the exploration nodes but never actually starts them, robot names that are compared as text (so that `robot10` ranks below `robot2`), core logic without unit tests, and package descriptions still reading "TODO". Each of these was confirmed in the code. A documentation run is, at the same time, a free review of the repository.
- **An AI checker is a useful first filter, but not the final authority** – the checker was strict and found subtle issues, such as a claim that was correct for the configuration file but not for the code. However, two checker sessions judged two almost identical statements differently (one as correct, one as partly correct). Every claim judged wrong, and a random sample of claims judged correct, still had to be confirmed by a person; in this test, all of these spot checks agreed with the checker.

---
## Using the Result

1. Give the AI the whole repository and a clear list of what the documentation must cover, including "known limitations or pitfalls".
2. Ask for a file and line reference for every technical statement. It does not guarantee accuracy, but it makes every claim quick to check.
3. Let a separate AI session check the document claim by claim against the code and list every claim it considers partly correct or wrong, with evidence.
4. Have the person who knows the system read only the flagged claims and the limitations section, instead of the whole document.
5. Pay special attention to statements about conditions, exceptions and default values, which is where the remaining mistakes were.
6. Treat the "limitations" section as a to-do list for the code: confirm each point and fix what is worth fixing.
7. Regenerate the documentation when the code changes significantly; at a few minutes per run, it costs far less than keeping a manual document up to date.

---
## Workflow Details

### The Six Documents
Each model received its own clean copy of the repository and worked on its own. All six runs produced a complete guide covering the seven requested topics, between about 2,240 and 2,590 words long, including diagrams of the data flow between the nodes, tables of the messages and parameters, and step-by-step descriptions of the auction:

| Document | Duration | Tokens used | Claims checked | References in the text |
|---|---|---|---|---|
| Haiku | 4.7 min | about 234,000 | 220 | – |
| Sonnet | 5.5 min | about 238,000 | 200 | – |
| Opus | 4.0 min | about 231,000 | 206 | – |
| Haiku with references | 5.5 min | about 277,000 | 197 | 109 |
| Sonnet with references | 2.7 min | about 294,000 | 190 | 178 |
| Opus with references | 6.0 min | about 260,000 | 217 | 133 |

Tokens are the units in which AI usage is measured; most of them were used for reading the code. Requiring references increased the usage by about 10 to 25 %.

To give an impression of the quality, here is the data-flow diagram from the smallest model's document, which matches the code:

```text
Nav2 global costmap (global_costmap/costmap, _updates)
   │
   ▼
frontier_detection ── centroids (FrontierData) ──▶ frontier_selection
                                                      │  scores frontiers: info gain,
                                                      │  path cost, claim penalty
                                                      ▼
                                              auction_data (AuctionData)
                                                      │
                                                      ▼
   /peer_heartbeat ◀──▶ frontier_auction ◀──▶ /frontier_bids (every robot)
                             │
                             ▼ best_frontier (PoseStamped)
                      frontier_goal_sender ──▶ Nav2 navigate_to_pose
                             │
                             └──▶ /active_frontier (claim, every 1 s)
```

All six documents, together with the complete claim lists of the checker, are in the `files` folder next to this document.

### How the Claims Were Checked
For each document, a separate Claude session (Opus) received the document and the path to the original repository with the following instructions: extract every checkable factual claim (names of packages, nodes, files, topics, messages, parameters and commands; numbers and default values; described behaviour; procedures such as building and running), split compound sentences, skip opinions and general advice, and judge each claim as **correct**, **partly correct**, **wrong** or **unsupported**, always with the file and line numbers as evidence. For the documents with references, the checker also judged whether each reference actually pointed to a place that supports the claim. A checker session took between 4.6 and 7.4 minutes per document.

I then checked:
- all 3 claims judged wrong – all three verdicts were confirmed by the code;
- 30 randomly chosen claims judged correct, drawn from all six documents – all 30 were indeed correct;
- every repository problem I quote in this case study – all were confirmed.

### Results

| Document | Claims | Correct | Partly correct | Wrong | Unsupported | Share correct |
|---|---|---|---|---|---|---|
| Haiku | 220 | 207 | 11 | 2 | 0 | 94.1 % |
| Sonnet | 200 | 198 | 2 | 0 | 0 | 99.0 % |
| Opus | 206 | 201 | 5 | 0 | 0 | 97.6 % |
| Haiku with references | 197 | 188 | 8 | 1 | 0 | 95.4 % |
| Sonnet with references | 190 | 190 | 0 | 0 | 0 | 100 % |
| Opus with references | 217 | 208 | 9 | 0 | 0 | 95.9 % |
| **Total** | **1,230** | **1,192** | **35** | **3** | **0** | **96.9 %** |

![Number of partly correct and wrong claims per document](image/inaccurate_claims.png)

By type of claim, names were inaccurate in 7 of 263 cases (2.7 %), numbers and default values in 4 of 266 (1.5 %), descriptions of behaviour in 23 of 618 (3.7 %) and procedures in 4 of 83 (4.8 %). The more a statement explains *how* or *when* something happens, the more likely it is to be slightly off.

The quality of the references in the three documents that had to provide them:

| Document | Reference correct | Reference points to the wrong place | No reference |
|---|---|---|---|
| Haiku with references | 178 | 5 | 14 |
| Sonnet with references | 180 | 2 | 8 |
| Opus with references | 197 | 5 | 15 |

Most wrong references were off by a few lines, for example citing lines 14–17 of a file for a message that is declared on line 18.

To check that the documents did not leave out anything important, I listed 15 key facts about DACE from the code before reading them (among others: how the auction rounds are derived from a shared clock, how robots join and how a failed robot is detected, how the robots' "claims" on areas are calculated and which claim has priority, the alternative coordination method used as a baseline, and how the evaluation is run). I checked this with a simple keyword script (included in the `files` folder). Sonnet and Opus covered all 15 in both conditions; Haiku covered 14 in both, leaving out that the expected information gain of a frontier is calculated by casting rays into unknown space.

### What the Mistakes Looked Like
The three wrong claims illustrate the typical kind of error:

- **Two similar rules mixed up.** Haiku wrote that when two robots claim the same area, *"priority goes to a robot continuing its target, then the higher score, then the larger robot_id"*. That rule exists in the code, but it decides a different situation (two robots winning the same auction round). For overlapping claims, the code gives priority to the *older* claim, with the robot name only breaking near-ties.
- **The wrong condition.** Haiku's referenced document stated that *"a region that reaches unknown space falls back to straight-line distance"*. The code does use a straight-line fallback, but only when the claimed point is not on the robot's own map at all – a different and much rarer case.
- **The wrong file.** Haiku correctly noticed that an example experiment mentioned in a README does not exist, but named the main README, while the example actually appears in the README of the evaluation package.

The partly correct claims were mostly missing conditions. For example, several documents described topics as shared between all robots, while the code only shares them when the setting `multi_robot_aware` is switched on (it is on in the shipped configuration file, but off by default in the code), or described every aborted navigation goal as blacklisted, while the code treats one kind of abort as an interruption and gives coordinate-transform errors a few retries before blacklisting. A newcomer who reads only the documentation would not notice these, but they matter when debugging.

### What the Documents Found in the Code
The "Known limitations or pitfalls" sections were the most surprising part. Besides general advice, they contained concrete findings that I confirmed in the repository:

| Finding | Reported by |
|---|---|
| The evaluation README uses an experiment `world3_smoke` as an example, but no such experiment file exists | Five of the six documents (all except Haiku with references) |
| The simulation launch file prepares the exploration nodes but never adds them, so exploration must be started separately | Haiku, Sonnet, Opus, Opus with references |
| Robot names are compared as text when breaking ties, so `robot10` ranks below `robot2` | Haiku, Sonnet, Haiku with references, Opus with references |
| The round scheduling and claim logic have no unit tests | Sonnet, Opus, Sonnet with references, Opus with references |
| Many parameters have different defaults in the code than in the configuration file; without the file, for example, the robots do not share their claims | Haiku, Opus, Haiku with references, Opus with references |
| A message type and the program that used it are left over from an earlier design | Haiku, Haiku with references, Opus with references |
| Package descriptions still read "TODO" | Sonnet, Haiku with references, Opus with references |

None of these breaks the system as it is used, but each of them would have cost a newcomer time, and several are worth fixing. In effect, writing the documentation also produced a short code review.

### Why Not Just Trust the Checker?
The checker was strict, but it was another AI judging AI output, so I treated it as a filter rather than a verdict. Two observations support this. First, the checker sessions were not fully consistent with each other: Sonnet's document stated that the goal sender broadcasts the robot's claim once the navigation goal is accepted and repeats it every second, and the checker judged this correct; the Opus document with references said almost the same, and its checker judged it partly correct, pointing out that the repeated broadcast can start slightly before the acceptance. Both readings are defensible, which shows that the boundary between "correct" and "partly correct" is a matter of judgement. Second, a checker can only confirm what is in the code; whether the documentation explains the system *in the right order and with the right emphasis* for a newcomer is a question for the person who knows the system. The efficient division of work is therefore: the AI writes, a second AI session checks every claim against the code, and the author reads only what was flagged plus the limitations section.

### Limits of This Test
Each document was written once per model and condition, so small differences between the models, such as Sonnet's slightly higher accuracy, may be partly due to chance. The code base was well structured, with descriptive names and many explanatory comments, which certainly helped the AI; poorly commented legacy code is likely to produce more mistakes. The repository also contained a README written by me, which the documents could build on. Finally, the check covered factual accuracy against the code, not whether the documentation is the most helpful possible introduction for a new engineer.
