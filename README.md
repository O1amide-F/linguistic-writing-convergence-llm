# Linguistic Similarity in LLM-Assisted Writing

This project examines whether AI-assisted essays become structurally more similar to one another and to GPT-generated writing, and whether either form of convergence remains observable after assistance is removed. It builds on the MulDiLoC-HAP corpus introduced by [Gan et al. (2026)](https://aclanthology.org/2026.lrec-1.882/), using eight sentence-structure measurements to calculate distances between essays.

The analysis includes 1,740 human essays from 580 writers and 900 newly generated GPT-4.1 essays. Writers are compared before assistance, during assistance, and three weeks after assistance is removed. Changes are measured relative to the Natural group, which writes independently throughout all three sessions.

## Findings

![Figure 4: Estimated additional structural convergence with adjusted confidence intervals](results/main_findings.png)

| Comparison | During AI assistance | Following AI assistance |
| --- | ---: | ---: |
| Human–human | 0.558 [0.131, 0.986] | −0.006 [−0.452, 0.439] |
| Human–GPT | 0.426 [0.104, 0.747] | 0.068 [−0.226, 0.362] |

Positive values indicate additional convergence relative to the Natural group. The brackets show Bonferroni-adjusted confidence intervals targeting 95% simultaneous coverage across the four comparisons. Both forms of convergence are detectable during assistance, but the evidence for convergence in subsequent independent writing is inconclusive. These distances do not measure writing quality or all aspects of writing style.

## Reproduce the analysis

Use Python 3.12. From the repository directory, create a virtual environment:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

On Windows, use `py -3.12 -m venv .venv` and `.venv\Scripts\activate` instead. Then run:

```bash
python -m pip install -r requirements.txt
python scripts/run_analysis.py
python scripts/check_results.py
python scripts/group_distances.py
python scripts/make_figure.py
python tests/verify_release.py
```

The first analysis script calculates the convergence estimates and confidence intervals using 9,999 bootstrap repetitions. The remaining commands check the numerical results, calculate the group-level distances reported in Section 5.2, draw Figure 4, and verify the results against independent calculations. Outputs are saved in `results/`. No API key, new GPT generation, or spaCy installation is required for this analysis.

If your computer uses too many numerical-library threads, run the main analysis with `OPENBLAS_NUM_THREADS=2 OMP_NUM_THREADS=2 python scripts/run_analysis.py` on macOS or Linux.

## Repository contents

| Folder | Contents |
| --- | --- |
| `data/` | Numerical sentence-structure measurements and topic/condition metadata |
| `scripts/` | Analysis, verification, scoring, and figure generation |
| `results/` | Convergence estimates, bootstrap draws, group distances, and Figure 4 |
| `checks/` | Expected numerical results and records of earlier validation checks |
| `tests/` | Independent checks of the numerical analysis and figure |
| `docs/` | Methods, data sources, scoring instructions, generation settings, and AI-use disclosure |
| `third_party/` | Original linguistic scoring function and its license |

The analysis begins with the saved numerical measurements. Reproducing the original text-scoring validation and reference-selection experiments requires the relevant essay texts and earlier research files, which are not included here. Their results are documented in `checks/`. See [scoring instructions](docs/SCORING.md) for the separate Python 3.10 environment and [verification](docs/VERIFICATION.md) for the scope of the release checks.

## Methods and sources

The [methods](docs/METHODS.md) describe the distance calculations, topic matching, and bootstrap procedure. [Data documentation](docs/DATA.md) describes the participant selection and GPT reference collection. The three-week interval follows the original experimental design rather than an independently selected interval.

The original experiment and scoring function are credited to Gan et al. The contributions of this project are the distance-based comparisons, the complete five-topic GPT reference collection, and the longitudinal statistical analysis. See [references](REFERENCES.md), [third-party notices](THIRD_PARTY_NOTICES.md), and [AI use](docs/AI_USE.md).

The data retain source corpus pseudonymous identifiers. Raw participant essays and private records are not redistributed. The original source and course sharing requirements should be checked before making this repository public.
