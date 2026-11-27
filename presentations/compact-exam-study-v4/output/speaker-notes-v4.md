# Evidence-led research talk: speaker notes

13 main slides, approximately 10–12 minutes, with 14 backup slides in a separate supplementary presentation.

## 1. Complete-solution correctness

This talk concerns the eligible portion of the supplied exam benchmark, not unseen tasks or diagram perception. The endpoint grades all requested mathematical claims and, on the code track, retained program output. The source configuration requested gpt-6.1-sol; SOL is the provider service label, not a pinned attested snapshot.

Sources: protocol/config.json; statistics/analysis.json

## 2. Study questions

The study asks two setting questions on the supplied benchmark: checklist emphasis and thinking or reasoning effort. It does not include a temperature sweep, repeated seeds or original diagram perception. The main argument uses aggregate results; a single case later explains the endpoint.

Sources: protocol/config.json; protocol/compact-plan.md

## 3. Benchmark and representation

All forty-eight supplied tasks were the target benchmark. The collection explicitly allowed the forty-seven eligible tasks while keeping the floor plan excluded, rather than inventing door data. The resulting sample is selected and contains related exercise templates. Six tasks had earlier development exposure, so neither all forty-seven nor the remaining forty-one should be described as a newly sampled independent test. Their responses were newly generated for this run. Models received English statements and identical structured objects, with no source PDFs or images attached.

Sources: protocol/config.json; statistics/analysis.json / coverage

## 4. Experimental design

Six settings provide within-service checklist contrasts, Qwen thinking on/off and SOL high/medium reasoning. Each has 47 tasks and two tracks with one generation per unit. Qwen weights and sampling stay fixed; SOL is the requested gpt-6.1-sol service, not an attested model snapshot. Full serving controls and output limits are in the separate supplementary presentation.

Sources: protocol/config.json; protocol/environment.json

## 5. Checklist intervention

These are exact excerpts of the appended checklist, with omitted intervening sentences; the full instruction is in the supplement. I compared the delivered qwen_base and qwen_check requests on the Prim task: the user message, structured instance and attachment list are identical, while the checklist is appended to the common system prompt. The baseline already asks the model not to invent graph data and to preserve subquestions, algorithm, initial state and proof requirements. Therefore the intervention is explicit checking emphasis, not an easier task or additional reference information. This one prospective seed does not estimate reproducibility across generations.

Sources: protocol/checklist-exact.txt; responses/qwen_base/g2024-e1-v3-q2/rendered_request.json; responses/qwen_check/g2024-e1-v3-q2/rendered_request.json

## 6. Tracks and primary outcome

Strict success requires all requested mathematical claims, constructions, traces and proofs, plus English and track compliance. Code requires one self-contained standard-library Python block, embedded data, no stdin and correct retained sandbox output. The denominator includes one final-content collection failure. Responses were generated once in fresh sessions without tools, correctness feedback or repairs. Initial grades came from unblinded AI review and post-hoc references; provenance and subsequent independent human review are documented separately.

Sources: protocol/evaluation.md; protocol/code-track.md; statistics/analysis.json / totals

## 7. Success and latency

These are measured service-and-setting outcomes. SOL high/plain has ninety-four complete successes, medium ninety-one and checklist/high ninety-three; a ceiling is present. Qwen has six, fourteen and two. Median latencies include the failed scheduled attempt and exclude mathematical grading and subsequent code execution. The SOL medium median is twenty-three point eight percent lower in time, not an equal-compute efficiency estimate. Provider-reported token accounting is different. The forty-five-task sensitivity appears later.

Sources: statistics/condition-summary.csv; statistics/analysis.json / by_condition

## 8. Paired effects

The two remaining prespecified contrasts are cross-service plain and cross-service checklist comparisons; all six are on slide B2 of the separate supplementary presentation. Task-track gains and losses explain the Qwen checklist change: ten minus two gives eight extra successes out of ninety-four, or eight point five percentage points. Bootstrap draws sample forty-seven tasks with replacement and retain both tracks. Related templates create dependence beyond these clusters. We report descriptive intervals and no significance claims or p-values. An observed perfect arm has a degenerate empirical bootstrap interval and does not prove generalization.

Sources: statistics/paired-contrasts.csv; statistics/analysis.json / definitions

## 9. Code execution and complete success

These are frozen derived statistics linked to the retained judgments. Criterion denominators differ by task; do not describe the credit column as standardized subquestion accuracy. Verdict correct can coexist with strict failure when format or execution requirements are not met. The explanation scale is zero to four. The one final-content failure is a genuine retained provider outcome, not an unresolved grading cell. The provider response reports done_reason length, eval_count 16384 and empty message.content; metadata additionally retains a downstream KeyError only. This slide distinguishes that response failure from post-collection program errors. The elapsed window includes collection overhead; summed provider latency is about twelve point three two hours and is not the same quantity. The sandbox isolates code; no submitted program was rerun while preparing these slides.

