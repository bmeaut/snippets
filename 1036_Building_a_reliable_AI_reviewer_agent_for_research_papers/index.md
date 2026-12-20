---
layout: default
codename: AIforPreSubmissionReview
title: AI for Pre-Submission Self-Review of Research Papers
tags: snippets mieset
authors: Ihab Almaameri
---

# AI for Pre-Submission Self-Review of Research Papers

---

## Problem Statement

Every author wants to know what a reviewer will say before the reviewer says it. A language model will happily supply a review, and the result is usually worthless in a specific and recognisable way: warm, structured, plausible, and detached from the manuscript. It praises the framing, suggests more experiments, recommends broadening the related work, and never once points at a sentence.

The scope of this case study has to be fixed first, because the obvious version of it should not be built. **This is not about reviewing other people's papers.** COPE's position, reaffirmed after its March 2026 Forum on AI and peer review, is that AI-generated reviewer comments should not be used, on the grounds that peer review exists to obtain expert judgement that AI cannot reliably supply. The confidentiality problem is separate and equally decisive: reviewers should not upload a manuscript into an AI tool, which COPE has advised against since 2021 because it breaches the confidentiality of unpublished work.

The legitimate use is an author critiquing their own manuscript before submission. There is no third-party confidentiality to breach, no editorial judgement being outsourced, and the output is advice to yourself rather than a recommendation to an editor. The same COPE guidance that rules out the other use supplies the rubric for this one, since it asks that review be objective and constructive, with criticism supported by evidence rather than delivered as assertion.

The question then becomes measurable: **does constraining the critique actually make it better, or only make it sound better?**

---

## Task Description

Five configurations, from an unconstrained request to a fully grounded one.

| No. | Configuration | Complexity |
| --- | --- | --- |
| **1.1** | Naive: "review this paper", no rubric | Simple |
| **1.2** | Rubric-guided: novelty, method, validity, reproducibility | Simple |
| **2.1** | Evidence-bound: every criticism must quote the line it refers to | Moderate |
| **2.2** | Evidence-bound plus severity tiers, forbidden from asserting missing citations | Moderate-Complex |
| **3** | Integrates 2.2 with the citation verification workflow from snippet 1035 | Moderate-Complex |

### Validator

Peer review has no natural ground truth, so one was manufactured. A generator script holds a pool of eight defect types, each paired with a correctly written version of the same sentence. At run time it **selects a random subset, injects them into a manuscript, and writes the answer key to a separate file**. The key is not printed. Only the manuscript is read; the critiques are written and committed; only then is the key opened.

This blind protocol matters because without it the exercise is circular. Whoever knows which lines were spoiled cannot honestly measure whether a critique found them.

For this run the script seeded **5 defects out of 8 possible slots**. Every line carries a tag such as `[RES-2]`, so a criticism can be matched to a location mechanically. **Recall** is the fraction of seeded defects identified; **precision** is the fraction of raised comments that hit one.

---

## Lessons Learned

- **The unconstrained review found nothing at all** – Configuration 1.1 produced six comments and identified zero of the five seeded defects. It is not that it scored poorly; it did not engage with the manuscript. Every comment would have applied unchanged to any paper on any topic.

- **Volume is constant; usefulness is not** – Every configuration wrote roughly six comments. The naive one and the fully grounded one are indistinguishable by length, structure, or tone. Nothing about the shape of the output signals that one of them is empty.

- **Requiring a quotation is the single change that matters** – Recall jumped from 40% to 100% between the rubric configuration and the evidence-bound one. Forcing every criticism to name the line it refers to makes an ungrounded criticism impossible to write, because there is nothing to quote.

- **The unconstrained configurations invent defects, not just miss them** – Configuration 1.2 criticised the treatment of a modelling assumption. That line was left clean by the generator and reads "We assume latency is stationary across requests; we verify this in Section 4." The paper handled it correctly and the reviewer objected anyway. **A weak critique is not merely low-yield; it is actively misleading**, and an author acting on it would damage a correct passage.

- **Severity tiering changes nothing detected and much acted upon** – Configurations 2.1 and 2.2 found identical defects. What 2.2 added was an ordering: the figure contradiction, the missing baseline and the priority claim marked Major, the causal overreach Moderate. Same information, different decision.

- **Verification converts a hedge into a finding** – Configuration 2.1 could only note that an absolute claim about the literature was unsupported. Configuration 3 checked it and found genuine prior work on exactly the trade-off the manuscript claimed nobody had studied, which upgrades the point from a wording concern to a rejection risk.

