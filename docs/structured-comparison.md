# Structured pilot comparison — November 21, 2026

Sol completed all 24 scheduled responses and received **24/24 strict successes** in the initial AI review. Qwen received **1/24 in direct mode** and **2/24 in thinking mode** on matching inputs. All 72 scheduled units now have an assessment, including Qwen's one empty-final-answer failure. **Reviewer: Codex (AI), unblinded. Independent human validation and adjudication remain pending.**

| Requested model / setting | Scheduled | Final responses | Mathematical correctness | Strict success | Code | No code | Median collection latency |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-6.1-sol / high | 24 | 24 | 24/24 | 24/24 (100%) | 12/12 | 12/12 | 49.42 s |
| qwen3:14b / direct | 24 | 24 | 1/24 | 1/24 (4.2%) | 1/12 | 0/12 | 48.19 s |
| qwen3:14b / thinking | 24 | 23 | 2/24 | 2/24 (8.3%) | 1/12 | 1/12 | 116.03 s |

Strict success requires every mathematical answer and required proof/construction, Russian-language and track compliance, and verified program output for code responses. Successful execution alone does not pass an answer. Original generation attempts and collection metadata remain unchanged; responses were not repaired, regenerated, or selected as replacements. Collection-time pending-assessment fields are historical; post-hoc assessments are authoritative.

## Matching and comparison limits

Both experiments use identical complete rendered request records for six development exercises, two tracks and two repetitions, with no attachments. Preparation checked all twelve rendered requests and pinned structured provenance. Sol's realized order follows the first occurrence of each task/track/repetition in the Qwen schedule, omitting duplicate setting entries. Pairing therefore describes shared instances and repetition labels; Sol does not expose a matched generation seed. The paired outcomes are 1 shared success and 23 Sol-only successes against direct, and 2 shared successes and 22 Sol-only successes against thinking. There are no Qwen-only successes.

There are only **six distinct tasks**, and repetitions/tracks are correlated. The collection dates are not interleaved. Compute limits, context settings, reasoning and provider wrappers differ. The CLI records the requested Sol model but does not attest the actual snapshot. The Qwen checkpoint is digest-pinned. These results describe the tested systems and configurations; they do not isolate model weights, establish a general benchmark win, or demonstrate that structured inputs caused an improvement. In particular, these six tasks mostly describe graphs in prose; diagram-heavy benefit remains untested. Earlier prose-text pilot scores are not pooled here.

The six pilot tasks are from source document `g2024-e1`. Independent source review is pending, and the structured conversion itself can supply modeling choices. Future evaluation must audit document and graph-family overlap before treating other inputs as held out.

## Sol mathematical review

| Exercise | Sol success | Verified result and justification |
| --- | --- | --- |
| Odd-degree trees | 4/4 | Seven nonisomorphic ten-vertex trees; all five internal-degree patterns covered, including both placements of degree five and the path/star four-vertex cores |
| Conference faculty sizes | 4/4 | Inconsistent under the mutual cross-faculty simple bipartite interpretation; degree bounds, parity and universal-vertex arguments exclude every smaller-side size |
| Degree-constrained existence | 4/4 | Valid connected eight-vertex, sixteen-edge witnesses with degrees 1,3,3,5,5,5,5,5 |
| Dominoes | 4/4 | Full set yes, reduced set no; correct loop degree convention, Euler criterion and checked full-set constructions |
| Isolated student | 4/4 | Necessary isolate; complete contradiction from the no-isolate degree excess, allowing arbitrary degrees at least four |
| Minimum tunnel networks | 4/4 | Minimum five edges, 55 networks; correct Kirchhoff determinants or contiguous-block counting bijection |

All 24 complete final answers were read. Every Sol response follows its track and supplies a Russian mathematical answer. All twelve programs compute their result from embedded instance data with standard-library Python. They were extracted unchanged from their single Python block and executed in the existing verified CPU sandbox: immutable Python 3.12.3 image, network disabled, read-only root/source, unprivileged UID, 512 MiB memory, 32 processes, one CPU, 10 CPU seconds, 15-second wall limit and 1 MiB output limit. All twelve exited successfully, with outputs matching the checked references. No GPU was used for review.

The independent output checks reconstruct both tree programs' seven printed graphs and match their complete isomorphism-class sets against the separately generated reference. All four explicit domino constructions (two program outputs and two no-code routes) use each of the 28 tiles exactly once. Both computed degree witnesses and all four separately claimed witnesses satisfy simplicity, connectivity, edge count and every required degree. The conference programs reject all candidate degree partitions; isolate programs exhaust a mathematically justified finite bound; tunnel programs compute 55 from the correct nine-edge graph. Proof correctness and consistency with claimed answers were assessed separately from stdout.

Explanation quality is 4/4 for each Sol response under the existing rubric: correct model, required witnesses and sufficient proof. An initial data-entry value of 2 was corrected in a retained explanation-anchor amendment; no mathematical or success outcome changed. Qwen's earlier detailed findings remain in [its assessment](calibration-assessment.md).

## Retained evidence and reproduction

Private Sol evidence is under `results/sol-structured-pilot-v1/assessment-20261120/` (review began November 20 and finalized November 21):

- `review-decisions.json`, `scores.csv`, `summary.json`: all 24 explicit judgments and aggregates.
- `reference-checks.json`, `supplementary-checks.json`: exact references and response-specific construction checks.
- `previous-assessments.json`, `original-evidence-hashes.json`, `final-assessment-hashes.json`, `review-code-hashes.json`: collection evidence and review integrity.
- `sandbox-provenance.json`: existing immutable image identity and retained isolation/resource probe results.
- `comparison.json`: matched comparison, paired outcomes and hashes of both experiments' score evidence.
- `amendments/0001-explanation-anchor/`: preserved initial assessments and correction history.

Each code run retains source extraction provenance, unchanged submitted source, stdout/stderr, container limits and output verification. `matched-inputs.json` in the experiment root pins the Qwen input comparison. Raw model results remain ignored/private; this report and the assessment code are committed.

```bash
python3 scripts/finalize_sol_review.py \
  --directory results/sol-structured-pilot-v1 \
  --decisions results/sol-structured-pilot-v1/assessment-20261120/review-decisions.json
```

This rechecks retained evidence and reproduces the Sol score artifacts without running submitted programs again. Divergent evidence or judgments fail verification. The finalizer is specific to this pilot and consumes explicit reviewer decisions; it is not an automatic mathematical grader.

## Next experiment

First validate the structured transcription and initial grading independently, prioritizing the conference interpretation and representative successes/failures from both models. Keep the current scores provisional until that review is complete.

Then prepare a separate diagram-heavy evaluation from the other source documents, auditing shared graph/template families before freezing task selection. Include explicit graphs, weighted instances, matrices and relation tables, and require prescribed algorithms/traces where the exercise asks for them. Continue to exclude the unresolved building-plan task `g2025-e1-v2-q3`.

Freeze settings and the assessment rubric before collection. Retain both current Qwen settings as separate conditions unless a configuration is selected prospectively for an explicitly exploratory reason. Use identical structured inputs for all systems, two tracks and two repetitions, no solution feedback or adaptive fallbacks. Interleave collection where practical, retain failures in denominators, and compare paired outcomes clustered by task/family. Check local GPU availability before any new Qwen run. No additional generation is launched by this review.
