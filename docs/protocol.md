# Experimental protocol

## Design

The primary input condition is the original PDF; reading and graph interpretation are part of measured performance. The experimental unit is task × model/version × condition × repetition. Subquestions remain within their source task. This is an agent-first study with post-hoc manual assessment. The comparison measures performance under two solution conditions, with correctness, explanation quality, compliance, and operational failures reported separately. No reference solutions are required before collection.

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

1. Select a manageable task batch and verify its PDF exercise locators without solving the exercises. If using pilot and main sets, keep them disjoint by source document and shared family.
2. Complete `configs/experiment.example.json` with model snapshots, provider settings, modality, language, budgets, runtime, and repetitions.
3. Pilot PDF readability, exercise selection, output conventions, and the general review rubric. Freeze selected task IDs, prompts, configuration, scoring rules, and repository revision before collection. Task-specific answers can be established afterward.
4. Use fresh sessions, seeded randomized order, and interleaved conditions. Retain the realized order.
5. Record exact requests, responses, tool calls, timing, usage, finish reasons, and all attempts. Retry only eligible provider failures under the fixed policy.
6. After retaining responses, manually assess both conditions against the source exercise and the same general mathematical criteria. Use `templates/assessment.json` to retain evidence, uncertainties, and checks. Execute code in isolation when available; execution alone does not establish correctness.
7. Develop task-specific checks or reference notes as needed during review. Date them and apply corrections consistently to every response for that task. Use independent checks for disputed claims; retain unresolved assessments when correctness cannot be established. A single researcher may review the study; report that limitation and any additional reviewer involvement.

Proposed starting point: one repetition per task/model/condition in a small batch; additional repetitions can be planned in a later frozen collection. Other defaults: 8,192 output tokens, 180 seconds per generation, no solution repairs or answer selection, and at most two retries for transport/provider failures. Final settings remain to be selected. Record reasoning-token accounting and truncation behavior; output limits do not establish compute equivalence.

## XAI scope

Explanation assessment covers graph modeling, argument validity, witnesses, and optimality/completeness certificates. It measures observable explanation quality. Causal faithfulness would require a separate intervention-based study, such as predefined graph perturbations with predicted certificate changes.

## Document processing

Use models with PDF support and record the provider’s file interface, preprocessing/rendering method, file IDs, and page resolution where applicable. A path in a rendered request is an attachment manifest, not an uploaded file. Native PDF processing and externally rendered pages are distinct delivery methods and must be reported. Verified text input, if studied, is a separate condition.
