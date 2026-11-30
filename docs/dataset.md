# Dataset

The collection contains 48 exercises from four two-page Russian exam papers (2024–2025), each with four groups and three numbered questions per group. Each question, including all subquestions, is one task. IDs follow `g<year>-e<exam>-v<group>-q<question>`. Groups 1–2 occur on page 1 and groups 3–4 on page 2; question numbering restarts within each group.

## Source provenance

The exam materials were provided by an instructor who teaches discrete mathematics at
Novosibirsk State University (NSU). The provider is identified by role rather than name.
This identifies the source of the copies; it does not establish that the provider
authored the questions or was acting on behalf of the university. Authorship and
redistribution permission remain unconfirmed in [data/raw/sources.json](../data/raw/sources.json).
The project licenses exclude the source exams and their reproductions; see
[LICENSING.md](../LICENSING.md).

## Primary input: structured text

[`data/structured/`](../data/structured/README.md) is the canonical input collection for the revised experiment. Each JSON record contains the complete Russian statement, typed instance objects, source PDF checksum and locator, and transcription-review provenance. Graph edges and weights, marked vertices and given matchings, relation tables, matrices, prices, and board cells are explicit. Tasks specified entirely by prose have an empty `objects` list.

Both models and both solution tracks receive identical instance data using `--input-mode structured`. The renderer adds a common interpretation legend and the task locator; there are no PDF or image attachments. References, topic labels, review metadata, and neighboring exercises are not included. The study evaluates mathematical reasoning over these supplied representations and does not require visual input from Qwen.

| Artifact | Use |
| --- | --- |
| `data/structured/tasks/<task_id>.json` | Canonical statement, objects, source locator/checksum, and review record |
| `data/structured/model-inputs.jsonl` | Model-safe instance export for the 47 checked tasks; add shared instructions/legend when making requests |
| `data/structured/tasks.jsonl` | Full 48-task curator inventory, including the unresolved candidate; not a model-input batch |
| `data/structured/text/<task_id>.ru.md` | Human-readable exports of statement and structured objects |
| `data/structured/manifest.json` | Record hashes and review counts |
| `data/structured/task.schema.json` | Interchange schema; semantic validation is also performed by the Python validator |

## Review and eligibility

Forty-seven records have `review.status: ai_source_checked`. The building door plan `g2025-e1-v2-q3` remains `needs_review` because some small door gaps are unresolved. It is excluded from the model-safe batch and rejected by the structured prompt renderer, including previews. Its candidate transcription is retained for curation.

All current transcription review is attributed to Codex with `reviewer_type: AI`; independent review is pending. An AI source check is not human validation. Eligibility for this input condition comes from the structured record, separately from the old PDF/text readiness flags in `data/tasks/`. Correctness references are not required before collection and remain separate from model inputs.

```bash
python3 scripts/structured_tasks.py validate
python3 scripts/render_prompt.py g2024-e1-v3-q2 \
  --track no_code --input-mode structured --output /tmp/structured-request.json
```

Validation checks inventory, PDF checksums/locators, graph consistency and initial matchings, matrix/table dimensions, board coordinates, and export consistency. An optional Poppler/Pillow check compares all 247 edges in eight dense drawings to rendered source pixels. Neither check proves the entire transcription is correct. After edits, run `python3 scripts/structured_tasks.py build` to regenerate derived exports, then validate and freeze a new dataset version.

## Representation and sampling

Vertex and room labels added by the curator identify objects without supplying solutions. `layout` coordinates preserve correspondence to drawings and do not imply distances, weights, or adjacency. Undirected edges are listed once; distinct edge IDs preserve distinct physical objects. Matrix rows/columns and relation semantics follow the source. Room plans use explicit room/door graphs; park plans retain physical fences and junctions, so movement between regions still requires modeling.

Transcription can simplify graph interpretation and some modeling steps. The same representation and common legend must be used for every model and track. Results describe this structured-text condition. Do not pool them with full-PDF or earlier verified-text results as if only the model had changed.

Task subsets and exclusions are frozen before collection. Split pilot/calibration and main tasks by source document and shared graph/template family where feasible, even though only the selected exercise is delivered. Record the family audit, remaining overlap, and any limitations on claims of generalization. Provisional topic/diagram labels alone do not establish family independence.

## Source archive and other input modes

`data/raw/sources.json` records source paths, digests, page counts, and provenance; the PDFs remain the curator's source of truth. `data/tasks/index.json` supplies the shared task inventory. Original `data/tasks/*.json`, `data/tasks/*.ru.md`, and `data/extracted/` remain unchanged preparation artifacts on this branch. The old `.ru.md` files are unreviewed extractions, distinct from the new `data/structured/text/` exports.

The existing `pdf` mode attaches the full source PDF and uses original locator-readiness flags. The existing `text` mode requires a separately verified prose transcription and `transcription_verified: true`. Neither mode is the revised primary condition. Full-PDF input exposes neighboring exercises and measures document/diagram interpretation, so any future use requires a separately reported design and provider delivery details. Poppler is needed to regenerate PDF extractions, not to consume structured inputs.

## Licensing

Original project software is under [MIT](../LICENSE); original research annotations,
results and compilation contributions are under [CC BY 4.0](../LICENSE-CC-BY-4.0),
to the extent the contributors hold the relevant rights. Source exam PDFs, copied or
translated task statements, diagrams and structured source reproductions are excluded.
The [source manifest](../data/raw/sources.json) retains their unconfirmed redistribution
status. See [LICENSING.md](../LICENSING.md) for the complete scope and attribution.
