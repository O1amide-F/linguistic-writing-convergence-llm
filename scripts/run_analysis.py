"""Repeat the final comparisons from saved numerical scores. No API calls."""
import json
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from scipy.stats import norm
from settings import (
    DATA, RESULTS, FEATURES, SESSIONS, CONDITIONS, REPEATS, HUMAN_SEED, GPT_SEED,
)


def load_scores(writers, filename, scales):
    """Keep exactly the same writer order for all three sessions."""
    table = pd.read_csv(DATA / filename)
    sessions = []
    for session in SESSIONS:
        rows = table[table.Session == session].set_index("ID")
        values = rows.loc[writers.ID, FEATURES].to_numpy() / scales
        sessions.append(values)
    return np.array(sessions)


def resample_counts(random, size, repeats):
    """Count how often each writer or reference is picked, with replacement."""
    probabilities = np.full(size, 1 / size)
    return random.multinomial(size, probabilities, size=repeats)


def compare_writers(writers, scores, metric):
    """Compare how spread out the assisted and no-AI essays became."""
    random = np.random.default_rng(HUMAN_SEED)
    weights = np.zeros((REPEATS, len(writers)))
    for indices in writers.groupby(["Condition", "sequence"]).groups.values():
        indices = np.array(list(indices))
        weights[:, indices] = resample_counts(random, len(indices), REPEATS)

    estimates = []
    bootstrap = []
    # Each contrast matches baseline and later topics separately.
    for later in [1, 2]:
        transitions = writers.Topic1 + "/" + writers[f"Topic{later + 1}"]
        topic_estimates = []
        topic_bootstrap = []
        for transition in sorted(transitions.unique()):
            group_estimates = []
            group_bootstrap = []
            for assisted in [False, True]:
                if assisted:
                    group = writers.Condition != "Nat"
                else:
                    group = writers.Condition == "Nat"
                indices = np.flatnonzero(group & (transitions == transition))
                size = len(indices)
                baseline = cdist(scores[0, indices], scores[0, indices], metric)
                later_distance = cdist(scores[later, indices], scores[later, indices], metric)
                change = baseline - later_distance
                # Each distinct pair appears twice; the denominator accounts for this.
                denominator = size * (size - 1)
                group_estimates.append(change.sum() / denominator)
                counts = weights[:, indices]
                # Multiplication counts every pair in each resampled group.
                pair_sums = ((counts @ change) * counts).sum(axis=1)
                group_bootstrap.append(pair_sums / denominator)
            # Subtract the Natural reduction from the assisted reduction.
            topic_estimates.append(group_estimates[1] - group_estimates[0])
            topic_bootstrap.append(group_bootstrap[1] - group_bootstrap[0])
        estimates.append(np.mean(topic_estimates))
        bootstrap.append(np.mean(topic_bootstrap, axis=0))
    return np.array(estimates), np.array(bootstrap).T


def group_distances(values, weights, topic_groups):
    """Average within each full topic sequence, then give sequences equal weight."""
    averages = []
    for indices in topic_groups:
        counts = weights[:, indices, None]
        total = (values[:, indices, :] * counts).sum(axis=1)
        averages.append(total / counts.sum(axis=1))
    return np.mean(averages, axis=0)


def gpt_contrast(values, weights, control_groups, assisted_groups):
    control = group_distances(values, weights, control_groups)
    assisted = group_distances(values, weights, assisted_groups)
    control_change = control[:, 0, None] - control[:, 1:]
    assisted_change = assisted[:, 0, None] - assisted[:, 1:]
    return assisted_change - control_change


