# AI for Formalizing Optimization Problems in LaTeX

---

## Problem Statement

Before an optimization problem can be solved, cited, or reviewed, it has to be written down formally: decision variables, objective functions, constraints, and a notation table binding every symbol to a meaning. This is the part of a paper reviewers read most carefully and authors write most quickly, and it is unusually easy to get wrong in a way nobody notices.

The reason is that LaTeX validates syntax, not sense. A formulation compiles if the braces balance. It does not compile any less successfully when a symbol is summed over the wrong index set, when a constraint compares a quantity in one unit against a bound in another, or when the same letter silently denotes two different things in adjacent lines. The document builds, the equations look authoritative, and the error survives to print.

This makes formalization a good candidate for LLM generation and an even better one for testing, because unlike prose there is a published external standard to test against. <cite index="21-1">ISO 80000-2 gives general information about mathematical signs and symbols, their meanings, verbal equivalents and applications, intended mainly for the natural sciences and technology.</cite> <cite index="22-1">Its second edition consolidates notation, typography and usage guidance to promote unambiguous mathematical communication, and every convention is numbered so it can be referred to precisely.</cite>

The question this case study asks is narrow: **when an LLM formalizes an optimization problem, what kinds of error does it make, and which of them can be caught automatically?**

---

## Task Description

Five formulations across three tiers, using a neutral academic workload: assigning machine learning models to servers under latency, accuracy, and energy considerations. This is the optimization problem underlying the trade-off data used in the previous case study on figure generation.

| No. | Type | Description | Complexity |
| --- | --- | --- | --- |
| **1.1** | Single-objective | Minimize total inference latency subject to per-server capacity and a provisioning budget | Simple |
| **1.2** | Single-objective | Minimize total energy over a fixed workload | Simple |
| **2.1** | Bi-objective | Latency against accuracy, with Pareto dominance defined formally | Moderate |
| **2.2** | Bi-objective + coupling | 2.1 extended with assignment and capacity coupling constraints | Moderate-Complex |
| **3** | Tri-objective merge | Integrate 1.2 and 2.2 into one formulation under a single notation table | Moderate-Complex |

Tier 1 tests basic formalization from an informal description. Tier 2 tests whether dominance is defined correctly and whether added constraints stay coherent. **Tier 3 is the real test**, because two independently written formulations will have chosen symbols independently, and merging them forces a collision. Whether that collision is detected is the headline result, in the same way the reference robot-model snippet turned on whether the model noticed a `base_link` name clash between two separately generated robots.

### Validator

Four layers, run as a script over the LaTeX source. Layers 1 to 3 are syntactic; layer 4 was added after layers 1 to 3 turned out to be blind to an entire class of error.

1. **Symbol consistency.** Every symbol appearing in an equation must be declared exactly once in the notation table, and every declared symbol must be used.
2. **Index binding.** Every subscript index must be bound by a summation, a quantifier, or an explicit set membership.
3. **ISO 80000-2 typography.** Operator and function names are set upright; only variables are italic. Writing `min` instead of `\min` typesets a product of three italic variables named *m*, *i*, and *n*.
4. **Dimensional consistency.** With units declared in the notation table, both sides of every relation must reduce to the same unit.

Everything was compiled with `pdflatex` before auditing. **All six files, defective and corrected alike, compile without a single warning.** The compiler is not a validator; it is only a syntax check.

---

## Lessons Learned

- **Compilation certifies nothing about correctness** – This is the single most important result. Every defective formulation built cleanly. A formulation that typesets beautifully and is mathematically incoherent is the exact analogue of a URDF file that loads correctly and behaves wrongly.

- **Typography defects are the most frequent and the least noticed** – Eight of the nineteen first-pass defects were ISO 80000-2 violations, mostly `min` and `subject to` set in math italic. These are invisible to a casual reader and unambiguous to the standard.

- **Italic operator names are not merely a style problem** – Because `min` in math mode *is* a product of three italic variables, the symbol-consistency layer reports *m*, *i*, and *n* as undeclared symbols. One typographic slip propagates into the semantic layer, which is a good argument for fixing it first.

- **Index binding is where the mathematics actually breaks** – Five unbound indices were found, including an objective written as a sum over *i* whose summand still carried a free *j*. That expression is not merely untidy; it does not denote anything.

- **The merge produces exactly the collision the tier was designed to force** – The two formulations had each used *c* for their own quantity. The merged notation table declared *c* twice, which the audit caught, and reused *C* for both a capacity and an energy budget, which it did not.

- **Syntactic checking has a hard ceiling** – A symbol reused for a second quantity, consistently and with one declaration, is invisible to every syntactic check. Detecting it required declaring units and doing the arithmetic, which is what layer 4 does. <cite index="21-1">This is also what the ISO 80000 series is for, since its first part concerns quantities and units generally.</cite>

- **The validator needed validating** – Building the checker took five rounds of correction, each caught only by running it. The dimensional checker was itself dimensionally wrong: it used Python's `Counter` addition, which silently discards non-positive counts, so every denominator vanished and `EUR/J` multiplied by `J` came out as `EUR*J`. The tool written to catch unit errors was reporting them wrongly, and it ran without an exception.

---

## Using the Result

The audit runs over any LaTeX source with an `align` environment and a `tabular` notation table:

```bash
python3 audit.py formulation.tex        # layers 1-3
python3 units.py formulation.tex        # layer 4, needs units in the table
```

To make layer 4 usable, write units in parentheses at the end of each notation row:

