# Evaluation

Evaluation follows solution collection. Each response is assessed against the exact frozen structured statement and instance data using the general criteria below, with task-specific evidence recorded in `templates/assessment.json`. Mathematically equivalent witnesses are accepted regardless of labeling or construction. Reference derivations are developed during review where necessary.

## Manual review workflow

1. All requested subquestions are identified in the frozen structured task. The source PDF is consulted to audit transcription; it is not used to impose information omitted from the model input. A partial-credit denominator is established from the exercise and applied consistently to every response to that task.
2. Assessment covers correct use of supplied graph/table semantics, any remaining modeling choices, final answers, constructions, prescribed algorithm traces, and proofs. Plausibility and agreement between agents are insufficient to establish correctness.
3. Concrete witnesses are verified directly. Optimality, impossibility, and enumeration claims are assessed through bounds, certificates, and completeness arguments, supplemented by independent derivations or computation where necessary.
4. For code responses, submitted source, claimed answers, and observed execution output are retained separately. Execution remains `not_run` until isolated execution is available. Successful execution alone does not establish mathematical correctness.
5. Each assessment records a verdict, supporting checks, errors, reviewer, date, and unresolved questions. Review status is `pending` before assessment and `unresolved` when available evidence cannot settle a required claim.

The verdict is `correct`, `partially_correct`, `incorrect`, or `unresolved`; it remains null before review. `math_correct` is true when all required claims are established, false when a required part is demonstrably wrong or missing, and null when pending or unresolved. Missing required proofs or subquestions constitute failures even when the final numerical answer is correct. Evidence, review status, and verdicts are recorded separately.

Source ambiguities and grading-rule revisions are documented, with all affected responses reassessed consistently. Accept equivalent vertex/room relabelings and mathematical constructions. Keep mathematical correctness separate from Russian-language and track compliance. A confirmed transcription defect is not a model failure: retain the original evidence, quarantine all affected model/track/repetition units from that task comparison, report exclusions, and version any corrected rerun. The unresolved building-plan candidate `g2025-e1-v2-q3` is excluded before collection. Current AI transcription checks do not substitute for independent grading validation. Optional reference notes use `templates/reference.md`; they remain separate from agent inputs and are not supplied as feedback.

## Outcomes

| Field | Definition |
| --- | --- |
| `math_correct` | All required answers, witnesses, and mathematical claims are correct |
| `explanation_score` | Observable explanation quality, scored 0–4 |
| `track_compliant` | Response follows the condition's output and tool restrictions |
| `success` | Mathematical correctness and compliance; code additionally requires verified execution output |

Subquestion accuracy uses a denominator fixed per task. Mathematical correctness and compliance are assessed separately. Prescribed algorithms, initial states, and traces are part of the task requirements; enumeration requires nonisomorphism and completeness.

| Explanation score | Anchor |
| --- | --- |
| 0 | Absent or wholly unsound justification |
| 1 | Relevant approach with major gaps or false claims |
| 2 | Partially sound argument with a material missing step |
| 3 | Correct main argument with minor nonessential omissions |
| 4 | Correct model, required witnesses, sufficient proof/bounds, and requested algorithm steps |

## Mathematical checks

| Family | Criteria |
| --- | --- |
| Trees / enumeration | Counts, connectivity, degrees, nonisomorphism, completeness |
| Shortest paths / MST | Feasibility, weights, objective, independent optimum, prescribed algorithm |
| Hamiltonian / Euler / routes | Transitions, coverage, repeats/endpoints, impossibility or minimality certificate |
| Matching | Feasibility, independent maximum/minimum-maximal value, required Hall/augmenting argument |
| Coloring | Properness, minimum-color bound, balance, deletion/criticality properties |
| Scheduling | Coverage, participant conflicts, duration, capacity, requested lexicographic optimum |

Post-hoc reference notes, when needed, combine a reviewed mathematical derivation with an independent exact computational check where practical. The review record indicates whether each check was developed after the response had been seen.

## Execution and failure accounting

Programs are fixed-instance solutions with no stdin requirement. Labeled stdout is assessed against the exercise and recorded post-hoc checks, accepting equivalent mathematical constructions. Structured task input does not imply machine grading or a JSON output requirement. If structured machine grading is later introduced, its output format is a separate protocol revision.

Code evaluation uses a dedicated sandbox with fixed interpreter/packages, disabled network, isolated inputs, and time, memory, output, and process limits. Execution records include stdin, stdout, stderr, exit status, and runtime. Sandbox implementation remains outstanding.

Execution statuses: `not_applicable`, `not_run`, `passed`, `wrong_output`, `invalid_output`, `runtime_error`, `timeout`, `resource_limit`. `passed` requires independently verified output as well as successful execution.

`templates/scores.csv` covers all scheduled units. Each row includes `review_status` and `verdict`, with unknown score cells left empty. Collection failures have zero scheduled success. Collected incomplete answers receive zero success once review confirms missing required content. Pending or unresolved correctness and unexecuted code leave success unknown unless a confirmed mathematical or compliance failure already establishes failure. Unusable mathematical/explanation assessments may be `not_assessable`. Provider failures and program failures remain distinct categories.

Reporting includes counts of scheduled, collected, reviewed, pending, and unresolved units. Verified successes / all scheduled units provides a lower bound while outcomes remain unknown; successes / units with determined success is reported separately with its denominator. A final strict success rate requires every scheduled unit's success outcome to be determined. Comparisons include review coverage by track and task to expose potential selection effects from incomplete review. Collection-conditional results are reported separately.
