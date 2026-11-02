# Graph Exercise Benchmark

Agent-first graph theory study for an XAI course: collect agent solutions, then manually review their correctness and explanations. You do not need to solve the 48 tasks or prepare reference answers before collection. The study compares two solution conditions:

- **Code:** executable Python solutions with mathematical justification.
- **No code:** mathematical solutions with explicit constructions and proofs.

The dataset comprises 48 exercises from four Russian exam papers (2024–2025). Agents receive the original PDF and a page/group/question locator. Extraction is optional. Experiments have not yet been conducted.

## Structure

| Path | Contents |
| --- | --- |
| `data/raw/` | Source PDFs and provenance/checksum manifest |
| `data/extracted/` | Optional raw and encoding-repaired text |
| `data/tasks/` | PDF exercise locators, review status, and optional transcriptions |
| `prompts/` | Shared system prompt and condition-specific instructions |
| `configs/` | Experiment configuration template |
| `docs/` | Dataset specification, protocol, evaluation, and analysis |
| `templates/` | Run metadata, score sheet, post-hoc assessment, reference, and report templates |
| `scripts/` | Extraction, validation, and prompt rendering |
| `tests/` | Source integrity and prompt preparation checks |
| `results/` | Local experiment artifacts; ignored by Git |

## Tooling

Requires Python 3.10+; PDF extraction additionally requires Poppler.

```bash
python3 scripts/validate.py
python3 -m unittest discover -s tests -v
python3 scripts/render_prompt.py g2024-e1-v1-q1 --track no_code --preview --output /tmp/graph-prompt.json
```

Prompt rendering produces messages, an exercise locator, and the source PDF path with its checksum. Attach that PDF through the provider’s file interface. Collection requires only a checked exercise locator (`status: ready`), not a reference solution; omit `--preview` for the final request. Verified text input is available as a separate condition with `--input-mode text`.

Code submissions are self-contained scripts with embedded instance data and readable stdout. Model execution, task-specific grading, and code sandboxing are not implemented.

## Workflow

1. Select a manageable first batch; all 48 exercises are available, but need not be attempted at once.
2. Check each selected PDF page/group/question locator, record `review.locator_verified`, `review.reviewer`, and `review.reviewed_on`, and set `status: ready`. No solving is needed at this stage.
3. Choose models, tracks, and budgets in the experiment config. Render requests and collect answers in fresh sessions, retaining the original responses before review.
4. Review the submitted answers against the source exercise using `templates/assessment.json`. Check constructions, proofs, and any code output; use a separate derivation or computation when needed to settle correctness.
5. Record correct, incorrect, partially correct, or unresolved assessments with evidence. Report review coverage alongside success; pending or unresolved answers are not silently treated as wrong.

The research asks how well agents solve these exercises and how checkable their explanations are under manual review. Post-hoc review can be influenced by the submitted answer; record uncertainty and use independent checks for difficult claims.

## Methodology

- [Dataset and task review](docs/dataset.md)
- [Experimental protocol](docs/protocol.md)
- [Evaluation rubric](docs/evaluation.md)
- [Reproducibility and analysis](docs/reproducibility.md)

Source attribution and redistribution permissions are recorded in `data/raw/sources.json` and remain unresolved. A repository license has not yet been selected.
