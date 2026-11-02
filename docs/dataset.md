# Dataset

The collection contains four two-page Russian exam papers, each with four exercise groups and three questions per group. Each numbered question, including its subquestions, is one task.

IDs follow `g<year>-e<exam>-v<group>-q<question>`. Groups are counted in document order: groups 1–2 occur on page 1 and groups 3–4 on page 2. On each page, question numbering restarts at 1 in the second group.

## PDF input (primary condition)

Each request includes the complete source PDF and identifies one target by page, group position, and question number. Both tracks receive identical PDF bytes and the same locator. Statements and graph diagrams are read directly by the agent.

`data/raw/sources.json` records source paths, SHA-256 digests, page counts, and provenance. `data/tasks/*.json` records source IDs, locators, and review status; `index.json` lists task IDs.

For collection, check only that the selected task's locator identifies the intended exercise. Record `locator_verified`, reviewer, and date, then set `status: ready`. A reference solution and `reference_verified` are not required; that optional legacy field may remain false or be omitted. Readiness means ready to send to an agent, not already solved or graded. This does not require transcribing the exercise. Correctness review happens after responses have been retained. Draft requests can be rendered with `--preview` for preparation and pilot setup.

The complete PDF exposes neighboring exercises as context. Keep this delivery scope constant across tracks and models, and group pilot/main splits by source document when using full PDFs. Additional shared graph/template families across documents should be grouped where necessary. Cropped-page or individual-exercise delivery would be a separate input condition.

## Optional transcription condition

Existing `*.ru.md` files and `data/extracted/` are unreviewed preparation artifacts. They are not read or attached in PDF mode. They may be retained as curator notes or used to develop a separate verified-text condition.

```bash
python3 scripts/extract_sources.py
```

Extraction requires Poppler. Encoding repair is heuristic; diagrams and visual annotations are absent and matrices may be reordered. Text-mode collection requires a complete source-checked transcription, including all graph data, with `transcription_verified: true` and the draft marker removed. Use `--input-mode text`; both tracks must receive that same transcription. No task-specific JSON I/O contract is required in either mode.

Topic and diagram labels are provisional curation metadata. References remain separate from agent inputs.
