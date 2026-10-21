# Evaluation

Each task has a private rubric covering all subquestions, required constructions, proofs, algorithm traces, and optimality/infeasibility certificates. Checkers accept mathematically equivalent witnesses rather than requiring a particular labeling or construction.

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

References combine a reviewed mathematical derivation with an independent exact computational check where practical.

## Execution and failure accounting

Programs are fixed-instance solutions with no stdin requirement. Assess labeled stdout against the reference rubric, accepting equivalent mathematical constructions. If structured machine grading is later introduced, its output format is a separate protocol revision.

Code evaluation uses a dedicated sandbox with fixed interpreter/packages, disabled network, isolated inputs, and time, memory, output, and process limits. Record stdin, stdout, stderr, exit status, and runtime. Sandbox implementation remains outstanding.

Execution statuses: `not_applicable`, `not_run`, `passed`, `wrong_output`, `invalid_output`, `runtime_error`, `timeout`, `resource_limit`. `passed` requires independently verified output as well as successful execution.

`templates/scores.csv` covers all scheduled units. Collection failures and incomplete responses have zero scheduled success; unusable mathematical/explanation assessments may be `not_assessable`. Report collection-conditional results separately. Provider failures and program failures remain distinct categories.
