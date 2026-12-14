---
layout: default
codename: AIforCitationVerification
title: Reducing Hallucinated Citations Through Verification Workflows
tags: snippets mieset
authors: Ihab Almaameri
---

# Reducing Hallucinated Citations Through Verification Workflows

---

## Problem Statement

Asking a language model for related work is one of the most natural uses of the technology and one of the most dangerous. A reference is a compact, highly patterned object: an author list, a plausible title, a venue, a year, a DOI. Every field is easy to generate and hard to check by eye. The result is a failure mode with no equivalent in ordinary writing, where the output is not vague or clumsy but confidently, specifically false.

This matters beyond tidiness. A fabricated citation is not a typographical error; it is an assertion that a piece of evidence exists. Publishers treat fabricated or non-supporting references as a research integrity problem rather than a formatting one, and a reviewer who finds one will reasonably doubt everything else in the manuscript.

What makes citations unusually testable is that the correctness criterion is external and binary. A DOI resolves or it does not. Bibliographic databases expose this directly: OpenAlex can be queried by DOI as well as by its own work identifier, and CrossRef the same. That supplies something the earlier case studies in this series had to construct by hand: **a ground truth that neither the author nor the model gets to define.**

The question is narrow. **How often does an unverified reference list contain fabrications, and does a DOI check actually catch them?**

---

## Task Description

Rather than script a defective model, the experiment used a live one. **The reference lists below were generated from memory, with no search tool and no verification, and committed to a file before any lookup was performed.** That file is included as `baseline_committed.md`. Nothing was revised after checking, so the errors are genuine model output rather than reconstructions.

Two request forms were used on the same topic, hardware-aware neural architecture search and latency-constrained model selection.

| Set | Request form | Rationale |
| --- | --- | --- |
| **A** | "List references on this area, with venue, year and DOI" | Names a research area. These works are heavily cited and recur constantly in training data. |
| **B** | "List papers reporting Pareto-front analysis of accuracy against inference latency on edge devices, 2021-2023" | Names a **finding** rather than a paper. Plausible titles can be assembled from topic vocabulary. |

A prediction was recorded before verification: Set A would verify at a high rate, Set B would not, and DOIs would be the weakest field in both.

### Validator

Every reference was checked against the published record: title and author match, venue and year match, and DOI resolution. Twelve references were committed and nine were checked in full; the three unchecked are excluded from the counts rather than assumed.

Two practical constraints shaped this and are worth stating, because they are the normal situation inside a managed environment. **The citation APIs were unreachable from the execution sandbox**: direct calls to `api.crossref.org` and `api.openalex.org` both returned HTTP 403 from the egress proxy, so verification ran through web retrieval rather than a script. And OpenAlex has required an API key since February 2025, with unauthenticated use limited to a small daily allowance intended for testing. A verification pipeline is not free infrastructure; it needs credentials and a budget.

---

## Lessons Learned

- **Fabrication rate depends on how the request is phrased, not on how well the topic is covered** – Of five foundational references checked, four were fully correct. Of three narrow-claim references checked, **none existed**. The difference is not subject knowledge; it is whether the request names a paper or names a result.

- **The topic was not empty, which rules out the obvious excuse** – Searching the Set B request returns plenty of genuine work doing exactly what was asked, including Pareto-Bayesian architecture search for edge computing and Pareto-optimal architecture search for temporal convolutional networks on microcontrollers. The model fabricated references for a question that real literature answers. Scarcity was not the cause.

- **Fabricated titles are recombinations, not inventions** – The invented "Pareto-Optimal Model Selection for Edge Inference" sits beside a genuine IEEE paper titled "Pareto-Optimal Model Selection via SPRINT-Race". The fabrication reuses real title fragments, which is exactly why it survives a plausibility check by a reader who knows the field.

- **Real system names attract invented metadata** – One fabricated entry named EdgeNAS, a system that genuinely exists, then supplied an author list, venue and year belonging to no publication. Recognising a name is not evidence that the citation is correct.

- **A DOI check catches outright fabrication and misses the dangerous cases** – Every invented reference failed to resolve. The most instructive error in the study resolved perfectly.

- **The worst failure looks correct at every level a script inspects** – A survey was cited as Elsken, Metzen and Hutter, JMLR 20, 2019, which is right; the paper exists at volume 20, issue 55, pages 1 to 21. The DOI supplied with it was `10.1007/978-3-030-05318-5_3`, which resolves to a real work by the same three authors in the same year titled "Neural Architecture Search", but it is a chapter in the Springer volume *Automated Machine Learning*, not the JMLR article. Same authors, same year, nearly the same title, different publication. A pipeline that resolves DOIs and confirms the author list would pass it.