def compare_with_gpt(writers, scores, references, scales, metric):
    """Compare each essay with all 180 GPT essays on the same topic."""
    sequences = sorted(writers.sequence.unique())
    condition_groups = []
    for condition in CONDITIONS:
        for sequence in sequences:
            mask = (writers.Condition == condition) & (writers.sequence == sequence)
            condition_groups.append(np.flatnonzero(mask))
    control_groups = []
    assisted_groups = []
    for sequence in sequences:
        same_sequence = writers.sequence == sequence
        control_groups.append(np.flatnonzero(same_sequence & (writers.Condition == "Nat")))
        assisted_groups.append(np.flatnonzero(same_sequence & (writers.Condition != "Nat")))

    reference_scores = references[FEATURES].to_numpy() / scales
    distances = []
    for session in range(3):
        human_topics = writers[f"Topic{session + 1}"].to_numpy()
        same_topic = human_topics[:, None] == references.Topic.to_numpy()[None, :]
        if not np.all(same_topic.sum(axis=1) == 180):
            raise ValueError("Every human essay must have 180 matching GPT references.")
        distances.append(cdist(scores[session], reference_scores, metric) * same_topic)
    distances = np.array(distances)
    # The mask makes nonmatching topic distances zero; there are 180 matches per essay.
    average_distances = distances.sum(axis=2).T / 180
    ones = np.ones((1, len(writers)))
    estimate = gpt_contrast(average_distances[None, :, :], ones, control_groups, assisted_groups)[0]

    random = np.random.default_rng(GPT_SEED)
    bootstrap = np.empty((REPEATS, 2))
    # Draw reference essays within topic and requested variety.
    reference_groups = references.groupby(["Topic", "Variety"]).groups
    # Batches keep memory use small. The same writer draw follows all three essays.
    for start in range(0, REPEATS, 100):
        size = min(100, REPEATS - start)
        reference_weights = np.zeros((size, len(references)))
        for indices in reference_groups.values():
            indices = np.array(list(indices))
            reference_weights[:, indices] = resample_counts(random, len(indices), size)
        writer_weights = np.zeros((size, len(writers)))
        for indices in condition_groups:
            writer_weights[:, indices] = resample_counts(random, len(indices), size)
        session_averages = []
        for session in range(3):
            session_averages.append(reference_weights @ distances[session].T / 180)
        sampled = np.stack(session_averages, axis=2)
        bootstrap[start:start + size] = gpt_contrast(
            sampled, writer_weights, control_groups, assisted_groups,
        )
    return estimate, bootstrap


def main():
    RESULTS.mkdir(exist_ok=True)
    writers = pd.read_csv(DATA / "writers.csv")
    writers["sequence"] = writers.Topic1 + "/" + writers.Topic2 + "/" + writers.Topic3
    raw_scores = pd.read_csv(DATA / "human_raw.csv")
    # Fix the scale to all retained human baseline essays, including the control.
    scales = raw_scores[raw_scores.Session == "1st"][FEATURES].std(ddof=0).to_numpy()
    rows = []
    saved_bootstrap = {}
    # Four main comparisons: two outcomes, each during help and later without help.
    critical = norm.ppf(1 - 0.05 / (2 * 4))
    for variant in ["raw", "cleaned"]:
        scores = load_scores(writers, f"human_{variant}.csv", scales)
        references = pd.read_csv(DATA / f"gpt_{variant}.csv")
        for metric in ["euclidean", "cityblock"]:
            print(f"Running {variant}, {metric}...", flush=True)
            human_result = compare_writers(writers, scores, metric)
            gpt_result = compare_with_gpt(writers, scores, references, scales, metric)
            for outcome, result in [("human_to_human", human_result), ("human_to_GPT", gpt_result)]:
                estimates, bootstrap = result
                saved_bootstrap[f"{variant}_{metric}_{outcome}"] = bootstrap
                errors = bootstrap.std(axis=0, ddof=1)
                for index, comparison in enumerate(["during", "after"]):
                    estimate = estimates[index]
                    error = errors[index]
                    rows.append({
                        "variant": variant, "metric": metric, "outcome": outcome,
                        "comparison": comparison, "estimate": estimate,
                        "bootstrap_SE": error, "family4_95_low": estimate - critical * error,
                        "family4_95_high": estimate + critical * error, "critical": critical,
                    })
    results = pd.DataFrame(rows)
    results.to_csv(RESULTS / "main_results.csv", index=False)
    np.savez_compressed(RESULTS / "bootstrap.npz", **saved_bootstrap)
    method = {
        "writers": len(writers), "human_essays": len(raw_scores), "GPT_essays": 900,
        "features": FEATURES, "baseline_SD": scales.tolist(), "bootstrap_repeats": REPEATS,
        "human_seed": HUMAN_SEED, "GPT_seed": GPT_SEED,
        "positive_means": "Extra convergence relative to the no-AI group; not percentages.",
        "intervals": "Bonferroni normal intervals for four main contrasts, separately per metric and variant.",
        "status": "Exploratory, not preregistered. Euclidean/raw primary; Manhattan/cleaned sensitivity.",
    }
    (RESULTS / "run_settings.json").write_text(json.dumps(method, indent=2) + "\n")
    print("Finished. Results are in results/main_results.csv.")


if __name__ == "__main__":
    main()
