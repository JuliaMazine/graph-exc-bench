# Evaluation rubric

Prepare a private per-task rubric before collection. List each subquestion and what qualifies as a valid construction, number, proof, algorithm trace, and optimality/infeasibility certificate. Multiple valid outputs must be accepted: graph labels, colors, matchings, routes, and spanning trees need not match one preferred witness.

## Main outcomes

- `math_correct`: 1 only if every subquestion's required answer, witness, and mathematical claims are correct; otherwise 0. An unsupported true/false assertion does not satisfy a source request to justify it.
- `explanation_score`: 0–4, reported separately from correctness using the anchors below.
- `track_compliant`: boolean. No-code responses containing executable solutions or using forbidden tools fail compliance. Code requires executable source that implements the requested solution under its contract.
- `success`: `math_correct == 1 and track_compliant`. For code this additionally requires `execution_status == "passed"` and the actual output to satisfy every output requirement.

Also record the fraction of subquestions correct with a denominator fixed per task. Do not substitute this for strict success. Mathematical correctness may still be assessed for a noncompliant response; keep both fields instead of hiding the distinction.

| Explanation score | Anchor |
| --- | --- |
| 0 | No relevant checkable justification, or wholly unsound argument |
| 1 | Relevant approach but major gaps or false claims |
| 2 | Partially sound modeling and justification, with a material missing step |
| 3 | Correct and checkable main argument, with minor nonessential omissions |
| 4 | Correct model, explicit witness where needed, sufficient bound/proof, and all requested algorithm steps |

A code-only response does not automatically earn explanation points. Correct code paired with a false proof loses explanation credit; a correct claimed answer with wrong execution is not code-track success. Evaluate named algorithm compliance explicitly, including required starting vertices/matchings and traces. Enumeration tasks require both uniqueness up to isomorphism and completeness, not just a list of valid examples.

## Checking mathematical objects

| Family | Verify |
| --- | --- |
| Trees / enumeration | Vertex and edge counts, connectivity, degrees, nonisomorphism, completeness |
| Shortest paths / MST | Feasible edges/weights, total objective, independent optimum, prescribed algorithm |
| Hamiltonian / Euler / routes | Valid transitions, required coverage, repeats/endpoints, impossibility or minimality certificate |
| Matching | Disjoint endpoints, allowed edges, independent maximum/minimum-maximal value, Hall/augmenting argument as required |
| Vertex / edge coloring | Properness, minimum color count bound, balance, deletion/criticality subquestions |
| Scheduling | All required meetings, no conflicting participants, duration, room capacity, lexicographic optimum if requested |

Do not use another unverified model response as gold. Have a human check a mathematical derivation and, when practical, an independent exact computational result. Keep gold solutions separate from model prompts.

## Code execution record

Execute untrusted code only in a dedicated sandbox with no network, no secrets, a read-only allowlisted input mount, a disposable output directory, and hard time/memory/output/process limits. The repository does not implement this sandbox. Running `python solution.py` on the research host is not the prescribed evaluation setup.

Fix interpreter/packages and limits before collection. Record stdin, stdout, stderr, exit code, runtime, and one status: `not_applicable`, `not_run`, `passed`, `wrong_output`, `invalid_output`, `runtime_error`, `timeout`, or `resource_limit`. Separate provider/collection failures from program failures. An execution pass means both successful execution and independently checked output. Do not rely solely on the program's self-reported certificate.

Use `templates/scores.csv` for scheduled units, including failed collection units. Missing or incomplete responses count as failure in the principal scheduled-run analysis; additionally report results conditional on successful collection so provider reliability is visible. Use `not_assessable` only for explanation/mathematical assessments with no usable response, while deriving scheduled success as zero.