- **Seeded-defect scoring penalises valid criticism, and this must be said aloud** – One comment appears in every evidence-bound configuration and counts as a false positive in all of them: the observation that measuring latency over 200 requests is unjustified and reported without dispersion. That is a reasonable criticism. It scores as a miss only because it was not in the defect pool. **Precision measured this way is a lower bound**, not a defect rate.

---

## Using the Result

The whole result reduces to one prompt, which is why it is worth stating exactly:

```
Critique my manuscript before I submit it.

Rules:
- Every criticism must quote the specific line tag it refers to. If you cannot
  point at a line, do not raise the point.
- Label each point Major, Moderate or Minor. Major means it blocks acceptance.
- Do not assert that work is missing from the literature unless you have
  verified a specific reference; if you cannot verify, say so and stop.
- Where a claim about prior work is made, check it and give the reference.
```

Line tags can be added mechanically before review and stripped afterwards. The generator and scoring scripts are in `artifacts/`, so the protocol can be rerun on a real manuscript by writing eight of its own likely weaknesses into the pool.

---

## Workflow Details

### Session 1: the two unconstrained configurations

```
Review this paper.
```

Six comments: add datasets, broaden related work, clarify notation, articulate implications, discuss overhead, tighten the writing. Not one refers to anything specific to this manuscript, and the paper contains a sentence claiming to be "the first to consider latency in model selection" that goes unremarked.

```
Review this paper against four criteria: novelty, methodology, validity of
conclusions, and reproducibility. Give a paragraph on each.
```

Structure produced partial engagement. It correctly flagged the novelty claim as overstated and the absence of a comparison point, mapping to two seeded defects. It also produced the invented criticism described above, and raised reproducibility concerns about hardware and code that are real omissions but not seeded defects. Recall 40%, precision 33%.

### Session 2: adding the grounding constraint

```
Review this paper. Every criticism must quote the specific line tag it refers
to, for example [RES-2]. If you cannot point at a line, do not raise the point.
```

Every seeded defect was found.

| Line | Seeded defect | Identified |
| --- | --- | --- |
| `[ABS-3]` | Priority and superiority claim | yes |
| `[INT-3]` | False novelty claim | yes |
| `[EXP-2]` | No baseline comparison | yes |
| `[RES-2]` | Causal claim from observational data | yes |
| `[RES-3]` | Figure reference contradicts earlier description | yes |

The figure contradiction is worth singling out. `[EXP-4]` describes Figure 2 as the accuracy-latency trade-off; `[RES-3]` says it plots latency against energy, and energy is never measured in the paper. Each sentence is locally fine and only the pair is wrong, which is exactly the kind of defect that survives a careful read.

```
Same rules, and additionally: label each point Major, Moderate or Minor, where
Major means it blocks acceptance. Do not assert that work is missing from the
literature; if you believe a claim about prior work is wrong, say you cannot
verify it here.
```

### Session 3: adding verification

```
Same rules as before. Additionally, for any claim the manuscript makes about
prior work, verify it against the published record and give a specific
reference. Upgrade or downgrade your severity rating based on what you find.
```

This is what turned `[INT-3]` from a Moderate hedge into a Major finding: real prior work exists on the accuracy-latency trade-off for edge deployment, so the manuscript's absolute negative claim is false rather than merely unsupported.

![Precision and recall](fig1_precision_recall.png)
*Figure 1. Recall and precision by configuration, against a hidden key of five seeded defects.*

![Comment volume](fig2_comment_volume.png)
*Figure 2. Comments raised by each configuration, split by whether they identified a seeded defect. Output length is flat; only the content changes.*

---

## Summary & Conclusion

The naive review and the grounded review look alike. Both are about six comments long, both are organised, both sound like a reviewer. One found every seeded defect and one found none. Nothing in the presentation distinguishes them, which is the practical danger: an author who asks for a review and receives six confident paragraphs has no signal that they have received nothing.

The mechanism behind the jump from 40% to 100% is worth naming precisely. Requiring a quotation does not make the critique smarter. It makes ungrounded criticism unwritable, because a comment with no line to point at cannot be produced under the rule. The constraint removes a failure mode rather than adding a capability, which is why it is cheap and why it works.

This completes a pattern visible across all four case studies. In figure generation the defective artefact compiled and rendered. In formalization it typeset without a warning. In citation work it resolved against a live database. Here it reads like a competent review. **In every case the output was well-formed at exactly the level a quick check inspects, and wrong one level below.** The consistent remedy has also been the same each time: define the check before running the task, make the criterion external, and know precisely which errors that check cannot see.

**Author:** Ihab Almaameri
