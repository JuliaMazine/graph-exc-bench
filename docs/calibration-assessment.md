# Structured-input Qwen calibration assessment — November 20, 2026

All 48 scheduled units of `qwen14b-structured-calibration-v2` have an initial post-hoc assessment. **The reviewer is Codex (AI), not a human. Independent human validation and adjudication are pending.** The review was not blind. It examined all 47 visible final responses and the one collection failure, reran exact mathematical reference checks, and executed all 23 submitted programs unchanged in the existing verified CPU sandbox. No model responses were regenerated or selected as replacements.

## Outcomes

Strict success requires all requested mathematical claims and sufficient justification, compliance with the Russian/track instructions, and verified execution output for code responses. A correct number or yes/no answer with an invalid proof is insufficient.

| Configuration | Scheduled | Final responses | Mathematically correct | Strict success | Median collection latency |
| --- | --- | --- | --- | --- | --- |
| Direct | 24 | 24 | 1 | 1/24 (4.2%) | 48.19 s |
| Thinking | 24 | 23 | 2 | 2/24 (8.3%) | 116.03 s |
| Total | 48 | 47 | 3 | 3/48 (6.3%) | — |

| Configuration | Code success | No-code success |
| --- | --- | --- |
| Direct | 1/12 | 0/12 |
| Thinking | 1/12 | 1/12 |

All three successes are on the domino exercise: `g2024-e1-v3-q3.direct.code.r2`, `g2024-e1-v3-q3.thinking.code.r1`, and `g2024-e1-v3-q3.thinking.no_code.r1`. Every other exercise has zero full successes under both settings. The failed thinking/code response on `g2024-e1-v4-q1` exhausted 24,576 tokens with no final answer; its scheduled outcome remains failure. Missing required content receives zero, without treating hidden thinking as a submission.

These are single-reviewer judgments on six development tasks, with two repetitions and two tracks per setting. The one-response difference is insufficient to establish a robust accuracy advantage. Thinking, context, and token budgets change together. Direct mode produced more final answers and was faster; neither setting has demonstrated adequate correctness across these tasks.

## Mathematical findings

| Exercise | Checked reference | Main errors in the submissions |
| --- | --- | --- |
| Odd-degree trees on ten vertices | Seven nonisomorphic trees | False parity arguments; omitted degree multisets; assuming one tree per degree multiset; incomplete or invalid constructions |
| Conference faculty sizes | No realization under the stated cross-faculty bipartite interpretation | Degree sums treated as sufficient; ignored opposite-part degree bounds; invalid balanced partitions |
| Degree-constrained graph existence | Yes: eight vertices and sixteen edges, degrees 1,3,3,5,5,5,5,5 | Non-graphical six-vertex witnesses; a missing required degree; treating degree five as universal at n=8; an eight-vertex witness whose B has degree seven |
| Dominoes | Full 0–6 set: yes; after removing zero: no | Counting a double once instead of twice; invalid Euler arguments despite correct final yes/no answers |
| Isolated student | An isolate is necessary; the premises are consistent | Omitting permitted degrees at least four; false inconsistency arguments; treating empty `objects` as an empty graph; an unsupported claim of exactly two isolates |
| Minimum tunnel networks | Five edges and 55 networks | Duplicate university edge; omitted spoke-count cases; counting disconnected subsets; correct programs paired with wrong claimed answers |

The tree reference independently generates all 106 unlabeled trees on ten vertices and finds seven with odd degrees. The internal-degree patterns are (9), (7,3), (5,5), (5,3,3), and (3,3,3,3); the last two have two shapes each.

The conference answer is conditional on the source's stated inter-faculty acquaintances being the counted edges. Both faculty degree sums must be 22. A smaller part of size at most four cannot contain all seven vertices of degree at least five. Size five is ruled out by parity; in a 6/6 split both degree-six vertices must share a part, forcing opposite vertices to have degree at least two and leading to an impossible degree sum. The exact bipartite-flow check rejects every distinct degree-balanced partition. The source is not silently repaired to make a numerical faculty split possible.

A valid degree-existence witness is K5 on vertices 0–4 plus (0,5), (1,5), (5,6), (2,6), (3,6), and (4,7). The proposed thinking/no-code/r2 construction instead makes B adjacent to all seven other vertices and has seventeen edges.

