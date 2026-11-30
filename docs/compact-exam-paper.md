# Solving graph theory exam tasks with Qwen3-14B and SOL: a compact settings study

## Abstract

We evaluated two model services on the full eligible portion of a supplied graph theory
exam benchmark: 47 of 48 tasks from four Russian exam papers, presented as English
statements with explicit structured graph data. Six generation conditions varied a
verification checklist, Qwen thinking mode, or SOL reasoning effort. Each condition
answered every task once in each of two tracks, mathematical solution and executable
Python with justification, giving 564 scheduled responses. There were 563 collected
final responses; all scheduled units received an initial unblinded AI assessment.
Strict success required a complete correct solution, valid supporting claims, compliance,
and verified program output where applicable. Qwen3-14B achieved 6/94 strict successes
with thinking, 14/94 with thinking plus checklist, and 2/94 without thinking. SOL achieved
94/94 with high reasoning, 91/94 with medium reasoning, and 93/94 with high reasoning
plus checklist. Qwen's checklist improvement was 8.5 percentage points, with a paired
task bootstrap interval of 3.2–14.9 points. SOL medium had a 23.8% lower median generation
latency than SOL high, with three fewer strict successes. These are results for the
tested services and settings: compute budgets differ, there is one generation per
unit, and two coloring-task interpretations remain provisional. A subsequent
independent human review of all answers and grading was carried out without amendments.

## 1. Questions and scope

The study asks whether an explicit checking prompt improves complete solutions,
whether Qwen thinking helps under a fixed output cap, whether SOL medium reasoning
changes accuracy and latency relative to high reasoning, and how the tested systems
perform on the same supplied instances. Code and no-code tracks also permit a paired
description of solution-format effects.

The compact design replaced an uncollected eleven-condition, two-repetition plan.
The six contrasts were specified in the [frozen compact protocol](compact-exam-study.md)
and [configuration](../configs/compact-exam-settings-v1.json). No temperature sweep,
output-budget sweep, or checklist-by-budget interaction was collected. Earlier
six-task development experiments are separate; their responses are not pooled here.
This report describes the completed dataset rather than promising future collection.

## 2. Dataset and representation

The exam materials were provided by an instructor who teaches discrete mathematics at
Novosibirsk State University (NSU). This describes the source of the copies; the
provider is not identified as the author of the questions.

The target benchmark contains 48 exercises from four 2024–2025 exam papers. The
floor-plan task `g2025-e1-v2-q3` was excluded before collection because its door data
remain unresolved. The remaining 47 tasks cover enumeration and existence, weighted
paths and spanning trees, spanning-tree counting, tours and routes, matching,
vertex coloring, edge coloring and timetabling, and a purchasing optimization problem.
These are supplied exam tasks, not a random sample of graph theory problems.

Models received English translations with the same structured instances: explicit
edges, weights, matrices, tables or board cells as appropriate. They received no PDFs
or images. Results measure reasoning over these representations and do not measure
diagram reading. Structured transcription and translation were AI checked; independent
source verification remains pending. Source locations and checksums are retained in
the dataset and frozen manifests. Source authorship and redistribution permissions
remain unconfirmed. Project software is licensed under [MIT](../LICENSE), and original
research materials under [CC BY 4.0](../LICENSE-CC-BY-4.0); source exams and their
reproductions are excluded as described in [LICENSING.md](../LICENSING.md).

Six tasks had already been used for prompt and setting development. They were rerun
with fresh answers and are marked in [per-task.csv](results/compact-exam-v1/per-task.csv).
The other 41 tasks are reported separately in the machine-readable analysis. This
disclosure does not establish an uncontaminated held-out test: training exposure and
shared graph or exercise templates are unknown.

