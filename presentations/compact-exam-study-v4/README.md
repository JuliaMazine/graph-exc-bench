# Compact exam study presentation — version 4

English presentation of the frozen full-exam compact study. The main talk has 13 logical slides. The 14 optional backup slides are in a separate supplementary presentation. The main narrative follows the questions, benchmark, controlled settings, scoring, aggregate results and interpretation. One short program-versus-prose contradiction explains the primary outcome; detailed graph cases are reserved for questions.

## Files

- `output/graph-benchmark-progressive-v4.pptx`: successive-slide reveals for presenting.
- `output/graph-benchmark-static-v4.pptx` and `.pdf`: complete slides for sending to a professor.
- `output/graph-benchmark-supplement-v4.pptx` and `.pdf`: 14 standalone backup slides; excluded from both main decks.
- `output/speaker-notes-v4.md`: narration and methodological cautions, also embedded in the corresponding PPTX files.
- `output/slide-sources-v4.csv`: source links for each logical slide.
- `evidence/`: frozen primary records and derived statistical exports, retained without grading or statistical changes.

## Rebuild

Install `requirements.txt`, then run `python3 build_presentation.py`. Export the PPTX files with LibreOffice to produce PDFs. No model generations, submitted-program execution or grading changes are performed by the builder. Detailed evidence preparation is in `prepare_evidence.py`; it requires the original local study archive.

## Narrative revision

Removed the detailed Prim input and three graph audits from the main sequence. Added explicit study questions, accessible definitions of the two tracks and strict success, and a separate scope slide. The single main example uses the immediately visible contradiction between a verified 10-edge program output and an 8-edge written claim. It illustrates the metric, not the prevalence of an error type. All findings and denominators remain unchanged. Cream, black and pale-yellow styling and progressive reveals are retained.

## Licensing

The presentation builders and checking scripts are under [MIT](../../LICENSE).
Original slide content, figures and speaker notes are under
[CC BY 4.0](../../LICENSE-CC-BY-4.0). Embedded third-party task statements and diagrams,
source reproductions, and raw model-response evidence are excluded from these grants.
See [LICENSING.md](../../LICENSING.md) for scope and attribution.