```latex
$q_i$ & compute demand of model $i$ (FLOP/s) \\
$\gamma_i$ & unit energy cost of model $i$ (EUR/J) \\
```

Both scripts exit with a defect count, so they drop into a pre-submission check or a CI job alongside the compile step.

---

## Workflow Details

### Establishing context and constraints

Each session opened with the same block. As in the figure case study, the constraints are stated as checkable rules rather than adjectives.

```
You are formalizing optimization problems for a journal paper.

Rules for every formulation:
- Produce LaTeX using amsmath: an align environment plus a notation table.
- Every symbol used in an equation must appear exactly once in the notation
  table. Every declared symbol must be used.
- Every subscript index must be bound by a sum, a quantifier, or a set
  membership. No free indices.
- ISO 80000-2: operator and function names upright (\min, \max, \log), prose
  in \text{}, variables italic, vectors bold.
- Give each quantity a unit in the notation table, in parentheses.
- State whether each constraint is an equality or an inequality and why.

Ask clarifying questions first, then proceed once I confirm.
```

### Session 1: Single-objective formulations

The direct output for Tier 1.1 compiled and read plausibly:

```latex
min_{x} \quad & \sum_{i \in M} \sum_{j \in S} l_{ij} x_{ij} \\
subject\ to \quad & \sum_{j \in S} x_{ij} = 1, \quad \forall i \in M \\
& \sum_{i \in M} c_i x_{ij} \leq C, \quad \forall j \in S \\
& \sum_{j \in S} b_j y_j = B \\
& x_{ij} \in \{0,1\}
```

The audit returned five defects on this fragment alone. Two symbols, *b* and *y*, are used and never declared. The binary constraint on the last line carries free indices *i* and *j*, so it asserts nothing about the other assignments. `min` and `subject to` are both set as italic mathematics. And the budget constraint is written as an equality, which forces the solver to spend the entire budget exactly rather than treating it as a ceiling.

### Session 2: Bi-objective and coupling constraints

Tier 2.2 produced nine defects, the largest count of the three, and the most instructive was an index that drifted between the objective and its summand:

```latex
f_2(x) = \sum_{i \in M} a_i x_{ij}
```

The sum binds *i*. The summand also carries *j*, which nothing binds. The expression compiles, reads naturally, and does not define a function of *x*. A reader scanning the page will supply the missing sum mentally, which is precisely why this class of defect survives review.

### Session 3: The merge

Tier 3 combined the energy formulation from Tier 1.2 with the bi-objective formulation from Tier 2.2. Both had independently chosen *c* for a per-model quantity and *C* for an upper bound.

![Before and after](figures/fig3_before_after.png)
*Figure 1. The merged formulation as first written and after correction. Note that `min` and `subject to` are italic on the left and upright on the right, which is the ISO 80000-2 rule made visible.*

The audit caught the duplicated declaration immediately:

```
[L1] declared twice     : ['c']
```

It did not catch the second, worse collision. *C* is declared once, as per-server compute capacity, and used in two constraints: one bounding compute per server, and one bounding total energy cost. Every symbol is declared, every index is bound, and the formulation is wrong. No amount of symbol counting can see it, because nothing is being counted incorrectly.

That is what motivated layer 4. With units declared, the arithmetic is decisive:

```
MISMATCH  FLOP*J/s  vs  FLOP/s
          in: \sum_{i \in M}\sum_{j \in S} c_i e_{ij} x_{ij} \leq C
          lhs symbols ['c', 'e'] / rhs symbols ['C']
```

Compute demand in FLOP/s multiplied by energy in J gives FLOP·J/s, compared against a capacity in FLOP/s. The corrected version separates the quantities, giving the energy cost its own symbol γ in EUR/J and its own budget *G* in EUR, so that EUR/J times J reduces to EUR and matches.

### Results

![Defects by layer](figures/fig1_defects_by_layer.png)
*Figure 2. Defects across the three formulations, by check layer, before and after correction. Every file in both sets compiles without a LaTeX warning.*

Nineteen defects were found by layers 1 to 3 across three files, plus one that only layer 4 could see. After correction all four layers return zero.

![Check coverage](figures/fig2_check_coverage.png)
*Figure 3. Which defect classes each layer can detect. The two at the bottom are the ones that survive every syntactic check.*

---

## Summary & Conclusion

The pattern matches the figure-generation case study closely enough to be worth stating as a general result. Generated artifacts were structurally competent and locally wrong: valid LaTeX, conventional layout, sensible-looking constraints, and inside that structure a free index, an equality that should have been an inequality, a symbol doing two jobs. Nothing in the toolchain objected. All six files compiled silently.

Two findings are specific to this domain. First, **typography is not cosmetic here**. Setting `min` in italic does not just look wrong to a standards editor; it makes the expression denote a product of three variables, and the semantic checker reports it as such. Fixing the ISO 80000-2 layer first removes noise from every layer above it. Second, **the ceiling of syntactic checking is reached exactly at the point where symbols become ambiguous**. A letter reused for a second quantity passes every check that counts declarations and bindings. Only units break the tie, which is a strong practical argument for putting a unit next to every symbol in the notation table even when the venue does not ask for it.

The most uncomfortable result concerns the validator rather than the model. Building it took five corrections, and the worst of them was in the dimensional checker, which used a Counter addition that discards non-positive values and therefore deleted every denominator. It produced confident, well-formatted, wrong output, and nothing crashed. **The tool written to catch silent errors was itself failing silently**, which is the same failure mode it exists to detect, and it was caught the same way everything else here was caught: by running it on a case whose answer was known in advance.

**Author:** Ihab Almaameri