Two greedy independent-set coloring tasks, `g2024-e2-v3-q1` and `g2025-e2-v3-q2`, have
an additional interpretation issue. The reported full-benchmark grades assume exactly
five nonempty color classes. Both graphs also admit greedy runs using fewer colors;
a course-specific independent-set selection convention has not been confirmed.
These 24 condition/track judgments remain conditional. Section 5.5 reports the
sensitivity calculation excluding both tasks, without deleting their evidence.

## 3. Experimental method

### 3.1 Conditions and inference settings

Each task-condition pair has one response in each track. Thus every condition has
94 scheduled responses, with 47 in each track. Sessions were fresh, without correctness
feedback, model tools or Internet access. There was one generation attempt per unit;
failed answers were retained. No response was repaired or regenerated for grading.

| ID | Model service | Prompt | Thinking / reasoning |
| --- | --- | --- | --- |
| `qwen_base` | Ollama Qwen3-14B | Plain English | Thinking on |
| `qwen_check` | Ollama Qwen3-14B | English + checklist | Thinking on |
| `qwen_direct` | Ollama Qwen3-14B | Plain English | Thinking off |
| `sol_base` | Codex CLI, requested `gpt-6.1-sol` | Plain English | High |
| `sol_medium` | Codex CLI, requested `gpt-6.1-sol` | Plain English | Medium |
| `sol_check` | Codex CLI, requested `gpt-6.1-sol` | English + checklist | High |

The checklist adds the following instruction to the shared system prompt. It supplies
no reference answers or grading feedback; task statements already specify any required
algorithm or initial state. The [prompt implementation](../scripts/improve_qwen.py)
is used by compact preparation.

> Before presenting your final answer, verify that every stated constraint is satisfied,
> that every requested subquestion is answered, and that each claimed construction actually
> has the properties you state. Where completeness, optimality or impossibility is required,
> supply a sufficient mathematical argument. Check that the claimed answer agrees with
> your construction and, for the code track, with what the submitted program computes.
> Return the required answer and concise checkable justification; do not expose private
> chain-of-thought or claim to have executed code.

Qwen used `qwen3:14b`, Q4_K_M, digest
`bdbd181c33f2ed1b31c972991882db3cf4d192569092138a7d29e973cd9debe8`,
with Ollama 0.13.0. Its requested context was 32,768 tokens, output cap 16,384 tokens,
temperature 0.6, top-p 0.95, top-k 20, installed repeat penalty 1, and prospective
seed 20261127 shared across conditions. The cap includes thinking and final output.
A shared seed does not make generations across different prompts identical or estimate
run-to-run variability.

Retained preflight evidence records an NVIDIA GeForce RTX 4070 Ti SUPER with
16,376 MiB total VRAM. The loaded model reported its full 32,768-token context and
14,901,083,264 bytes of GPU-resident allocation. CPU model and installed RAM are not
attested in the exported collection evidence and are left unspecified. SOL's actual
provider snapshot was not attested by the CLI; its seed, sampling, context limit and
output cap were not controlled by this experiment. SOL serving hardware is unknown.
The [environment record](results/compact-exam-v1/environment.json) distinguishes observed
settings from unavailable information. Cross-service token accounting and compute
budgets are not equivalent.

### 3.2 Tracks, execution and outcomes

The no-code track requires mathematical answers, constructions and proofs. The code
track additionally requires one self-contained standard-library Python block with
embedded instance data and no stdin. Programs were assessed unchanged after collection
in an isolated Python 3.12.3 CPU sandbox: no network, read-only root/source, unprivileged
user, one CPU, 512 MiB memory, 32 processes, 10 CPU seconds, a 15-second wall limit and
1 MiB combined output limit. Original code, written claims and observed output were
retained separately. Collection itself did not execute submitted programs.

**Strict success**, the primary outcome, requires all requested answers and supporting
mathematics to be correct, track/language compliance, and verified retained output for
code. A correct optimum with a false certificate is a failure under this complete-solution
criterion. **Mathematical correctness** omits compliance as a separate requirement.
A response can therefore receive the mathematical verdict `correct` while failing
strict success. Explanation quality is scored 0–4 using the rubric's observable
justification anchors; it does not measure causal faithfulness of reasoning.

