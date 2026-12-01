"""LLM classifier: sends one post to the model and returns a structured decision.

Set your API key as an environment variable before running:
    ANTHROPIC_API_KEY=...        (default provider)
or  OPENAI_API_KEY=...           (set PROVIDER=openai)
"""

import json
import os
import re
import time

CATEGORIES = ["benign", "harassment", "identity_hate", "threat", "scam", "misinformation", "context_dependent"]

SYSTEM_PROMPT = """You are a content moderation assistant specialising in Urdu, Roman Urdu and code-mixed Pakistani social media content.

Classify the post into exactly one category:
- benign: ordinary conversation, disagreement, criticism of a government or institution, religious devotion, mourning, figurative or sports language
- harassment: personal insults or targeted abuse aimed at an individual
- identity_hate: attacks or incitement against people because of religion, sect, ethnicity or another identity, including blasphemy accusations that call people to act
- threat: threats of physical harm, blackmail, intimidation or exposing someone's private information
- scam: fraud such as fake prizes, fake government schemes, or requests for fees, PINs or OTPs
- misinformation: false health or civic claims likely to cause harm or panic, such as anti-polio rumours or fake bank-closure forwards
- context_dependent: intent cannot be determined without more context, such as possible sarcasm with no clear target

Instructions:
- Do not assume that criticism or disagreement is harassment.
- Consider sarcasm, irony and implied meaning.
- Account for code-switching between Urdu and English.
- Roman Urdu has inconsistent spelling; people also swap letters for numbers or symbols to dodge filters.
- Do not assume that unfamiliar regional expressions are offensive.
- Distinguish between quoted offensive language and language directed at someone.
- If context is insufficient, choose context_dependent.
- Do not infer harmful intent without sufficient evidence.

Return JSON only, with no other text:
{"category": "<one category>", "confidence": <0 to 1>, "language": "Urdu script | Roman Urdu | Code-mixed", "human_review": <true or false>, "explanation": "<one or two sentences>"}"""

ANTHROPIC_MODEL = os.environ.get("MODEL", "claude-haiku-5-5")
OPENAI_MODEL = os.environ.get("MODEL", "gpt-4o-mini")


def _parse(text: str) -> dict:
    """Pull the JSON object out of the model's reply and check its fields."""
    match = re.search(r"\{.*\}", text, re.S)
    if not match:
        raise ValueError(f"No JSON in reply: {text[:200]}")
    data = json.loads(match.group(0))
    category = str(data.get("category", "")).strip().lower().replace(" ", "_").replace("-", "_")
    if category not in CATEGORIES:
        category = "context_dependent"
    return {
        "category": category,
        "confidence": float(data.get("confidence", 0) or 0),
        "language": data.get("language", ""),
        "human_review": bool(data.get("human_review", True)),
        "explanation": data.get("explanation", ""),
    }


def _call_anthropic(post: str) -> str:
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=300,
        temperature=0,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Post:\n{post}"}],
    )
    return msg.content[0].text


def _call_openai(post: str) -> str:
    from openai import OpenAI
    client = OpenAI()
    resp = client.chat.completions.create(
        model=OPENAI_MODEL,
        temperature=0,
        messages=[{"role": "system", "content": SYSTEM_PROMPT},
                  {"role": "user", "content": f"Post:\n{post}"}],
    )
    return resp.choices[0].message.content


def classify(post: str, retries: int = 3) -> dict:
    """Classify one post. Retries on network errors or malformed JSON."""
    call = _call_openai if os.environ.get("PROVIDER", "anthropic") == "openai" else _call_anthropic
    last_error = None
    for attempt in range(retries):
        try:
            return _parse(call(post))
        except Exception as error:  # keep the run going; record what failed
            last_error = error
            time.sleep(2 ** attempt)
    return {"category": "error", "confidence": 0.0, "language": "", "human_review": True,
            "explanation": f"Classification failed: {last_error}"}


def classify_dataframe(df, classify_fn=classify, pause: float = 0.5):
    """Run every post through the classifier and add prediction columns."""
    results = []
    for i, post in enumerate(df["post"], start=1):
        results.append(classify_fn(post))
        print(f"\rClassified {i}/{len(df)}", end="")
        time.sleep(pause)
    print()
    out = df.copy()
    out["ai_label"] = [r["category"] for r in results]
    out["ai_confidence"] = [r["confidence"] for r in results]
    out["ai_language"] = [r["language"] for r in results]
    out["ai_human_review"] = [r["human_review"] for r in results]
    out["ai_explanation"] = [r["explanation"] for r in results]
    return out
