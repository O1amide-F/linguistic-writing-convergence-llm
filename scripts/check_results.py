"""Check the inputs, pair calculation, and agreement with the saved final results."""
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.spatial.distance import cdist
from settings import ROOT, DATA, RESULTS, FEATURES


def main():
    checksums = json.loads((DATA / "checksums.json").read_text())
    for filename, expected_hash in checksums.items():
        actual_hash = hashlib.sha256((DATA / filename).read_bytes()).hexdigest()
        if actual_hash != expected_hash:
            raise ValueError(f"Input changed: {filename}")

    writers = pd.read_csv(DATA / "writers.csv")
    assert len(writers) == 580 and writers.ID.nunique() == 580
    assert writers.Condition.value_counts().to_dict() == {"Par": 158, "Sty": 148, "Phr": 145, "Nat": 129}
    for variant in ["raw", "cleaned"]:
        humans = pd.read_csv(DATA / f"human_{variant}.csv")
        references = pd.read_csv(DATA / f"gpt_{variant}.csv")
        assert len(humans) == 1740 and not humans.duplicated(["ID", "Session"]).any()
        assert set(humans.ID) == set(writers.ID)
        assert humans.groupby("ID").Session.nunique().eq(3).all()
        assert len(references) == 900 and references.ID.nunique() == 900
        assert references.groupby("Topic").size().eq(180).all()
        assert references.groupby(["Topic", "Variety"]).size().eq(36).all()
        assert np.isfinite(humans[FEATURES]).all().all()
        assert np.isfinite(references[FEATURES]).all().all()

    # An independent example checks the weighted pair formula, including repeated draws.
    examples = np.array([[0.0, 1.0], [3.0, 2.0], [1.0, 4.0]])
    picked = [0, 2, 2]
    counts = np.bincount(picked, minlength=len(examples))
    distances = cdist(examples, examples)
    weighted = counts @ distances @ counts / (len(picked) * (len(picked) - 1))
    pair_distances = []
    for first in range(len(picked)):
        for second in range(first + 1, len(picked)):
            difference = examples[picked[first]] - examples[picked[second]]
            pair_distances.append(np.linalg.norm(difference))
    np.testing.assert_allclose(weighted, np.mean(pair_distances), atol=1e-12)

    keys = ["variant", "metric", "outcome", "comparison"]
    expected = pd.read_csv(ROOT / "checks/expected_main_results.csv").sort_values(keys)
    actual = pd.read_csv(RESULTS / "main_results.csv").sort_values(keys)
    assert actual[keys].reset_index(drop=True).equals(expected[keys].reset_index(drop=True))
    columns = ["estimate", "bootstrap_SE", "family4_95_low", "family4_95_high", "critical"]
    np.testing.assert_allclose(actual[columns], expected[columns], rtol=0, atol=1e-10)
    print("Passed: inputs, sample counts, pair calculation, and all final result rows.")


if __name__ == "__main__":
    main()