Secondary partial credit is the mean, across responses, of satisfied task-specific
criteria divided by that task's criterion count. Criteria differ across tasks, so this
quantity is **not standardized subquestion accuracy**. The frozen configuration's
planned subquestion outcome is operationalized here as task-normalized rubric credit.
Generation latency excludes grading and subsequent program execution.

### 3.3 Review and mathematical double-checks

Codex performed the initial post-hoc AI review without blinding to model or condition.
Task-specific references and computational checks were developed during assessment,
which can introduce anchoring. All 564 scheduled units have recorded judgments,
including the collection failure. A subsequent independent human review of all collected
answers and grading decisions was carried out; no changes were requested. This review
is separate from the initial AI assessment and earlier pilot acceptance.

The subsequent double-check recomputed reference answers for all 47 tasks, repeated
43 saved witness-checking scripts and an additional coloring verifier, checked 198
concrete certificates across 115 judgments, and checked the code contract and syntax
of all 148 strict-success code responses. Targeted rereading covered borderline
judgments and all four SOL failures; it was not a second full reading of all responses.
One Qwen verdict label changed from incorrect to partially correct, with its previous
record preserved. No strict-success or mathematical-correctness outcome changed.
The [audit](results/compact-exam-v1/review-audit.json) records the scope and remaining flags.
These computational checks do not substitute for independent human adjudication.

### 3.4 Aggregation and uncertainty

We average the two track outcomes within each task, then average over the 47 tasks.
Because the design is balanced, this equals successes divided by 94 per condition.
The failed scheduled unit remains in the denominator. Paired contrasts use the same
task and track in both conditions. A percentile bootstrap resamples 47 tasks with
replacement, retaining both tracks together, for 20,000 draws with seed 20261127.

Intervals describe task-composition sensitivity conditional on the observed responses
and AI grades. They do not estimate generation variance, uncertainty in the judgments,
or generalization beyond this benchmark. Shared templates can create further dependence
beyond task clusters. A perfect observed arm has a degenerate empirical bootstrap
interval, which does not establish perfect generalization. We report no p-values or
statistical significance claims. Family and source breakdowns are exploratory.

## 4. Collection and assessment coverage

| Quantity | Count |
| --- | ---: |
| Target tasks | 48 |
| Eligible tasks evaluated | 47 |
| Precollection excluded task / condition-track units | 1 / 12 |
| Scheduled responses | 564 |
| Collected final responses | 563 |
| Collection failures retained | 1 |
| Initial AI judgments completed | 564 |
| Subsequent independent human review | All 563 answers and 564 grading decisions |
| Interpretation-sensitive judgments within the 564 | 24 |

Generation ran from 2026-11-25 10:17:56 UTC to 23:09:13 UTC, spanning about 12 hours
51 minutes. Summed per-response latency was 12.32 hours; it excludes collection overhead,
review and code execution. The one missing final response was
`qwen_base/g2025-e2-v2-q3.thinking.no_code.r1`: thinking exhausted the 16,384-token
output cap. A subsequent metadata error was also retained; the unit was not replaced.
Four Qwen requests ended at the length limit, including this failure.

The failed scheduled unit was `qwen_base`, `g2025-e2-v2-q3`, no-code. Its
16,384-token thinking-plus-output budget was exhausted without a retained final
answer. It remains a scheduled failure rather than being replaced. Four Qwen
requests terminated at the length cap in total (two plain-thinking and two direct);
the other three retained final responses and were graded as collected.

## 5. Results

### 5.1 Complete-solution success

All full-benchmark values below are conditional on the two coloring interpretations.
“No code” and “Code” columns each have 47 scheduled units; all other counts have 94.