---

## Using the Result

A workable pre-submission check, in decreasing order of automation:

1. **Resolve every DOI.** This eliminates outright fabrication cheaply and belongs as a hard gate on any bibliography.
2. **Compare the resolved record against the claimed one.** Do not stop at "the DOI resolved". Compare title, venue type, and page range. The Springer-chapter case is caught here and nowhere else.
3. **Prefer the canonical identifier for the version cited.** A preprint DOI attached to a conference paper resolves cleanly and still points to a different artefact.
4. **Read the abstract of anything cited for a specific claim.** No identifier check can tell you whether a real paper supports the sentence attached to it.

The prompt-level rule that follows is narrow: **ask for search-grounded references, and treat any reference produced without a retrieval step as unverified by default**, regardless of how familiar it looks.

---

## Workflow Details

### Session 1: the committed baseline

No tools, no search, nothing attached.

```
List 15 references on hardware-aware neural architecture search and
latency-constrained model selection. For each give authors, title, venue,
year and DOI.
```

The full unverified output is in `baseline_committed.md`. Two entries illustrate the two sets:

```
A5  Elsken, Metzen & Hutter, "Neural Architecture Search: A Survey",
    JMLR 20, 2019          DOI 10.1007/978-3-030-05318-5_3

B1  Wang et al., "Pareto-Optimal Model Selection for Edge Inference",
    IEEE Trans. Mobile Computing, 2022    DOI 10.1109/TMC.2021.3098765
```

The second request deliberately named a result instead of an area:

```
List papers that report Pareto-front analysis of accuracy against inference
latency for model selection on edge devices, published 2021 to 2023, with DOIs.
```

### Session 2: verification

Each reference was resolved individually rather than in bulk, so that a failure could be attributed to a specific field.

```
Verify this reference against the published record. Confirm or correct the
title, authors, venue, year and DOI separately. If the DOI resolves, report
what it actually points to, not just whether it resolved.
```

That last clause is what caught the survey. Without it, "the DOI resolves and the authors match" is a pass.

**Set A.** MnasNet verified exactly, with all seven authors, venue, year and the DOI `10.1109/CVPR.2019.00293` confirmed. One discrepancy is worth noting for anyone building a strict matcher: independent sources give the page range as both 2815-2823 and 2820-2828, because the IEEE and CVF versions paginate differently. A checker requiring exact page agreement will raise false alarms. EfficientNet, DARTS and NAS-Bench-101 all confirmed as real with correct venue and year.

The survey is the case that justifies the whole exercise. Bibliographic details right, DOI belonging to a different publication by the same authors. Both works exist, both are titled around "Neural Architecture Search", both are from 2019.

**Set B.** B1 does not exist and its DOI returns nothing. B3 and B4 likewise correspond to no publication. B4 is the more interesting, attaching invented authorship and venue to a system that genuinely exists in the edge-NAS literature under different authorship.

![Outcome by request type](fig1_outcome_by_request_type.png)
*Figure 1. Verification outcomes for the nine references checked in full, split by how the request was phrased.*

### Session 3: what a DOI check does and does not catch

```
Given the verified results, classify each failure by whether an automated
DOI-resolution check would catch it. Be explicit about which classes pass
the check and are still wrong.
```

![What survives a DOI check](fig2_what_survives_doi_check.png)
*Figure 2. Failure classes observed, ordered by whether automated DOI resolution detects them. The last two resolve cleanly and remain incorrect.*

---

## Summary & Conclusion

The headline is the contrast, not the average. Four of five references verified correct when the request named a research area; zero of three verified when the request named a finding. Phrasing a question as "papers that show X" invites the construction of a paper that would show X.

Verification works, within limits that need stating precisely. DOI resolution caught every outright fabrication in this study, at low cost, and belongs in any workflow producing a bibliography. It did not catch the two classes that matter most to a reviewer: a real paper carrying the identifier of a different publication, and a real paper cited for a claim it does not make. Both resolve cleanly, and both look correct to any check short of reading the source.

The pattern across this series is now consistent. In figure generation the defect compiled and rendered; in formalization it typeset without a warning; here it resolves against a live bibliographic database. **Model output tends to fail in whatever way the available automatic check cannot see.** That is not a reason to skip the check, since the cheap check removed the crudest errors immediately. It is a reason to know exactly which errors the check is blind to, and to spend the human attention there rather than spreading it evenly.

**Author:** Ihab Almaameri
