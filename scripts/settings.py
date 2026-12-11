"""Shared choices, kept in one place so they are easy to find."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RESULTS = ROOT / "results"
FEATURES = [
    "MeanClauseLength", "AvgDepLength", "DepTypeEntropy", "NominalDensity",
    "NPComplexity", "VPComplexity", "MeanNPLength", "PPDensity",
]
SESSIONS = ["1st", "2nd", "3rd"]
CONDITIONS = ["Nat", "Sty", "Phr", "Par"]
REPEATS = 9999
HUMAN_SEED = 2026112901
GPT_SEED = 2026111901

