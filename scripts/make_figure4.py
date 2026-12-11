"""Draw Figure 4 using the primary Euclidean results and adjusted intervals."""
import argparse
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from settings import RESULTS


def draw(results):
    table = pd.read_csv(results)
    table = table[(table.variant == 'raw') & (table.metric == 'euclidean')]
    if len(table) != 4 or table.duplicated(['outcome', 'comparison']).any():
        raise ValueError('Expected four unique primary comparisons.')
    fig, panels = plt.subplots(1, 2, figsize=(6.5, 2.35), sharey=True, sharex=True)
    outcomes = ['human_to_human', 'human_to_GPT']
    titles = ['Similarity among writers', 'Similarity to GPT essays']
    for panel, outcome, title in zip(panels, outcomes, titles):
        for position, comparison in enumerate(['during', 'after']):
            row = table[(table.outcome == outcome) & (table.comparison == comparison)].iloc[0]
            estimate = row.estimate
            # Error bars use the saved lower/upper bounds, not newly calculated intervals.
            panel.errorbar(estimate, position,
                           xerr=[[estimate - row.family4_95_low], [row.family4_95_high - estimate]],
                           fmt='o', color='#342742', ecolor='#65518b', capsize=4,
                           elinewidth=1.7, markersize=4.5)
        panel.axvline(0, color='#999999', ls='--', lw=1)
        panel.set_yticks([0, 1], ['During help', 'After help'], fontsize=10)
        panel.set_ylim(1.45, -.45)
        panel.set_xlim(-.55, 1.05)
        panel.set_xticks([-.4, 0, .4, .8])
        panel.tick_params(axis='x', labelsize=10)
        panel.set_title(title, fontsize=10.5)
        panel.spines[['top', 'right']].set_visible(False)
    fig.supxlabel('Additional convergence relative to Natural', fontsize=11, y=.04)
    fig.subplots_adjust(left=.17, right=.98, bottom=.24, top=.86, wspace=.20)
    return fig


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results', nargs='?', type=Path, default=RESULTS / 'main_results.csv')
    parser.add_argument('--output', type=Path, default=RESULTS / 'figure4.pdf')
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig = draw(args.results)
    fig.savefig(args.output)
    plt.close(fig)
    print(f'Saved {args.output}')


if __name__ == '__main__':
    main()