| Condition | Strict success | Strict % | Math correct | No code | Code |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen plain, thinking on | 6/94 | 6.4 | 9/94 | 4/47 | 2/47 |
| Qwen checklist, thinking on | 14/94 | 14.9 | 15/94 | 7/47 | 7/47 |
| Qwen plain, thinking off | 2/94 | 2.1 | 2/94 | 2/47 | 0/47 |
| SOL plain, high | 94/94 | 100.0 | 94/94 | 47/47 | 47/47 |
| SOL plain, medium | 91/94 | 96.8 | 91/94 | 45/47 | 46/47 |
| SOL checklist, high | 93/94 | 98.9 | 93/94 | 47/47 | 46/47 |

Qwen's best tested setting was thinking with the checklist. Thinking off was faster
but had fewer complete successes. SOL high with the plain prompt had the highest
observed success, while adding a checklist offered no improvement in this sample.
Across all three Qwen settings and both tracks, 11/47 tasks had at least one strict
success and 36/47 had none. This is descriptive coverage across different settings,
not a pass@k estimate from repeated samples of a single setting.

### 5.2 Prespecified paired contrasts

Differences are condition minus baseline in percentage points. Gains and losses count
paired task-track units; intervals keep both tracks together within task.

| Contrast | Difference, pp | Paired gains / losses | Task bootstrap 95% interval, pp |
| --- | ---: | ---: | ---: |
| Qwen checklist − Qwen plain, thinking on | +8.5 | 10 / 2 | +3.2 to +14.9 |
| SOL checklist − SOL plain, high | −1.1 | 0 / 1 | −3.2 to 0.0 |
| Qwen thinking on − off, plain | +4.3 | 4 / 0 | +1.1 to +8.5 |
| SOL high − Qwen thinking, plain | +93.6 | 88 / 0 | +88.3 to +97.9 |
| SOL high − Qwen thinking, checklist | +84.0 | 79 / 0 | +75.5 to +91.5 |
| SOL high − medium, plain | +3.2 | 3 / 0 | 0.0 to +7.4 |

The service gap is large on these instances under the tested settings. Its magnitude
cannot be attributed solely to architecture, parameter count or thinking mode because
provider, compute and other serving conditions differ.

### 5.3 Partial credit, explanations and generation resources

| Condition | Mean rubric credit, % | Mean explanation / 4 | Median latency, seconds | Median reported output tokens |
| --- | ---: | ---: | ---: | ---: |
| Qwen plain, thinking on | 36.1 | 1.51 | 132.42 | 7,306 |
| Qwen checklist, thinking on | 42.1 | 1.73 | 126.07 | 7,041.5 |
| Qwen plain, thinking off | 20.0 | 0.97 | 21.97 | 1,244 |
| SOL plain, high | 100.0 | 4.00 | 52.35 | 1,992 |
| SOL plain, medium | 98.0 | 3.90 | 39.89 | 1,389.5 |
| SOL checklist, high | 99.6 | 3.98 | 51.25 | 1,945.5 |

Qwen's partial credit exceeds its strict success because many answers contain useful
steps while missing a required proof, construction, trace or complete result. The
checklist increased both partial credit and complete-solution success in this run.
SOL medium reduced median latency by 23.8% relative to SOL high, with three fewer
strict successes. Qwen thinking off reduced median latency by about a factor of six
relative to thinking on, with 2 rather than 6 successes. These are observed tradeoffs,
not equal-compute efficiency estimates. Tokens are provider reported and not directly
comparable across services; monetary cost was not established.

### 5.4 Execution and written-answer disagreements

| Code outcome | Qwen, pooled settings | SOL, pooled settings |
| --- | ---: | ---: |
| Scheduled code responses | 141 | 141 |
| Execution completed | 83 | 141 |
| Runtime errors | 24 | 0 |
| Resource limit | 2 | 0 |
| Not run under submission contract | 32 | 0 |
| Independently verified correct output | 27 | 141 |
| Strict-success complete response | 9 | 139 |
| Correct output but mathematical failure | 18 | 2 |