Sources: statistics/analysis.json / totals; verified-examples.json / extraction; protocol/code-track.md

## 10. One illustration of the endpoint

This is one retained SOL-medium code response, g2024-e2-v4-q2. The saved stdout constructs a verified perfect matching of ten edges on twenty vertices, while the written answer claims maximum eight using a false component certificate. The main slide intentionally omits graph IDs and theorem details: its role is to explain why output correctness and complete-solution correctness differ. It is selected for clarity and does not quantify a general error mechanism. Full graph, augmentations and certificate checks are in the separate supplementary presentation.

Sources: responses/sol_medium/g2024-e2-v4-q2/response.txt; responses/sol_medium/g2024-e2-v4-q2/execution/stdout.txt; verified-examples.json / matching

## 11. Sensitivity checks

The development sensitivity removes six previously used pilot tasks but uses newly collected compact-run answers. The interpretation sensitivity separately removes the two conditional coloring tasks. The subsets overlap, and neither defines a new benchmark or a fresh held-out sample. Rates differ because the denominator changes; counts are shown to make that transparent. The Qwen checklist advantage and the ordering of the SOL settings persist descriptively on both subsets. Family-level counts are in the separate supplementary presentation, with small nonindependent groups clearly labeled.

Sources: statistics/analysis.json / interpretation_sensitivity and pilot_exposure_sensitivity

## 12. Limits and assessment provenance

One generation per unit cannot establish repeatability over seeds. The bootstrap is conditional on the retained responses and grades and keeps both tracks within each task. Related templates and the selected exam set limit generalization. Different provider budgets prevent equal-compute claims. Initial AI review was unblinded and used post-hoc references; a subsequent independent human review was carried out, without independent pre-adjudication ratings or an agreement statistic. Two coloring interpretations remain conditional.

Sources: statistics/analysis.json / definitions; protocol/review-protocol.json; protocol/human-acceptance.json

## 13. Main findings

Conclude with the aggregate contrasts and their practical scope. The checklist yields eight additional strict Qwen successes, from ten gains and two losses, while success remains low under all tested Qwen settings. SOL high is at the observed ceiling; medium has three fewer strict successes and lower median service latency. The checklist adds no success at that ceiling. These are benchmark-conditional descriptive findings, not seed-robust causal estimates or architecture-level rankings. The one matching illustration clarifies the metric and is not a basis for estimating error frequencies.

Sources: statistics/analysis.json; statistics/paired-contrasts.csv

## B1. Full outcomes

These are frozen derived statistics linked to the retained judgments. Criterion denominators differ by task; do not describe the credit column as standardized subquestion accuracy. Verdict correct can coexist with strict failure when format or execution requirements are not met. The explanation scale is zero to four.

Sources: statistics/condition-summary.csv; statistics/analysis.json

## B2. All paired contrasts

All six prespecified comparisons are shown here, including the two cross-provider gaps. The cross-provider values compare tested services rather than equal compute, pinned architectures or equally budgeted generations.

Sources: statistics/paired-contrasts.csv; protocol/config.json

## B3. Family counts

The family map is exploratory and mutually exclusive. It is not a source of independent repeated observations and does not establish broad task-family performance. The purchasing group has one task.

Sources: statistics/by-family.csv; statistics/analysis.json / exploratory_family_assignment

## B4. Technical settings

The loaded Qwen model was checked for the full requested context on GPU. Its observed GPU allocation was 14,901,083,264 bytes. CPU model and installed RAM are not inferred from the current host. SOL serving hardware is unknown. The sandbox controls apply after collection, not to serving compute.

Sources: protocol/config.json; protocol/environment.json

## B5. Collection and execution

The one final-content failure is a genuine retained provider outcome, not an unresolved grading cell. The provider response reports done_reason length, eval_count 16384 and empty message.content; metadata additionally retains a downstream KeyError only. This slide distinguishes that response failure from post-collection program errors. The elapsed window includes collection overhead; summed provider latency is about twelve point three two hours and is not the same quantity. The sandbox isolates code; no submitted program was rerun while preparing these slides.

Sources: statistics/analysis.json / totals; collection/missing-final-metadata.json; verified-examples.json / collection; responses/sol_medium/g2024-e2-v4-q2/execution/result.json

## B6. Structured input

The original exam language is Russian, but all compact-study conditions received English translations and identical structured objects. No source PDFs or images were attached. In this actual task, preserving the start vertex and requested Prim trace matters: a different algorithm or a fabricated weight does not meet the task. The displayed graph is rendered from the delivered object, not supplied to the model as an image. Source and translation checks were AI checks; the later reported answer-and-grading review does not separately establish transcription validity.

Sources: tasks/g2024-e1-v3-q2.json; responses/qwen_base/g2024-e1-v3-q2/rendered_request.json

## B7. Hamiltonian witness audit

