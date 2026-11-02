# Evaluation

Evaluation happens after agents submit their solutions. The researcher checks each response against the original exercise; a prewritten reference solution is not required. Use the general criteria below and record task-specific evidence in `templates/assessment.json`. Accept mathematically equivalent witnesses rather than requiring a particular labeling or construction.

## Manual review workflow

1. Retain the original response and identify every requested subquestion in the PDF. Establish the task's partial-credit denominator from the exercise, using the same denominator for all responses to it.
2. Check the agent's interpretation of the graph, final answers, constructions, prescribed algorithm traces, and proofs. A plausible explanation or agreement between agents is not evidence of correctness by itself.
3. Verify concrete witnesses directly. For optimum, impossibility, or enumeration claims, check the bound, certificate, or completeness argument; derive or compute an independent result where necessary. A full alternative solution is only needed when the claim cannot otherwise be checked.
4. For code, retain the submitted source and actual execution output separately from the claimed answer. Mark execution `not_run` until isolated execution is available. Successful execution alone does not verify the mathematics.
5. Record verdict, supporting checks, errors, reviewer, date, and unresolved questions. Use `pending` before review and `unresolved` when available evidence cannot settle a required claim. Do not force an uncertain answer into correct/incorrect.

The verdict is `correct`, `partially_correct`, `incorrect`, or `unresolved`; it stays null before review. `math_correct` is true only when all required claims are established, false when a required part is demonstrably wrong or missing, and null when pending or unresolved. Missing required proofs or subquestions are failures even if a final number happens to be right. Keep evidence and review status separate from verdicts.

When review reveals a source ambiguity or a mistaken grading rule, retain the change and reassess all affected responses consistently. Optional reference notes may be built during review using `templates/reference.md`; they are evaluator artifacts and never fed back to the solving agent.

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

Post-hoc reference notes, when needed, combine a reviewed mathematical derivation with an independent exact computational check where practical. Record whether the check was developed after seeing the response.

## Execution and failure accounting

Programs are fixed-instance solutions with no stdin requirement. Assess labeled stdout against the exercise and recorded post-hoc checks, accepting equivalent mathematical constructions. If structured machine grading is later introduced, its output format is a separate protocol revision.

Code evaluation uses a dedicated sandbox with fixed interpreter/packages, disabled network, isolated inputs, and time, memory, output, and process limits. Record stdin, stdout, stderr, exit status, and runtime. Sandbox implementation remains outstanding.

Execution statuses: `not_applicable`, `not_run`, `passed`, `wrong_output`, `invalid_output`, `runtime_error`, `timeout`, `resource_limit`. `passed` requires independently verified output as well as successful execution.

`templates/scores.csv` covers all scheduled units. Record `review_status` and `verdict`; leave unknown score cells empty. Collection failures have zero scheduled success. Collected incomplete answers receive zero success once review confirms missing required content. Pending or unresolved correctness and unexecuted code leave success unknown unless a confirmed mathematical or compliance failure already establishes failure. Unusable mathematical/explanation assessments may be `not_assessable`. Provider failures and program failures remain distinct categories.

Report counts for scheduled, collected, reviewed, pending, and unresolved units. Report verified successes / all scheduled units as a lower bound while outcomes remain unknown, and give successes / units with determined success separately with its denominator. A final strict success rate requires every scheduled unit's success outcome to be determined. Do not compare tracks using only whichever answers were easiest to review; show coverage by track and task. Report collection-conditional results separately.
