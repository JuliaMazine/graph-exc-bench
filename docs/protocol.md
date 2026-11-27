# Experimental protocol

## Design

The primary input condition is structured text: the Russian task statement and machine-readable instance data from `data/structured/tasks/<task_id>.json`. Graphs, weights, marked starting vertices, given matchings, matrices, tables, and board cells are supplied explicitly. Both models and both solution tracks receive the same instance representation through `--input-mode structured`, with no image or PDF attachments. Vision capability is not required. The comparison measures mathematical problem solving and checkable explanations given a transcribed instance; it does not measure visual perception.

The experimental unit is task × model/version × solution track × repetition. All subquestions remain within their source task. Correctness, explanation quality, compliance, and operational failures are reported separately. Solutions are retained before post-hoc correctness assessment. Task-specific reference checks are developed during assessment where necessary.

| Property | Code | No code |
| --- | --- | --- |
| Input | Russian statement and structured instance data | Identical statement and instance data |
| Output | Python program, claimed answer, and justification | Answer, witnesses, and justification |
| Agent tools | Disabled | Disabled |
| Evaluation | Program execution and mathematical assessment | Mathematical assessment |
| Feedback | None | None |

The code track measures generation without interactive execution. Programs embed the supplied instance, require no stdin, and print labeled answers, constructions, and requested traces. Claimed answers and observed outputs are recorded separately. Required algorithms, initial states, and traces apply in both tracks. Supplying JSON as input does not require a JSON-formatted answer or change the output rules.

Browsing, retrieval, execution, document access, reference access, and cross-run memory are disabled during collection. Interactive coding, if studied, is a separate `code_tools` condition with specified tools, step budget, and repair policy. Provider/runtime differences and tool restrictions that cannot be enforced are documented rather than assumed equivalent.

## Task eligibility and input construction

The inventory contains 48 structured records. Currently 47 have `review.status: ai_source_checked`; `g2025-e1-v2-q3` has unresolved door gaps and is excluded before scheduling. It must not be included in a frozen experiment until its transcription is resolved and reviewed. Independent review is pending for all records. The existing AI review is accurately attributed and is not described as human or independent validation.

Eligibility uses the structured record's review status, source checksum, and page/group/question locator. The older `data/tasks/` readiness flags describe the original PDF/text modes and do not determine structured readiness. Run `python3 scripts/structured_tasks.py validate` before freezing inputs. Structural validation and the additional eight-diagram source-pixel check support transcription quality but do not independently establish it.

Use `scripts/render_prompt.py --input-mode structured` for each track. The renderer includes the statement, objects, shared interpretation legend, and source locator, and attaches no files. Curation notes, review status, topic labels, and reference answers are excluded. `model-inputs.jsonl` is the instance-only batch export for the 47 checked records; `tasks.jsonl` contains all 48 curator records, including the unresolved candidate, and must not be sent directly to a model. If constructing provider requests from the batch export, retain the renderer's shared legend and track/system instructions and verify equivalent instance content.

Layout coordinates identify the drawing and do not imply distances or weights. Unmarked crossings do not connect edges. Relation tables retain their stated meaning, including similarity versus conflict and existing versus required acquaintances. Park plans describe physical fence segments; room plans explicitly identify rooms and possible doors. These choices can remove some modeling work from the original visual exercise and are held constant across models.

## Collection

1. Select eligible task IDs and audit source locators, transcription completeness, and graph/template families. Pilot/calibration and main sets are disjoint by source document and shared family where feasible; disclose overlap if a disjoint split is not possible. The 47 eligible tasks form a pool, not a requirement to use every task in the main experiment.
2. Specify model snapshots, providers, language, generation settings, reasoning settings, token accounting, timeout, retries, repetitions, and code runtime in the experiment configuration. Any Qwen configuration calibration uses development tasks only; choose and freeze its settings before main collection.
3. Pilot structured-input readability, algorithm requirements, output conventions, and the common review rubric. Freeze selected task IDs, every selected canonical record and its hash, structured manifest, renderer, prompts, configuration, scoring rules, and repository revision. Do not alter task representations during collection.
4. Collect responses in fresh sessions with seeded randomized order and interleaved tracks/models. Retain the realized order. Give both models identical task data and language instructions; do not add model-specific hints, alternative graph encodings, or correctness feedback.
5. Record exact rendered and actual provider requests, original responses, observed tool calls, timings, usage, finish reasons, and every attempt. Retries follow the fixed transport/provider policy. An empty answer, truncation, or mathematical failure does not trigger a silent change of thinking mode, context, token budget, or task input. Changed settings constitute a separate named experiment.
6. Assess retained responses against the exact frozen instance and common mathematical criteria. Use source PDFs to audit transcription, not to impose information absent from the delivered instance. Code assessment includes isolated execution and verification of output. Record evidence, reviewer identity/type, uncertainties, and verification results in `templates/assessment.json`.
7. Date task-specific checks and reference notes and apply grading revisions consistently to all affected responses. A confirmed transcription error is a dataset defect: preserve the original inputs/results, quarantine affected units from the affected-task comparison, report excluded counts and reasons, and rerun all affected model/track/repetition units only under a newly versioned corrected condition. Do not silently repair data or count a transcription defect as a model error.

The example configuration remains a draft with one repetition per task/model/track, an 8,192-token output limit, a 180-second generation timeout, no solution repairs or answer selection, and at most two eligible provider retries. Final operational settings and task selection must be specified before collection. Equal output-token caps do not establish equal compute; report reasoning-token accounting and truncation separately.

## XAI scope

Explanation assessment covers the use of the supplied representation, any remaining modeling choices, argument validity, witnesses, and optimality/completeness certificates. It measures observable explanation quality. Causal faithfulness requires a separate intervention-based study, such as predefined graph perturbations with predicted certificate changes.

## Other input conditions

Full-PDF input, rendered images, and older verified prose transcriptions remain separate conditions. Their delivery scope and perception/modeling demands differ from structured input. Earlier pilot results are not pooled with the new primary condition. A later vision study requires its own eligibility rules, matched input delivery, and frozen protocol.
