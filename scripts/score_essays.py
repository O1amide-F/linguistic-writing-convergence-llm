"""Optional: score a local CSV with ID and text columns in the separate spaCy environment."""
import argparse
import importlib.util
from pathlib import Path
import pandas as pd


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="CSV with ID and text columns; kept locally")
    parser.add_argument("output", help="Where to save the eight scores")
    arguments = parser.parse_args()
    import spacy
    import en_core_web_sm
    if spacy.__version__ != "3.3.3" or en_core_web_sm.__version__ != "3.3.0":
        raise RuntimeError("Use spaCy 3.3.3 and en_core_web_sm 3.3.0 for these research scores.")
    root = Path(__file__).resolve().parents[1]
    module_file = root / "third_party/author_syntactic.py"
    specification = importlib.util.spec_from_file_location("author_syntactic", module_file)
    author_code = importlib.util.module_from_spec(specification)
    specification.loader.exec_module(author_code)
    essays = pd.read_csv(arguments.input)
    if not {"ID", "text"}.issubset(essays.columns):
        raise ValueError("The input CSV needs ID and text columns.")
    if essays.ID.isna().any() or essays.ID.duplicated().any():
        raise ValueError("Every essay needs a unique, nonempty ID.")
    if essays.text.fillna("").str.strip().eq("").any():
        raise ValueError("Every essay needs nonempty text.")
    rows = []
    for essay in essays.itertuples(index=False):
        scores = author_code.analyze_essay(essay.text)
        rows.append({"ID": essay.ID, **scores})
    pd.DataFrame(rows).to_csv(arguments.output, index=False)
    print(f"Saved scores for {len(rows)} essays. These are structure measurements, not grades.")


if __name__ == "__main__":
    main()
