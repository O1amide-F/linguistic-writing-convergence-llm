"""Independent numerical checks using explicit sampled essays, not weighted matrices."""
import sys
from pathlib import Path
import json
import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, cdist
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from settings import DATA, RESULTS, FEATURES, REPEATS, HUMAN_SEED, GPT_SEED, CONDITIONS
from make_figure4 import draw
import matplotlib.pyplot as plt


def check():
    writers = pd.read_csv(DATA / 'writers.csv')
    sequence = writers[['Topic1', 'Topic2', 'Topic3']].agg('/'.join, axis=1)
    writers['sequence'] = sequence
    assisted = writers.Condition.ne('Nat').to_numpy()
    # Confirm all analysis strata exist and support distinct writer pairs.
    assert sequence.nunique() == 12
    assert writers.groupby(['Condition', 'sequence']).ngroups == 48
    for later in (2, 3):
        topics = writers.Topic1 + '/' + writers[f'Topic{later}']
        assert topics.nunique() == 6
        assert pd.DataFrame({'topic': topics, 'assisted': assisted}).value_counts().min() >= 2
    raw = pd.read_csv(DATA / 'human_raw.csv')
    scales = raw.loc[raw.Session.eq('1st'), FEATURES].to_numpy().std(axis=0)
    assert np.all(scales > 0)
    np.testing.assert_allclose(scales, json.loads((RESULTS / 'run_settings.json').read_text())['baseline_SD'], atol=1e-12, rtol=0)
    table = pd.read_csv(RESULTS / 'main_results.csv')
    assert len(table) == 16
    critical = norm.ppf(1 - .05 / 8)
    # Reconstruct selected bootstrap samples exactly using the recorded RNG order.
    # Explicit repeats are then evaluated using pdist/cdist rather than matrix weights.
    h_rng = np.random.default_rng(HUMAN_SEED)
    selected = [[], [], []]
    for ids in writers.groupby(['Condition', 'sequence']).groups.values():
        ids = np.asarray(ids)
        counts = h_rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=REPEATS)
        for j in range(3):
            selected[j].extend(np.repeat(ids, counts[j]))
    raw_refs = pd.read_csv(DATA / 'gpt_raw.csv')
    rng = np.random.default_rng(GPT_SEED)
    selected_refs = [[], [], []]
    for ids in raw_refs.groupby(['Topic', 'Variety']).groups.values():
        ids = np.asarray(ids)
        counts = rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=100)
        for j in range(3):
            selected_refs[j].extend(np.repeat(ids, counts[j]))
    selected_gpt_writers = [[], [], []]
    for condition in CONDITIONS:
        for seq in sorted(sequence.unique()):
            ids = np.flatnonzero(writers.Condition.eq(condition) & sequence.eq(seq))
            counts = rng.multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=100)
            for j in range(3):
                selected_gpt_writers[j].extend(np.repeat(ids, counts[j]))

    def explicit_hh(scores, ids, metric):
        ids = np.asarray(ids)
        values = []
        for later in (1, 2):
            transitions = (writers.Topic1 + '/' + writers[f'Topic{later+1}']).to_numpy()
            differences = []
            for topic in sorted(set(transitions)):
                reductions = []
                for status in (False, True):
                    group = ids[(transitions[ids] == topic) & (assisted[ids] == status)]
                    reductions.append(pdist(scores[0, group], metric).mean() - pdist(scores[later, group], metric).mean())
                differences.append(reductions[1] - reductions[0])
            values.append(np.mean(differences))
        return values

    def explicit_hg(scores, refs, ids, ref_ids, metric):
        ids, ref_ids = np.asarray(ids), np.asarray(ref_ids)
        values = np.zeros((3, len(ids)))
        ref_topics = refs.Topic.to_numpy()[ref_ids]
        ref_scores = refs[FEATURES].to_numpy()[ref_ids] / scales
        for s in range(3):
            topics = writers[f'Topic{s+1}'].to_numpy()[ids]
            for topic in sorted(set(topics)):
                mask = topics == topic
                values[s, mask] = cdist(scores[s, ids[mask]], ref_scores[ref_topics == topic], metric).mean(axis=1)
        changes = []
        for seq in sorted(sequence.unique()):
            group_means = []
            for status in (False, True):
                group = (sequence.to_numpy()[ids] == seq) & (assisted[ids] == status)
                group_means.append(values[:, group].mean(axis=1))
            control, treated = group_means
            changes.append((treated[0] - treated[1:]) - (control[0] - control[1:]))
        return np.mean(changes, axis=0)

    with np.load(RESULTS / 'bootstrap.npz') as draws:
        assert len(draws.files) == 8
        for variant in ('raw', 'cleaned'):
            humans = pd.read_csv(DATA / f'human_{variant}.csv')
            refs = pd.read_csv(DATA / f'gpt_{variant}.csv')
            assert refs[['ID','Topic','Variety']].equals(raw_refs[['ID','Topic','Variety']])
            scores = np.stack([humans[humans.Session.eq(s)].set_index('ID').loc[writers.ID, FEATURES].to_numpy()/scales for s in ('1st','2nd','3rd')])
            for metric in ('euclidean', 'cityblock'):
                for outcome, direct in [('human_to_human', explicit_hh), ('human_to_GPT', explicit_hg)]:
                    subset = table[(table.variant == variant) & (table.metric == metric) & (table.outcome == outcome)].set_index('comparison').loc[['during','after']]
                    array = draws[f'{variant}_{metric}_{outcome}']
                    assert array.shape == (REPEATS, 2) and np.isfinite(array).all()
                    se = array.std(axis=0, ddof=1)
                    np.testing.assert_allclose(subset.bootstrap_SE, se, atol=1e-10, rtol=0)
                    np.testing.assert_allclose(subset.family4_95_low, subset.estimate - critical*se, atol=1e-10, rtol=0)
                    np.testing.assert_allclose(subset.family4_95_high, subset.estimate + critical*se, atol=1e-10, rtol=0)
                    if outcome == 'human_to_human':
                        original = direct(scores, np.arange(len(writers)), metric)
                        sampled = [direct(scores, ids, metric) for ids in selected]
                    else:
                        original = direct(scores, refs, np.arange(len(writers)), np.arange(len(refs)), metric)
                        sampled = [direct(scores, refs, ids, refs_ids, metric) for ids, refs_ids in zip(selected_gpt_writers, selected_refs)]
                    np.testing.assert_allclose(subset.estimate, original, atol=1e-10, rtol=0)
                    np.testing.assert_allclose(array[:3], sampled, atol=1e-10, rtol=0)
    print('Passed: all 16 independent point estimates, 48 explicit bootstrap values, and all 16 interval calculations.')
    keys = ['outcome', 'time', 'group']
    observed = pd.read_csv(RESULTS / 'group_distances.csv').sort_values(keys).reset_index(drop=True)
    expected = pd.read_csv(ROOT / 'checks/expected_group_distances.csv').sort_values(keys).reset_index(drop=True)
    assert observed[keys].equals(expected[keys])
    np.testing.assert_allclose(observed[['baseline','later','reduction']], expected[['baseline','later','reduction']], atol=1e-10, rtol=0)
    np.testing.assert_allclose(observed.baseline-observed.later, observed.reduction, atol=1e-10, rtol=0)
    primary = table[(table.variant=='raw') & (table.metric=='euclidean')]
    for row in primary.itertuples():
        key = 'HH' if row.outcome == 'human_to_human' else 'HG'
        groups = observed[(observed.outcome==key) & (observed.time==row.comparison)].set_index('group')
        np.testing.assert_allclose(groups.loc['Assisted','reduction']-groups.loc['Natural','reduction'], row.estimate, atol=1e-10, rtol=0)
    print('Passed: all eight descriptive rows and all four group-level contrasts.')
    fig = draw(RESULTS / 'main_results.csv')
    for panel, outcome in zip(fig.axes, ['human_to_human','human_to_GPT']):
        for errorbar, comparison in zip(panel.containers, ['during','after']):
            row = primary[(primary.outcome==outcome) & (primary.comparison==comparison)].iloc[0]
            np.testing.assert_allclose(errorbar.lines[0].get_xdata().astype(float), [row.estimate], atol=1e-12)
            segments = errorbar.lines[2][0].get_segments()[0]
            np.testing.assert_allclose(segments[:,0], [row.family4_95_low,row.family4_95_high], atol=1e-12)
    plt.close(fig)
    print('Passed: Figure 4 uses the correct four estimates and interval endpoints.')
    prompts = json.loads((ROOT/'docs/generation_prompts_and_settings.json').read_text())
    assert len(prompts) == 25
    assert {(p['topic'],p['english_variety']) for p in prompts} == set(zip(raw_refs.Topic,raw_refs.Variety))
    for p in prompts:
        assert (p['model_requested'],p['temperature'],p['top_p'],p['presence_penalty'],p['frequency_penalty'],p['max_tokens']) == ('gpt-4.1-2025-04-14',.75,1,.3,.5,2048)
    print('Passed: all 25 prompt settings and topic/variety coverage.')


if __name__ == '__main__':
    check()
