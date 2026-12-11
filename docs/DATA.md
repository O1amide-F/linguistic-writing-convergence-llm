# What the data files contain

This repository distributes numerical features and minimal study metadata, not participant essay text, demographic profiles, personal correspondence, or API credentials. Participant IDs are the source corpus's pseudonymous IDs, so scores can still be traced to that public source. They should not be described as impossible to link.

| File | Rows | Meaning |
| --- | --- | --- |
| `writers.csv` | 580 | ID, condition, and three topics, in fixed writer order. |
| `human_raw.csv` | 1,740 | Published eight-feature scores, one row per writer/session. Primary. |
| `human_cleaned.csv` | 1,740 | Recomputed scores after the fixed minimal formatting cleanup. Sensitivity. |
| `gpt_raw.csv` | 900 | Eight-feature scores of fresh raw GPT-4.1 references. Primary. |
| `gpt_cleaned.csv` | 900 | Corresponding scores after the same formatting cleanup. Sensitivity. |
| `checksums.json` | 5 entries | SHA-256 hashes of the five input CSVs. |

Human score files have `ID`, `Session`, and eight feature columns. Reference files have `ID`, `Topic`, `Variety`, and the eight feature columns. The `Variety` column on GPT references describes the requested variety, not independent verification that the text exhibits that variety. The five topics are dream, stereotype, technology, workplace, and disagreement.

## Selecting writers

Start with the consenting public human participants in Nat, Sty, Phr, or Par. Require all three essay texts to be nonblank and all eight syntactic features to be available in all three sessions. This gives the same frozen final cohort of 580 writers: Nat 129, Sty 148, Phr 145, Par 158. No writer was newly selected on the basis of the final effect estimates. The original study recruited 720 participants, of whom 693 are represented in the corpus; the public release has 682 consenting human participants, 588 with three nonblank texts, and 580 with complete syntactic scores.

The primary human scores are extracted from upstream `Corpus&Data/measures.csv`; writer metadata comes from `Corpus&Data/MulDiLoC-HAP.csv`. Source commit and file hashes are in `provenance.json`. The raw upstream corpus is retained in the private research backup and available from the credited source repository. It is not duplicated here.

## Fresh GPT references

The original public GPT set contained 540 texts across three topics. The two missing topics prevented a complete five-topic reference comparison. The final analysis uses a consistent **fresh set across all five topics**, not just a replacement for the missing two. There are 180 per topic and 36 per requested English variety within each topic: 900 total, comprising 25 pilot essays plus 875 later Batch outputs.

Requested model snapshot: gpt-4.1-2025-04-14. Temperature 0.75, top_p 1, presence penalty 0.3, frequency penalty 0.5, maximum output tokens 2048. The exact 25 topic/variety prompts and request settings are saved in `generation_prompts_and_settings.json`. The instruction asks for a 500-word essay in a specified English variety; actual output length may differ. The human-source paper's original assistance-model snapshot is not independently verified by the new references.

These files are **scores**, not the generated text. Original request/response records remain in the private final research archive, whose hash is recorded in `provenance.json`. New generation is not necessary to reproduce these statistics and would not reproduce identical sampled essays. No generation or billing code runs in this repository.

## Scoring checks and formatting

The tested scorer is spaCy 3.3.3 with en_core_web_sm 3.3.0, using the unchanged source-author function. All 1,740 retained human essays were rescored; 1,738 matched published values within 1e-7. The two known discrepancies were Session 3 IDs `a88a6ca9b47f4ddca29c3665e5248b36` and `e3460caa42464e8bbc4a9bc9112dca0e`. Published values remain primary. Replacing these with recomputed values changes the pooled later GPT estimate from 0.067954 to 0.067826.

The wider earlier reproduction audit compared 2,484 human and original-GPT essay records; 2,482 matched. Its 102 missing-score records and 33 IDs without matching texts could not be compared. These are audit record counts, not extra writers or the current sample size.

The fixed formatting rules remove an exact previously observed meta introduction, Markdown separators, leading heading/list markers, asterisks, and an initial Title label. Title wording, greetings, signatures, and other wording remain. Rules matched all 25 earlier pilot cleanups before full evaluation. Formatting changed in 33 human, 339 fresh GPT, and 257 old GPT texts. The cleaned analysis is a sensitivity check, not an attempt to rewrite essays into the same style. See `checks/cleaning_rules.json` and `checks/scoring_and_cleaning_summary.json`.

## What can be reproduced here?

All 16 final pooled statistical rows and the main graph can be regenerated from the included scores. The original text-scoring validation, reference-subset construction, and old/new reference checks were completed earlier; their summaries are preserved here. Their full raw-text workflows and historical analyses are in the separate private final analysis package. This focused repository does not claim to rerun every past experiment.