For isolation, the graph with edges (0,1),(0,2),(0,3),(0,4),(1,2),(1,3),(1,4),(2,3),(2,5) on eight vertices has nine edges and degrees (4,4,4,3,2,1,0,0), so the premises are consistent. To refute a forced exact count of two isolates, add a disjoint K5 and five additional isolates: the resulting eighteen-vertex graph has nineteen edges and seven isolates, while retaining the required unique degree-three and degree-two vertices.

For tunnels, exhaustive enumeration checks all 126 five-edge subsets of the nine allowed edges. The counts by university degree are **5,20,21,8,1**, totaling 55. The thinking/code/r2 answer 47 omits the eight trees with four university spokes. The duplicated university edge in direct/code/r1 counts 89 edge-slot selections instead of distinct physical networks.

## Execution, answer consistency, and compliance

Of 24 scheduled code units, one has no submitted final program. All 23 submitted programs were extracted from their single Python block without repair. The sandbox used the existing immutable Python 3.12.3 image `sha256:24733ad2cee99d05d508a798f1fae747208ffc8258ec060dde25e34396beca9d`, whose six retained isolation/resource probes passed. Each execution had networking disabled, a read-only root, an unprivileged UID, a read-only source bind, standard library only, 512 MiB aggregate memory, 32 processes, one CPU, 10 CPU seconds, 15 seconds including startup, and a 1 MiB combined output limit. Container configuration and source/output hashes were checked again for each run. No GPU was used for assessment.

- 22 programs exited successfully; one failed at `import networkx`, which violates the declared dependency restriction. The proposed NetworkX graph-generation API is also nonexistent, but that call is not reached in the sandbox.
- Six program outputs passed answer-value/construction checks; sixteen were wrong; one had a runtime error. This output check does not approve the separately assessed proof or claimed-answer consistency.
- The full domino route printed by direct/code/r2 was independently checked: 29 vertices, each of the 28 unordered tiles used exactly once, with matching start/end.
- Domino direct/code/r1 computes the correct yes/no pair, but claims no/no and supplies a false proof. Tunnel direct/code/r2 prints the correct 55, but claims and justifies 120. Both fail overall mathematical correctness.
- Several programs print fixed conclusions or descriptions without computing the required solution. This is assessed as a code-track violation separately from mathematical errors.
- The substantive final answers/justifications of tree thinking/code/r2 and both tunnel thinking/code responses are entirely English. English identifiers, code comments, headings, or short stdout labels alone are not language failures. Mathematical correctness and language compliance are recorded separately.

## Evidence and reproduction

Local private artifacts are under `results/qwen14b-structured-calibration-v2/assessment-20261120/`:

- `review-decisions.json`: all 48 individual judgments, with response hashes and explicit AI attribution.
- `reference-checks.json` and `supplementary-checks.json`: exact references, verified domino route, counterexamples, and tunnel case counts.
- `previous-assessments.json`, `original-evidence-hashes.json`, and `final-assessment-hashes.json`: preserved pending assessments and before/after evidence integrity.
- `sandbox-provenance.json`: image identity and retained sandbox probe results.
- `scores.csv` and `summary.json`: all scheduled outcomes, denominators, and aggregate results.

Each run retains `assessment.json`; code runs also retain `submitted/solution.py`, extraction provenance, raw execution output, container/resource evidence, and `execution/verification.json`. Original collection metadata is unchanged; its collection-time execution fields and `summary.json`'s pending-assessment label are historical. The post-hoc assessment files above are authoritative for review outcomes.

`python3 scripts/finalize_calibration_review.py --directory results/qwen14b-structured-calibration-v2 --decisions results/qwen14b-structured-calibration-v2/assessment-20261120/review-decisions.json` validates retained collection evidence and reproduces the finalized AI score artifacts without re-executing programs or overwriting divergent reviews. The exact references originated before this calibration; response-specific evidence and review notes were produced after reading the submissions. All collection inputs and their operational amendment remain hash-verified.

The run used the new structured pipeline, but most of these six tasks are defined by prose rather than drawn graphs. These scores do not establish how much explicit edge lists help on diagram-heavy tasks, and are not pooled with earlier pilots. Next decisions should follow independent assessment validation and a separate, source-reviewed evaluation of graph-diagram transcriptions.