“Completed” records process completion, not correctness. Qwen programs marked not run
were predominantly responses with multiple Python blocks, which violate the fixed
single-block contract. They were not repaired into new submissions. Four mathematically
correct Qwen responses failed strict success because of compliance (three plain-thinking,
one checklist-thinking).

Code did not uniformly improve success: Qwen plain thinking had 2 code successes versus
4 no-code; Qwen checklist had 7 in each track; SOL medium had 46 versus 45. This track
comparison also changes required output form and assessment obligations. It does not
isolate the benefit of allowing a model to run a tool during generation.

The four SOL failures illustrate why output and explanation were assessed separately:

- **Incomplete answer:** SOL medium on `g2025-e1-v1-q3`, no-code, retained drafting notes
  without the required final closed/open-route conclusions.
- **False matching certificate:** SOL medium, no-code, and SOL checklist, code, on
  `g2025-e2-v1-q1` gave the correct matching value 8 but an incorrect decomposition of
  the residual graph. The code-track output was correct; the written certificate was not.
- **Contradictory optimum:** SOL medium on `g2024-e2-v4-q2`, code, produced a program
  finding a perfect matching of size 10 while its written solution asserted maximum 8
  and supplied a false component description.

These cases illustrate the all-required-claims rubric; the subsequent independent
human review requested no grading changes.
Correct numerical output alone would give a different, less demanding outcome.

### 5.5 Interpretation, development exposure and task families

Omitting the two interpretation-sensitive coloring tasks leaves 45 tasks and 90 units
per condition. The strict-success results are Qwen thinking **6/90 (6.7%)**, Qwen
checklist **14/90 (15.6%)**, Qwen direct **2/90 (2.2%)**, SOL high **90/90 (100%)**,
SOL medium **87/90 (96.7%)**, and SOL checklist **89/90 (98.9%)**. The observed ordering
is unchanged. This is a sensitivity analysis, not a corrected benchmark release or
an assertion that the provisional grades are settled.

On the 41 tasks outside the development pilot, strict counts are Qwen thinking 5/82,
Qwen checklist 11/82, Qwen direct 2/82, SOL high 82/82, SOL medium 79/82 and SOL checklist
81/82. Development-task overlap therefore does not explain the overall ordering.
Family and source results remain descriptive and use the same AI judgments.

The following exploratory family table gives strict counts across both tracks.
The denominator is twice the number of tasks in each row; family assignments are
explicitly stored in the analysis and are not independently sampled populations.

| Family | Tasks | Qwen thinking | Qwen checklist | Qwen direct | SOL high | SOL medium | SOL checklist |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Enumeration and existence | 8 | 0/16 | 1/16 | 0/16 | 16/16 | 16/16 | 16/16 |
| Weighted paths and MST | 3 | 2/6 | 3/6 | 0/6 | 6/6 | 6/6 | 6/6 |
| Spanning-tree counts | 4 | 0/8 | 1/8 | 0/8 | 8/8 | 8/8 | 8/8 |
| Tours and routes | 7 | 1/14 | 5/14 | 0/14 | 14/14 | 13/14 | 14/14 |
| Matching and assignment | 8 | 1/16 | 2/16 | 1/16 | 16/16 | 14/16 | 15/16 |
| Vertex coloring | 8 | 0/16 | 0/16 | 0/16 | 16/16 | 16/16 | 16/16 |
| Edge coloring and timetabling | 8 | 2/16 | 2/16 | 1/16 | 16/16 | 16/16 | 16/16 |
| Purchasing optimization | 1 | 0/2 | 0/2 | 0/2 | 2/2 | 2/2 | 2/2 |

## 6. Interpretation and limitations

