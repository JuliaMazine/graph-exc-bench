# Experimental protocol

## Design

The primary input condition is the original PDF; reading and graph interpretation are part of measured performance. The experimental unit is task × model/version × condition × repetition. Subquestions remain within their source task. Solutions are collected before post-hoc manual assessment. The comparison measures performance under two solution conditions, with correctness, explanation quality, compliance, and operational failures reported separately. Task-specific reference checks are developed during assessment where necessary.

| Property | Code | No code |
| --- | --- | --- |
| Input | Original PDF and exercise locator | Identical PDF and locator |
| Output | Python program, claimed answer, and justification | Answer, witnesses, and justification |
| Agent tools | Disabled | Disabled |
| Evaluation | Program execution and mathematical assessment | Mathematical assessment |
| Feedback | None | None |

The code condition measures generation without interactive execution. Programs embed the instance data interpreted from the PDF, require no stdin, and print labeled answers, constructions, and requested traces. Claimed answers and observed program outputs are recorded separately. Required algorithms and traces apply in both conditions.

Interactive coding, if studied, is a separate `code_tools` condition with a specified tool set, step budget, and repair policy. The baseline allows the platform’s document-reading interface for the supplied PDF, while excluding browsing, retrieval, execution, reference access, and cross-run memory.

## Collection

1. A task subset is selected and its PDF exercise locators are verified. Pilot and main sets, when used, are disjoint by source document and shared family.
2. Model snapshots, provider settings, modality, language, budgets, runtime, and repetitions are specified in the experiment configuration.
3. PDF readability, exercise selection, output conventions, and the general review rubric are piloted. Selected task IDs, prompts, configuration, scoring rules, and repository revision are frozen before collection. Task-specific correctness checks are developed during assessment.
4. Responses are collected in fresh sessions with seeded randomized order and interleaved conditions. The realized order is retained.
5. Exact requests, responses, tool calls, timing, usage, finish reasons, and all attempts are recorded. Retries are limited to eligible provider failures under the fixed policy.
6. Retained responses are manually assessed against the source exercises and common mathematical criteria. Evidence, uncertainties, and verification results are recorded in `templates/assessment.json`. Code assessment includes isolated execution where available and verification of the resulting output.
7. Task-specific checks and reference notes are dated, and any revisions are applied consistently to all affected responses. Disputed claims receive independent checks where possible; assessments remain unresolved when correctness cannot be established. The number of reviewers and any adjudication are reported.

The example configuration specifies one repetition per task/model/condition, an 8,192-token output limit, a 180-second generation timeout, no solution repairs or answer selection, and at most two retries for transport/provider failures. Final settings remain to be selected. Additional repetitions constitute a separately specified collection. Reasoning-token accounting and truncation behavior are recorded; output limits do not establish compute equivalence.

## XAI scope

Explanation assessment covers graph modeling, argument validity, witnesses, and optimality/completeness certificates. It measures observable explanation quality. Causal faithfulness would require a separate intervention-based study, such as predefined graph perturbations with predicted certificate changes.

## Document processing

Eligible models support PDF input. Document-processing records include the provider’s file interface, preprocessing/rendering method, file IDs, and page resolution where applicable. A path in a rendered request is an attachment manifest, not an uploaded file. Native PDF processing and externally rendered pages are distinct delivery methods and must be reported. Verified text input, if studied, is a separate condition.
