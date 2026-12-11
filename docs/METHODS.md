# How the calculations work

## Relationship to the original paper

Gan et al. (2026) already ask about homogenization and persistence, use these eight syntactic features, and include GPT as a condition. Their syntax analysis combines features into PC1 (39% of variance) and uses mixed-effects models. They also compare lexical diversity and nominalization patterns. This project extends that study by directly measuring average pairwise distances among writers and average distances to same-topic GPT examples, then comparing changes against the no-AI group. This is a different outcome, not a claim to introduce the broad question or GPT comparisons.


## Research questions and comparisons

The study asks whether structural convergence occurs during assistance (RQ1) and whether either form remains observable afterward (RQ2). For each question, it measures average pairwise distances among writers and average distances from human essays to 180 GPT references on the same topic.

For both, calculate baseline distance minus later distance. A positive change means the essays became closer. Subtract the no-AI group's change from the assisted group's change. This gives **extra convergence relative to no AI**.

These are different outcomes. Being closer to a model reference does not, by itself, show that writers became closer to one another.

## Follow-up interval

The three-week interval follows Gan et al. (2026, Section 2, p. 11287), whose follow-up primarily accounted for between-session variation. The delay provides a later independent writing task for examining whether convergence remains observable. The available interval is not an established optimal duration; a single follow-up does not establish when convergence changes.

## Measurements and scales

Use eight columns: MeanClauseLength, AvgDepLength, DepTypeEntropy, NominalDensity, NPComplexity, VPComplexity, MeanNPLength, PPDensity. Do not include TotalTokens or MLTD.

Divide each feature by its baseline standard deviation across the same 580 retained writers, using `ddof=0`. Keep these scales fixed across sessions, bootstrap draws, and raw/cleaned checks. Centering is unnecessary for pairwise distances. Euclidean distance is primary; Manhattan (`cityblock`) distance is secondary.

The feature names follow the original scoring function. The following definitions describe the actual computational measurements:

| Feature | Calculation |
| --- | --- |
| `MeanClauseLength` | All spaCy tokens divided by sentence count plus tokens with selected subordinate dependency labels (`ccomp`, `xcomp`, `advcl`, `acl`, `relcl`). |
| `AvgDepLength` | Mean token-position distance between a token and its grammatical head, excluding ROOT tokens. |
| `DepTypeEntropy` | Shannon entropy of the relative frequencies of dependency labels, using SciPy's natural-log default. |
| `NominalDensity` | Nouns ending in the specified nominalization suffixes per 100 tokens. |
| `NPComplexity` | Mean count of selected modifier/dependent labels (`amod`, `compound`, `prep`, `relcl`, `acl`, `nummod`) in spaCy noun chunks. |
| `VPComplexity` | Mean size of the dependency subtree of each token tagged VERB, excluding punctuation. |
| `MeanNPLength` | Mean token count of spaCy noun chunks. |
| `PPDensity` | Number of tokens tagged ADP (adpositions, including prepositions) divided by sentence count. |

The exact suffix list and implementation are in `third_party/author_syntactic.py`. These measurements approximate grammatical structure and do not represent all dimensions of writing style.

## Matching topics

**Among writers:** separately for S1–S2 and S1–S3, group writers by their baseline and later topic. Compute average distance over all distinct unordered writer pairs within assisted and no-AI groups. Give the six topic transitions equal weight. Assistance types and English varieties are pooled. The immediate and later topic mixtures differ, so these two estimates do not directly test a fading effect.

**Toward GPT:** compare every human essay with every GPT reference on the same topic. For each of the 12 full three-topic sequences, calculate mean changes in the assisted and no-AI groups. Give sequences equal weight. The pooled assisted group uses the observed assistance-type counts within each sequence.

## Uncertainty

Use 9,999 bootstrap repetitions. A bootstrap repeats the calculation with writers sampled with replacement, keeping each person's three essays together. Sample within condition and full-topic-sequence cells, preserving cell sizes.

For GPT comparisons, also sample references within topic and prompted English variety, preserving 36 references per cell. Share the same reference draw across human groups and sessions. Process draws in batches of 100. Seeds are 2026112901 for writer-to-writer comparisons and 2026111901 for GPT comparisons.

The writer-to-writer script uses counts to calculate all resampled pair distances efficiently. If one writer is picked twice, that pair's distance is zero; it remains in the denominator as a pair of distinct sample positions. `check_results.py` checks this against an independent explicit pair example.

Each final interval is estimate ± 2.497705 × bootstrap standard error. This is a Bonferroni normal interval for four main contrasts: two outcomes at two times. Apply the same adjustment separately to raw/cleaned variants and Euclidean/Manhattan distances. This does not correct for all historical analytical selection. GPT and human bootstrap draws are not treated as jointly paired across outcomes.

## Descriptive group distances and paper figure

`python scripts/group_distances.py` reproduces the group-level distances in Section 5.2. The raw Euclidean distances use the same baseline scaling and topic weights as the primary analysis. Baseline minus later distance gives each group’s reduction; assisted reduction minus Natural reduction reproduces the corresponding main contrast. `python scripts/make_figure.py` reproduces the paper’s updated confidence-interval plot. Neither command changes the bootstrap estimates.

## Reliability checks and their scope

- The simple pipeline reproduces all 16 final rows within absolute tolerance 1e-10.
- Both distance measures give the same overall pattern.
- The same modest formatting rules were applied to all groups. During-help estimates changed from 0.558 to 0.556 among writers, and 0.426 to 0.422 toward GPT. Later results remained uncertain.
- All 1,740 retained human essays were rescored. 1,738 reproduced published scores within 1e-7; the same two previously documented S3 discrepancies remained. Published human scores remain primary; recomputed and cleaned scores are sensitivity checks.
- Across 100 balanced half-sized GPT reference selections, immediate pooled GPT estimates ranged from 0.413 to 0.442. This describes variation in reference selection, not uncertainty about human participants. The saved summary is included; the subset-generation workflow remains in the private full analysis archive.
- Old/new reference comparisons used the same earlier six-transition weighting. Raw immediate estimates were 0.328 and 0.337. This is a point-estimate check, not a replacement for the main 12-sequence analysis.

The input checksums protect the frozen snapshot; they do not independently prove the original measurements are correct. The expected results came from the prior validated analysis, not from the simplified script.

## Limits

The analysis uses 580 complete-case writers from the 682 consenting public participants. There is one baseline and topics change. Fixed scales, conditional cell counts, bootstrap approximation, and unmodeled dependence between model generations limit uncertainty estimates and generalization. Assisted essays may directly incorporate model-generated text. Some features may overlap, giving related characteristics greater influence in the distance measure. The exact original assistance-model snapshot is unverified; the fresh references use gpt-4.1-2025-04-14. Do not infer persistence is exactly zero, a learning mechanism, or differences between help types from these pooled results.
