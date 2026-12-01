"""Evaluation: compares AI predictions with human labels and finds failures."""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, confusion_matrix, classification_report

from classifier import CATEGORIES

HARMFUL = {"harassment", "identity_hate", "threat", "scam", "misinformation"}


def labelled(df: pd.DataFrame) -> pd.DataFrame:
    """Keep rows that have a human label and a valid AI prediction."""
    mask = df["human_label"].fillna("").str.strip().ne("") & df["ai_label"].ne("error")
    out = df[mask].copy()
    out["human_label"] = out["human_label"].str.strip().str.lower()
    out["correct"] = out["human_label"] == out["ai_label"]
    return out


def overall_metrics(df: pd.DataFrame) -> dict:
    y, p = df["human_label"], df["ai_label"]
    prec, rec, f1, _ = precision_recall_fscore_support(y, p, labels=sorted(set(y) | set(p)), average="macro", zero_division=0)
    harmful_true = y.isin(HARMFUL)
    harmful_pred = p.isin(HARMFUL)
    caught = (harmful_true & harmful_pred).sum()
    return {
        "posts_evaluated": int(len(df)),
        "accuracy": round(float(accuracy_score(y, p)), 3),
        "macro_precision": round(float(prec), 3),
        "macro_recall": round(float(rec), 3),
        "macro_f1": round(float(f1), 3),
        "harmful_recall": round(float(caught / harmful_true.sum()), 3) if harmful_true.sum() else None,
        "benign_false_alarm_rate": round(float(((y == "benign") & harmful_pred).sum() / (y == "benign").sum()), 3) if (y == "benign").sum() else None,
        "sent_to_human_review": round(float(df["ai_human_review"].astype(bool).mean()), 3),
    }


def per_category(df: pd.DataFrame) -> pd.DataFrame:
    report = classification_report(df["human_label"], df["ai_label"], labels=CATEGORIES, output_dict=True, zero_division=0)
    rows = [{"category": c, "precision": report[c]["precision"], "recall": report[c]["recall"],
             "f1": report[c]["f1-score"], "support": int(report[c]["support"])} for c in CATEGORIES]
    return pd.DataFrame(rows).round(3)


def by_group(df: pd.DataFrame, column: str) -> pd.DataFrame:
    """Accuracy split by a column such as language or phenomenon."""
    return (df.groupby(column)
              .agg(posts=("correct", "size"), accuracy=("correct", "mean"))
              .round(3).sort_values("accuracy"))


def plot_confusion(df: pd.DataFrame, path: str) -> None:
    cm = confusion_matrix(df["human_label"], df["ai_label"], labels=CATEGORIES)
    short = ["Benign", "Harass.", "Identity\nhate", "Threat", "Scam", "Misinfo", "Context"]
    fig, ax = plt.subplots(figsize=(7, 6))
    ax.imshow(cm, cmap="Oranges")
    ax.set_xticks(range(len(CATEGORIES)), short, fontsize=9)
    ax.set_yticks(range(len(CATEGORIES)), short, fontsize=9)
    ax.set_xlabel("AI prediction")
    ax.set_ylabel("Human label")
    ax.set_title("Confusion matrix: Urdu and Roman Urdu posts")
    for i in range(len(CATEGORIES)):
        for j in range(len(CATEGORIES)):
            if cm[i, j]:
                ax.text(j, i, cm[i, j], ha="center", va="center",
                        color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def error_table(df: pd.DataFrame) -> pd.DataFrame:
    """Every disagreement, with empty columns for your failure analysis."""
    errors = df[~df["correct"]].copy()
    errors["error_kind"] = [
        "missed harm" if h in HARMFUL and a not in HARMFUL else
        "false alarm" if h == "benign" and a in HARMFUL else
        "wrong category"
        for h, a in zip(errors["human_label"], errors["ai_label"])
    ]
    for col in ["failure_type", "why_it_matters", "possible_improvement", "genuinely_ambiguous"]:
        errors[col] = ""
    keep = ["id", "post", "language", "phenomenon", "human_label", "ai_label", "ai_confidence",
            "error_kind", "ai_explanation", "failure_type", "why_it_matters", "possible_improvement",
            "genuinely_ambiguous", "annotation_note"]
    return errors[[c for c in keep if c in errors.columns]]
