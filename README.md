# Graph Exercise Benchmark

This project studies the correctness and explanation quality of agent-generated solutions to graph theory exercises. Solutions are collected before task-specific correctness assessment and evaluated through post-hoc manual review. Two solution conditions are compared:

- **Code:** executable Python solutions with mathematical justification.
- **No code:** mathematical solutions with explicit constructions and proofs.

The dataset comprises 48 exercises from four Russian exam papers (2024–2025). The revised methodology uses [structured text inputs](data/structured/README.md): Russian statements with explicit graph edges, weights, matrices, tables, and board cells. Sol and Qwen receive the same instance data without PDF/image attachments, so vision is not required. The study measures problem solving over the supplied representations.

There are 47 AI-source-checked inputs and one unresolved floor-plan candidate excluded from collection; independent review is pending. Earlier PDF and verified-text pilot results remain separate from this condition. This branch also includes the next structured-input Qwen calibration runner; earlier pilot artifacts remain in the separate pilot checkout. See [calibration setup](docs/calibration.md).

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
python3 scripts/structured_tasks.py validate
python3 -m unittest discover -s tests -v
python3 scripts/render_prompt.py g2024-e1-v1-q1 --track no_code --input-mode structured --output /tmp/graph-prompt.json
```

Structured prompt rendering produces system/track instructions, the selected statement and instance objects, a common interpretation legend, and a source locator, with an empty attachment list. Readiness is checked from the structured record; unresolved candidates are blocked. Reference solutions are developed separately during assessment. The older `pdf` and prose `text` modes remain available as separately reported conditions.

Code submissions are self-contained scripts with embedded instance data and readable stdout. A fixed settings calibration runner collects local Qwen responses. Submitted programs can be assessed with the isolated Python execution tooling; sandbox setup/probes and post-hoc review remain separate from collection.

The completed structured-input calibration has an [initial AI assessment](docs/calibration-assessment.md): 3/48 strict successes, with independent human validation pending. The matched [Sol follow-up and comparison](docs/structured-comparison.md) has 24/24 Sol strict successes versus Qwen direct 1/24 and thinking 2/24. All are unblinded AI review results on six development tasks, pending independent validation.

## Study workflow

1. **Task preparation.** Select from the 47 eligible structured tasks, audit source locators and graph/template families, and separate calibration from main evaluation. Freeze task JSON files and hashes, shared interpretation legend, prompts, configuration, and repository revision. Exclude `g2025-e1-v2-q3` until its transcription is resolved and reviewed.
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

Qwen prompt improvement exploration is isolated on `experiment/qwen14b-improvements`; see [the fixed language/checklist experiment](docs/qwen-improvements.md). Its outcomes remain pending until collection and assessment finish.
