"""Produce the paper's Figure 4 and a PNG preview for the README."""
from make_figure4 import draw
from settings import RESULTS
import matplotlib.pyplot as plt


def main():
    figure = draw(RESULTS / 'main_results.csv')
    figure.savefig(RESULTS / 'figure4.pdf')
    figure.savefig(RESULTS / 'main_findings.png', dpi=200)
    plt.close(figure)
    print('Saved results/figure4.pdf and results/main_findings.png')


if __name__ == '__main__':
    main()
