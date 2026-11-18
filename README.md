# Graph Exercise Benchmark

This project studies the correctness and explanation quality of agent-generated solutions to graph theory exercises. Solutions are collected before task-specific correctness assessment and evaluated through post-hoc manual review. Two solution conditions are compared:

- **Code:** executable Python solutions with mathematical justification.
- **No code:** mathematical solutions with explicit constructions and proofs.

The dataset comprises 48 exercises from four Russian exam papers (2024–2025). Agents receive the original PDF and a page/group/question locator. Extraction is optional. Experiments have not yet been conducted.

A separate [machine-readable condition](data/structured/README.md) provides all 48
tasks as JSON/JSONL and text, including graph edges, weights, matrices, tables,
and board cells. It has 47 AI-source-checked inputs and one unresolved floor-plan
candidate, with independent review pending. Render an image-free request with
`--input-mode structured`; no GPU is needed for task preparation.

## Structure

| Path | Contents |
| --- | --- |
| `data/raw/` | Source PDFs and provenance/checksum manifest |
| `data/extracted/` | Optional raw and encoding-repaired text |
| `data/tasks/` | PDF exercise locators, review status, and optional transcriptions |
| `data/structured/` | Machine-readable instances, text exports, schema, and review provenance |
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

Prompt rendering produces messages, an exercise locator, and the source PDF path with its checksum. The PDF is supplied through the provider’s file interface. Collection requires a verified exercise locator (`status: ready`); reference solutions are developed during assessment where necessary. The `--preview` flag marks preparation requests and is omitted for collection. Verified text input is available as a separate condition with `--input-mode text`.

Code submissions are self-contained scripts with embedded instance data and readable stdout. Model execution, task-specific grading, and code sandboxing are not implemented.

## Study workflow

1. **Task preparation.** A subset of the 48 exercises is selected, and its PDF page/group/question locators are verified. Verification is recorded in `review.locator_verified`, `review.reviewer`, and `review.reviewed_on`; verified tasks receive `status: ready`.
2. **Solution collection.** Models, conditions, and generation budgets are specified in the experiment configuration. Each response is collected in a fresh session and retained in its original form.
3. **Post-hoc assessment.** Responses are evaluated against the source exercises using `templates/assessment.json`. Assessment covers answers, constructions, proofs, and program output, with independent derivations or computational checks where necessary.
4. **Analysis.** Assessments distinguish correct, partially correct, incorrect, and unresolved responses. Review coverage is reported alongside success rates.

The study examines both task performance and the extent to which explanations support verification. Potential anchoring effects in post-hoc review are documented through uncertainty records and independent checks of difficult claims.

## Methodology

- [Dataset and task review](docs/dataset.md)
- [Experimental protocol](docs/protocol.md)
- [Evaluation rubric](docs/evaluation.md)
- [Reproducibility and analysis](docs/reproducibility.md)

Source attribution and redistribution permissions are recorded in `data/raw/sources.json` and remain unresolved. A repository license has not yet been selected.
