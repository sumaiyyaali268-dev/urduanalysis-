"""Run the full experiment: classify every post, evaluate, save results.

Usage:
    python run_experiment.py                 # classify with the LLM, then evaluate
    python run_experiment.py --evaluate-only # re-evaluate an existing results/predictions.csv
"""

import argparse
import json
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from preprocessing import add_features          # noqa: E402
from classifier import classify_dataframe       # noqa: E402
import evaluation as ev                         # noqa: E402

DATA = "data/urdu_posts.csv"
RESULTS = "results"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--evaluate-only", action="store_true")
    args = parser.parse_args()
    os.makedirs(RESULTS, exist_ok=True)

    if args.evaluate_only:
        df = pd.read_csv(f"{RESULTS}/predictions.csv")
    else:
        df = add_features(pd.read_csv(DATA))
        df = classify_dataframe(df)
        df.to_csv(f"{RESULTS}/predictions.csv", index=False)

    scored = ev.labelled(df)
    if scored.empty:
        print("No human labels yet. Fill in the human_label column in data/urdu_posts.csv first.")
        return

    metrics = ev.overall_metrics(scored)
    with open(f"{RESULTS}/metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)
    ev.per_category(scored).to_csv(f"{RESULTS}/per_category.csv", index=False)
    ev.by_group(scored, "language").to_csv(f"{RESULTS}/by_language.csv")
    ev.by_group(scored, "phenomenon").to_csv(f"{RESULTS}/by_phenomenon.csv")
    ev.plot_confusion(scored, f"{RESULTS}/confusion_matrix.png")
    ev.error_table(scored).to_csv(f"{RESULTS}/error_analysis.csv", index=False)

    print(json.dumps(metrics, indent=2))
    print("\nAccuracy by phenomenon:\n", ev.by_group(scored, "phenomenon"))
    print(f"\nSaved results to {RESULTS}/")


if __name__ == "__main__":
    main()