These cycles were parsed from the retained response text, not invented illustrations. The plain cycle lists every vertex once but includes one absent edge, twelve–fourteen; it incorrectly calls that edge e24. The frozen object gives e24 as twelve–thirteen. The checklist cycle is one–twelve–three–four–five–thirteen–eight–nine–ten–eleven–two–fourteen–six–seven–fifteen–one. I checked closure, distinct coverage and every edge against the delivered object. Thus answer-only grading would miss a material certificate error. This is one paired realization, not proof the checklist always repairs such errors.

Sources: responses/qwen_base/g2024-e1-v1-q3/response.txt; responses/qwen_check/g2024-e1-v1-q3/response.txt; tasks/g2024-e1-v1-q3.json; verified-examples.json / hamiltonian

## B8. Prim trace audit

The first four edge selections agree: S–B1 weight three, S–T1 four, T1–M1 two, and B1–B2 four. The plain response then invents B2–M2 weight three. The real weight-three edge is M2–T2, which is not yet crossing because neither endpoint is reached. The checklist next uses M1–M2 five, bringing M2 in, then M2–T2 three. The full checklist trace was checked edge by edge for membership, given weights, one new vertex per step, minimum crossing weight and total fifty-four. Do not call the plain fifty-seven a merely suboptimal spanning tree: its selected edge set is infeasible on the actual input.

Sources: responses/qwen_base/g2024-e1-v3-q2/response.txt; responses/qwen_check/g2024-e1-v3-q2/response.txt; verified-examples.json / prim

## B9. Full Prim trace

This is the sequence parsed from qwen_check, not only an independent reference sequence. The presentation evidence checker validates each edge, weight, cut and cumulative sum directly against the delivered graph.

Sources: responses/qwen_check/g2024-e1-v3-q2/response.txt; verified-examples.json / prim

## B10. Matching certificate contradiction

The diagram highlights the actual ten-edge matching printed by the retained program, not a generic matching example. I verified every saved state and the alternating-edge symmetric-difference flip for all four augmenting paths without executing the program. The written text claims maximum eight using S equal to r1c1, r1c3, r2c1, r2c3 and a false decomposition into four triangles plus four isolates. Direct connectivity on the delivered graph gives two seven-vertex components and two singletons; o(G−S)=4, not eight. The code output itself prints these correct components and reaches ten. The grade is sensitive to the stated all-required-claims endpoint: code-output-only assessment would pass this unit. Two other SOL failures have correct matching value eight but false written component certificates; the remaining SOL failure is an incomplete final answer.

Sources: responses/sol_medium/g2024-e2-v4-q2/response.txt; responses/sol_medium/g2024-e2-v4-q2/execution/stdout.txt; tasks/g2024-e2-v4-q2.json; verified-examples.json / matching

## B11. Residual matching graph

Edges e27 and e28 join the two top triangles through r1c2, while e41 and e42 similarly join the bottom parts through r2c2. Those edges make the components seven vertices each, invalidating the prose claim of four triangles and four isolates. The retained program prints the correct components, so this is an explanation/output contradiction rather than a failed program.

Sources: tasks/g2024-e2-v4-q2.json; responses/sol_medium/g2024-e2-v4-q2/response.txt; responses/sol_medium/g2024-e2-v4-q2/execution/stdout.txt

## B12. Greedy-coloring interpretation

This figure uses the actual task graph and two concrete runs found by exhaustively exploring minimum-current-degree tie choices while constructing each residual maximal independent set. Three classes can be TL TR BL BR; ML MC MR; TC BC. Five classes can be TL MC BR; TR ML; TC BL; MR; BC. Both are valid under the explored rule, so an asserted three-color trace is not by itself evidence that exactly five is impossible. Current grading assumes exactly five; the original English statement and unspecified course rule leave an interpretation question. The second flagged task is g2025-e2-v3-q2. No alternate-reading regrade or new generation was performed.

Sources: tasks/g2024-e2-v3-q1.json; references/g2024-e2-v3-q1.json; verified-examples.json / greedy_coloring

## B13. Review provenance

The source manifest distinguishes original initial AI judgments from the later user-reported acceptance record. Neither reviewer identity nor date is being imposed as a new requirement. The important scientific distinction is that the existing grades originated from post-hoc unblinded AI review; reported human acceptance is subsequent and is not a second independent blind rating set. Source transcription and English translation checks are separate from answer-and-grading acceptance.

Sources: protocol/review-protocol.json; protocol/double-check.json; protocol/human-acceptance.json

## B14. Evidence and reproduction

A fresh copy of this supplement has selected raw evidence and the frozen aggregate exports; the full 564-response archive remains local. The evidence preparation script reads that archive and verifies the selected examples using trusted mathematical checks. It does not execute submitted Python. The separate original statistics verifier reproduces score aggregates and the task bootstrap intervals; neither script turns the AI grading into independent human adjudication.

Sources: source-manifest.json; verified-examples.json; statistics/analysis.json
