"""UrduGuard live demo: type a post and get a moderation decision.

Deploy free on Streamlit Community Cloud:
1. Push this repository to GitHub.
2. At share.streamlit.io, create an app from the repo with main file app.py.
3. In the app's Settings > Secrets, add:  ANTHROPIC_API_KEY = "your key"
The key stays on the server; visitors never see it.
"""

import os
import sys

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
if "ANTHROPIC_API_KEY" in st.secrets:
    os.environ["ANTHROPIC_API_KEY"] = st.secrets["ANTHROPIC_API_KEY"]

from preprocessing import detect_script, normalise  # noqa: E402
from classifier import classify  # noqa: E402

LIMIT = 15  # posts per visitor session, to keep API costs small

NAMES = {
    "benign": "Benign", "harassment": "Harassment", "identity_hate": "Identity-based hate",
    "threat": "Threat", "scam": "Scam or fraud", "misinformation": "Misinformation",
    "context_dependent": "Context-dependent", "error": "Could not classify",
}
EXAMPLES = [
    "Wah bhai, kya zabardast intelligence hai tumhari",
    "Chawal maar raha hai tu, aisa kuch nahi hua",
    "Kal college ke bahar is ki watt laga do sab mil ke",
    "JazzCash ki taraf se Eid bonus! Link par click karke apna PIN darj karein",
    "BISP ki agli qist apne qareebi BISP center se wusool karein, kisi ko fee na dein",
    "Tujhe m@@r dunga agar phir nazar aaya",
]

st.set_page_config(page_title="UrduGuard live demo", page_icon="🛡️", layout="centered")
st.title("UrduGuard")
st.caption("Urdu, Roman Urdu and code-mixed content moderation · research prototype by Sumaiyya Ali")

st.session_state.setdefault("used", 0)
example = st.selectbox("Try an example, or write your own below", [""] + EXAMPLES)
post = st.text_area("Post", value=example, height=120, placeholder="Paste a post in Urdu, Roman Urdu or mixed…")

if st.button("Classify", type="primary", disabled=not post.strip()):
    if st.session_state.used >= LIMIT:
        st.warning("Demo limit reached for this session. Refresh later to try more.")
    elif not os.environ.get("ANTHROPIC_API_KEY"):
        st.error("The live model is not configured on this deployment.")
    else:
        st.session_state.used += 1
        with st.spinner("Reviewing…"):
            result = classify(post)
        cols = st.columns(3)
        cols[0].metric("Category", NAMES.get(result["category"], result["category"]))
        cols[1].metric("Confidence", f"{result['confidence']:.2f}")
        cols[2].metric("Human review", "Recommended" if result["human_review"] else "Not needed")
        st.write(f"**Why:** {result['explanation']}")
        with st.expander("Preprocessing"):
            st.write(f"Detected script: **{detect_script(post)}**")
            st.code(normalise(post), language=None)

st.divider()
st.caption("The AI advises; a human decides. This is a demonstration, not a production moderation system, "
           "and it is not affiliated with any platform. Posts you enter are sent to the model provider for classification.")
