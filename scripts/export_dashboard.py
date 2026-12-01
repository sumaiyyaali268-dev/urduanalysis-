"""Export results/predictions.csv to docs/data.json for the public dashboard.

Run after the experiment:
    python scripts/export_dashboard.py --model "claude-haiku-5-5"
Then commit docs/data.json. GitHub Pages serves docs/ as the public dashboard.
"""

import argparse
import datetime
import json
import math
import os

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def clean(value):
    if value is None or (isinstance(value, float) and math.isnan(value)):
        return ""
    return value


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", default=os.path.join(ROOT, "results", "predictions.csv"))
    parser.add_argument("--out", default=os.path.join(ROOT, "docs", "data.json"))
    parser.add_argument("--model", default=os.environ.get("MODEL", ""))
    parser.add_argument("--live-demo-url", default="", help="Streamlit app URL, if deployed")
    args = parser.parse_args()

    df = pd.read_csv(args.predictions)
    posts = []
    for row in df.to_dict("records"):
        posts.append({
            "id": clean(row.get("id")),
            "post": clean(row.get("post")),
            "language": clean(row.get("language")),
            "phenomenon": clean(row.get("phenomenon")),
            "human_label": clean(row.get("human_label")),
            "annotation_note": clean(row.get("annotation_note")),
            "ai_label": clean(row.get("ai_label")),
            "ai_confidence": clean(row.get("ai_confidence")),
            "ai_human_review": bool(row.get("ai_human_review")) if clean(row.get("ai_human_review")) != "" else None,
            "ai_explanation": clean(row.get("ai_explanation")),
        })
    data = {
        "meta": {
            "model": args.model,
            "run_date": datetime.date.today().isoformat(),
            "live_demo_url": args.live_demo_url,
            "posts": len(posts),
        },
        "posts": posts,
    }
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"Wrote {len(posts)} posts to {args.out}")


if __name__ == "__main__":
    main()
