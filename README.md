# Can AI understand Urdu internet culture?

**An Urdu and Roman Urdu content moderation classifier, tested for where it fails.**

Pakistani users post in Urdu script, in Roman Urdu with no fixed spelling, and in Urdu mixed with English. They use sarcasm, regional slang, religious vocabulary and deliberate misspellings. This project tests whether a large language model can separate harmful content from ordinary disagreement, sarcasm and everyday Pakistani internet language, and documents exactly where it goes wrong.

The contribution here is not a new model. It is the moderation framework, a hand-labelled dataset, a systematic evaluation and a failure-mode analysis.

**Public dashboard:** https://YOUR_USERNAME.github.io/urdu-moderation-classifier/ (no login needed)  
**Live AI demo:** https://YOUR-APP.streamlit.app

## How it works

1. **Dataset**: about 100 fictional posts across Urdu script, Roman Urdu and code-mixed text, each tagged with a language phenomenon and labelled by a native speaker using written [annotation guidelines](data/annotation_guidelines.md).
2. **Preprocessing** (`src/preprocessing.py`): keeps the original post, detects script, and normalises obfuscation such as `k@f1r`, `W h a t s A p p` and stretched letters.
3. **Classifier** (`src/classifier.py`): sends each post to an LLM with a policy prompt and gets back structured JSON: category, confidence, language, human-review flag and explanation.
4. **Evaluation** (`src/evaluation.py`): accuracy, precision, recall and F1, a confusion matrix, results by language and by phenomenon, and an error table.
5. **Failure analysis** ([report](report/failure_mode_analysis.md)): four experiments on sarcasm, code-mixing, regional slang, and context and intent.

## Categories

`benign`, `harassment`, `identity_hate`, `threat`, `scam`, `misinformation`, `context_dependent`. The last one matters most: when intent depends on missing context, the model should say so and send the post to a human instead of guessing.

## Results

*To be filled in from `results/metrics.json` after the run.*

| Metric | Result |
|---|---|
| Accuracy | |
| Macro F1 | |
| Harmful recall | |
| False alarms on benign posts | |

![Confusion matrix](results/confusion_matrix.png)

## Run it

**Google Colab (easiest):** open `notebooks/moderation_experiment.ipynb` in Colab and run the cells in order.

**Locally:**
```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your_key      # or: export PROVIDER=openai OPENAI_API_KEY=your_key
python run_experiment.py
```

## Publish it (free, no login for visitors)

**1. Public dashboard (GitHub Pages).** After running the notebook, export the results:
```bash
python scripts/export_dashboard.py --model "claude-haiku-5-5" --live-demo-url "https://YOUR-APP.streamlit.app"
```
This writes `docs/data.json`. Commit it, then in the repo go to **Settings > Pages**, choose **Deploy from a branch**, branch `main`, folder `/docs`. The dashboard shows the labelled dataset, AI verdicts, charts, confusion matrix and failures, and runs the rules stage live in the visitor's browser.

**2. Live AI demo (Streamlit Community Cloud).** At share.streamlit.io, create an app from this repo with main file `app.py`. In the app's **Settings > Secrets**, add `ANTHROPIC_API_KEY = "your key"`. Visitors can classify their own posts; the key stays on the server, and each session is capped at 15 posts to limit cost.

## Project structure

```
data/urdu_posts.csv                 dataset and human labels
data/annotation_guidelines.md       labelling rules, written before labelling
src/preprocessing.py                script detection and normalisation
src/classifier.py                   LLM prompt and JSON parsing
src/evaluation.py                   metrics, confusion matrix, error table
notebooks/moderation_experiment.ipynb   step-by-step Colab notebook
results/                            predictions, metrics and charts (generated)
scripts/export_dashboard.py         exports results to docs/data.json
docs/index.html                     public dashboard (GitHub Pages)
app.py                              live AI demo (Streamlit)
report/failure_mode_analysis.md     findings, documented failures, recommendations
```

## Limitations

This is a small research prototype, not a production moderation system. The dataset is synthetic and labelled by one annotator, posts are classified without conversation history or images, and results depend on the model and prompt version.

## Author

Sumaiyya Ali · [Portfolio](https://sumaiyyaali268-dev.github.io/portfolio2/) · [LinkedIn](https://linkedin.com/in/sumaiyya-ali-46359325b)
