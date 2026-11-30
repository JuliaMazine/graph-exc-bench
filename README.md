# Graph Exercise Benchmark

This project studies the correctness and explanation quality of agent-generated solutions to graph theory exercises. Solutions are collected before task-specific correctness assessment and evaluated through documented post-hoc assessment. Two solution tracks are compared:

- **Code:** executable Python solutions with mathematical justification.
- **No code:** mathematical solutions with explicit constructions and proofs.

The dataset comprises 48 exercises from four Russian exam papers (2024–2025). The revised methodology uses [structured text inputs](data/structured/README.md): Russian statements with explicit graph edges, weights, matrices, tables, and board cells. Sol and Qwen receive the same instance data without PDF/image attachments, so vision is not required. The study measures problem solving over the supplied representations.

The exam materials were provided by an instructor who teaches discrete mathematics at
Novosibirsk State University (NSU). This records how the copies were obtained; source
authorship and redistribution permission remain unconfirmed. See the
[source records](data/raw/sources.json) and [dataset notes](docs/dataset.md).

## Completed compact exam study

**Collection, initial AI assessment, mathematical double-checks and analysis are complete.**
A subsequent independent human review of all answers and grading was carried out;
no changes were requested. The [review record](docs/compact-exam-human-review.md)
documents its scope. The study evaluated all 47 eligible exam tasks
in six settings and both tracks: **564 scheduled responses**, 563 collected, all 564
assessed. One unresolved floor-plan task was excluded before collection.

Read the [paper-style report](docs/compact-exam-paper.md) for methods, findings,
uncertainty, examples and limitations. The [results package](docs/results/compact-exam-v1/README.md)
contains versionable CSV/JSON statistics and a [human review record](docs/compact-exam-human-review.md).

| Setting | Strict successes / scheduled | Strict success |
| --- | ---: | ---: |
| Qwen plain, thinking on | 6/94 | 6.4% |
| Qwen checklist, thinking on | 14/94 | 14.9% |
| Qwen plain, thinking off | 2/94 | 2.1% |
| SOL plain, high reasoning | 94/94 | 100.0% |
| SOL plain, medium reasoning | 91/94 | 96.8% |
| SOL checklist, high reasoning | 93/94 | 98.9% |

Strict success requires a complete correct solution, supporting mathematics, compliance
and verified output for code. These are **unblinded AI judgments**, with two greedy
coloring tasks graded conditionally on a course-specific interpretation that remains unresolved.
The report also shows results with those two tasks omitted: the condition ordering is
unchanged. Different providers and compute budgets prevent an equal-compute claim.

The [compact protocol](docs/compact-exam-study.md) is preserved verbatim as the frozen
precollection plan, including its historical future tense. The larger design was not
collected. Earlier calibration and six-task pilot results remain separate.

## Structure

| Path | Contents |
| --- | --- |
| `data/raw/` | Source PDFs and provenance/checksum manifest |
| `data/extracted/` | Optional raw and encoding-repaired text |
| `data/tasks/` | PDF exercise locators, review status, and optional transcriptions |
| `data/structured/` | Machine-readable instances, text exports, schema, and review provenance |
| `prompts/` | Shared system prompt and condition-specific instructions |
| `configs/` | Experiment configuration template |
| `docs/` | Paper, completed study statistics, review handoff, dataset and methods |
| `templates/` | Run metadata, score sheet, post-hoc assessment, reference, and report templates |
| `scripts/` | Extraction, collection, validation, prompt rendering and results verification |
| `tests/` | Source integrity and prompt preparation checks |
| `results/` | Local experiment artifacts; ignored by Git |

## Tooling

Requires Python 3.10+; PDF extraction additionally requires Poppler.

```bash
python3 scripts/verify_compact_results.py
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

- [Completed study paper](docs/compact-exam-paper.md)
- [Statistics and provenance](docs/results/compact-exam-v1/README.md)
- [Human review record](docs/compact-exam-human-review.md)
- [Dataset and task review](docs/dataset.md)
- [Experimental protocol](docs/protocol.md)
- [Evaluation rubric](docs/evaluation.md)
- [Reproducibility and analysis](docs/reproducibility.md)

## License

Original project software is licensed under [MIT](LICENSE). Original research materials,
including the paper, slides, documentation and results tables, are licensed under
[CC BY 4.0](LICENSE-CC-BY-4.0), to the extent the contributors hold the relevant rights.

Original exam PDFs, copied or translated task content, structured source reproductions,
raw model responses and other third-party materials are excluded from these grants.
Exam redistribution permissions remain unconfirmed in [data/raw/sources.json](data/raw/sources.json).
See [LICENSING.md](LICENSING.md) for scope, exclusions and attribution.

Qwen prompt improvement exploration is isolated on `experiment/qwen14b-improvements`; see [the fixed language/checklist experiment](docs/qwen-improvements.md). That earlier pilot exploration is distinct from the completed compact exam study above; its historical plan is retained separately.
