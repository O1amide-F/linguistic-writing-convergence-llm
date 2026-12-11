"""Reproduce the descriptive distances in Section 5.2 of the paper."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist, pdist
from settings import ROOT, DATA, RESULTS, FEATURES
from run_analysis import load_scores


def calculate():
    writers = pd.read_csv(DATA / 'writers.csv')
    writers['sequence'] = writers.Topic1 + '/' + writers.Topic2 + '/' + writers.Topic3
    raw = pd.read_csv(DATA / 'human_raw.csv')
    # Use the fixed baseline scale from the primary analysis, not group-specific scales.
    scales = raw.loc[raw.Session == '1st', FEATURES].std(ddof=0).to_numpy()
    scores = load_scores(writers, 'human_raw.csv', scales)
    refs = pd.read_csv(DATA / 'gpt_raw.csv')
    reference_scores = refs[FEATURES].to_numpy() / scales
    # Each human essay is compared only with references for its own topic.
    reference_distances = []
    for session in range(3):
        matching = writers[f'Topic{session + 1}'].to_numpy()[:, None] == refs.Topic.to_numpy()[None, :]
        if not np.all(matching.sum(axis=1) == 180):
            raise ValueError('Each essay must have 180 matching references.')
        reference_distances.append((cdist(scores[session], reference_scores) * matching).sum(axis=1) / 180)
    rows = []
    for outcome in ['HH', 'HG']:
        for later in [1, 2]:
            # HH uses two-session topic transitions; HG uses full three-session sequences.
            topics = writers.Topic1 + '/' + writers[f'Topic{later + 1}'] if outcome == 'HH' else writers.sequence
            for group in ['Natural', 'Assisted']:
                condition = writers.Condition == 'Nat' if group == 'Natural' else writers.Condition != 'Nat'
                distances = []
                for topic in sorted(topics.unique()):
                    indices = np.flatnonzero((topics == topic) & condition)
                    if outcome == 'HH':
                        # pdist returns each distinct unordered pair once.
                        distances.append([pdist(scores[s, indices]).mean() for s in [0, later]])
                    else:
                        distances.append([reference_distances[s][indices].mean() for s in [0, later]])
                baseline, followup = np.mean(distances, axis=0)
                rows.append(dict(outcome=outcome, time=['during', 'after'][later - 1], group=group,
                                 baseline=baseline, later=followup, reduction=baseline - followup))
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    # Retain compatibility with the command distributed with the paper source.
    parser.add_argument('repository', nargs='?', type=Path, default=ROOT)
    parser.add_argument('--output', type=Path, default=RESULTS / 'group_distances.csv')
    args = parser.parse_args()
    if args.repository.resolve() != ROOT:
        parser.error('Run the script belonging to the repository you want to analyze.')
    table = calculate()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output, index=False)
    print(table.to_string(index=False))


if __name__ == '__main__':
    main()
