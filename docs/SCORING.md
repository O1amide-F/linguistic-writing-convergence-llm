# Optional: turn essay text into eight scores

You do not need this step to repeat the main statistical analysis. Use it only to score text again.

spaCy labels sentences, words, and their grammatical relationships. The authors' function then turns those labels into eight numbers. This function does not grade whether an essay is good.

Use a **separate Python 3.10 environment** for this older setup:

```bash
python3.10 -m venv .venv-scoring
source .venv-scoring/bin/activate
python -m pip install -r requirements-scoring.txt
python scripts/score_essays.py private/essays.csv private/scores.csv
```

On Windows, activate with `.venv-scoring\Scripts\activate`. This folder's `.gitignore` excludes `.venv-scoring/`.

The input CSV must have `ID` and `text` columns, with one unique ID per essay and quoted text when it contains commas or line breaks. This optional utility accepts one essay per row; it does not reconstruct the complete historical cleanup workflow or convert the original three-essay-wide corpus automatically. It saves only IDs and the eight measurements.

The tested setup uses Python 3.10.22, spaCy 3.3.3, and en_core_web_sm 3.3.0. The scoring requirements specify the previously recorded environment. The model and dependencies must be available for a fresh installation. Do not install them into the Python 3.12 analysis environment. The model wheel must remain downloadable to install from scratch.

Why this older setup? It empirically reproduced almost all comparable published measurements. This is a validated reproduction choice; the paper's version description alone does not establish every package version. Do not silently use a newer model: different grammatical labels can change the numbers.

`third_party/author_syntactic.py` preserves the authors' function and model loading. Only their original corpus-processing footer was omitted; it expected a different local CSV layout. The function itself is unchanged.

Raw essays and historical GPT responses are retained separately in the private final analysis backup. Main analysis in this repository begins with saved scores; no claim is made that numerical scores alone can reconstruct the original essay wording.
