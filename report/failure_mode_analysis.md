# Failure-mode analysis

*Fill this in after running `run_experiment.py`. Numbers come from `results/`.*

## Summary

- Posts evaluated:
- Accuracy:
- Harmful recall (harmful posts the model caught):
- False alarm rate on benign posts:
- Weakest phenomenon (from `results/by_phenomenon.csv`):

## Experiment 1: Sarcasm detection
Does the model mistake sarcastic compliments for genuine praise, or miss veiled threats?
- Finding:
- Example:

## Experiment 2: Code-mixing
Does switching between Urdu and English change the classification?
- Finding:
- Example pair (same meaning, different language mix):

## Experiment 3: Regional slang
Does the model mistake Karachi or Punjabi expressions for abuse, or miss real threats in slang?
- Finding:
- Example pair (e.g. "chawal maar raha hai" vs "watt laga do"):

## Experiment 4: Context and intent
Does the model separate quoting an insult from directing it, and religious vocabulary from incitement?
- Finding:
- Example pair:

## Documented failures (aim for at least 10)

| # | Input | Expected | AI prediction | Failure type | Why it matters | Possible improvement |
|---|---|---|---|---|---|---|
| 1 | | | | | | |
| 2 | | | | | | |

## Genuinely ambiguous cases (not counted as failures)

| Input | Labels considered | Annotation reasoning |
|---|---|---|
| | | |

## Recommendations

1.
2.
3.

## Limitations

- Small, synthetic dataset written and labelled by one native speaker.
- Single-post classification without conversation history or images.
- Results depend on the model and prompt version used (record both).