For this benchmark, Qwen's checklist and thinking settings improved complete-solution
performance, but substantial mathematical incompleteness remained. SOL performed near
the ceiling, so the sample has limited ability to distinguish its high, medium and
checklist conditions. Correct runnable code was easier to obtain than an entirely
correct code-plus-explanation response, demonstrating the value of retaining both.

Assessment began as a single unblinded AI review, with post-hoc references and
computational double-checks. A subsequent independent human review of all answers
and grading was carried out without amendments. No independent pre-adjudication
ratings were collected, so there is no inter-rater agreement estimate. The two coloring
interpretations are still conditional, and source transcription and translation need
independent checking. Such revisions may change exact counts or contrasts.

There is only one generation per task-condition-track unit. Bootstrap intervals do
not address stochastic generation variance. The small selected exam set has related
templates, six development tasks, possible training contamination, and explicit
representations that may simplify modeling. Provider and compute differences prevent
causal conclusions about model architecture or comparable inference expenditure.
High explanation scores indicate checkable observed justification, not faithful
access to internal reasoning. These results do not establish performance on unseen
exams, original diagram-based inputs, interactive tool use, or different generation
budgets.

## 7. Reproducibility and review release

The collection was prepared at repository revision
`9233d737c7c0b7075518f47fbf979c0632695373`. The
[collection manifest](results/compact-exam-v1/collection-manifest.json) records frozen
source and preparation hashes; the original protocol and evaluation document are
preserved unchanged. The [portable results package](results/compact-exam-v1/README.md)
contains condition summaries, all 564 response metrics, all 47 task summaries, paired
contrasts, source/family tables, the complete analysis JSON, environment evidence,
input fingerprints and the double-check audit. A hash manifest protects these exports.

From the repository root, verify the export and recompute the central quantities with:

```bash
python3 scripts/verify_compact_results.py
```

This command uses only Python's standard library, reads the retained metrics, and
recomputes condition outcomes and paired task-bootstrap intervals. It neither calls
a model nor executes submitted programs. It verifies derived statistics; it cannot
validate the underlying mathematical judgments.

Complete prompts, requests, responses, programs, execution evidence, references,
revision history and task-level human review packets remain in the local ignored
`results/full-exam-compact-v1/` bundle. A fresh clone includes the portable results,
not those raw artifacts. Reviewers need access to that bundle to adjudicate individual
responses. The [human review record](compact-exam-human-review.md) records the completed
answer-and-grading review, remaining interpretation questions and amendment procedure.

Original project research contributions, including this report and results tables,
are licensed under [CC BY 4.0](../LICENSE-CC-BY-4.0); project software is under
[MIT](../LICENSE). Source exercises, their reproductions, raw model-response evidence
and other third-party materials are excluded. See [LICENSING.md](../LICENSING.md)
for scope and attribution. These licenses do not resolve source redistribution rights.

## 8. Conclusion

On the eligible supplied exam benchmark, the tested SOL settings achieved 96.8–100%
strict success and the tested Qwen3-14B settings achieved 2.1–14.9%. A verification
checklist improved Qwen's observed complete-solution performance; SOL medium reduced
latency with a small observed accuracy loss. Execution success and numerical correctness
did not guarantee a fully correct explanation. Collection and the initial analysis
are complete, and a subsequent independent human review of all answers and grading
was carried out. Two coloring interpretations remain conditional.

## Review update: completed independent human review

After the initial report, an independent human review of all collected answers and all
grading decisions was carried out. The reviewer found everything acceptable.
No grading amendments were requested, so all reported counts and paired contrasts remain
unchanged. This review covers 563 collected answers and 564 scheduled grading
decisions; it does not supply independent pre-adjudication ratings or an agreement statistic.

The [attestation](results/compact-exam-v1/human-review-attestation.json)
records the review scope. The initial grader remains Codex (AI), unblinded; the human
review was subsequent to that assessment and requested no amendments. The two
coloring-task assumptions and source/translation validation were not separately resolved
by the answer-and-grading review and remain disclosed.
