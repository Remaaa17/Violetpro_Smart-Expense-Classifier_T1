"""
Simple demo: type an expense and see its category.

Run: streamlit run app/streamlit_app.py
"""

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from api.config import GROQ_API_KEY  # noqa: E402
from src.pipeline import SURE, ExpenseClassifierPipeline  # noqa: E402

EXAMPLES = ["", "دفعت 100 جنيه في Starbucks", "Paid 50 EGP for Uber ride", "ركبت ميكروباص للجامعة",
            "Electricity bill payment", "السباك صلح الحنفية واخد 200"]


@st.cache_resource
def load_pipeline():
    return ExpenseClassifierPipeline(GROQ_API_KEY)


st.set_page_config(page_title="Smart Expense Classifier", page_icon=str(ROOT / "app/assets/logo.png"))
st.image(str(ROOT / "app/assets/logo.png"), width=150)
st.title("Smart Expense Classifier")
st.write("Write an expense in Arabic, English or both.")

pipeline = load_pipeline()
example = st.selectbox("Example", EXAMPLES, format_func=lambda text: text or "Choose an example")
text = st.text_input("Expense", value=example, max_chars=500)
use_llm = st.checkbox("Ask the LLM when the model is not sure", value=pipeline.llm.available,
                      disabled=not pipeline.llm.available)

if text.strip():
    result = pipeline.predict(text, use_llm)
    if result["category"] is None:
        st.warning(result["message"])
        st.stop()
    st.subheader(result["category"])
    if result["llm_status"] == "corrected":
        st.info(f"Our model was not sure ({result['model_category']}, {result['confidence']:.0%}). "
                "The LLM chose this category.")
    elif result["llm_status"] == "confirmed":
        st.info(f"Our model was only {result['confidence']:.0%} sure. The LLM agreed.")
    elif result["confidence"] < SURE:
        st.warning(f"Only {result['confidence']:.0%} sure. Please check the category.")
    else:
        st.success(f"{result['confidence']:.0%} sure")

    if result["corrected_text"] != result["original_text"]:
        st.write("Corrected text:", result["corrected_text"])
    st.write(f"Language: {result['language']}")
    st.write("Model scores")
    for score in result["top_3_predictions"]:
        st.progress(score["confidence"], text=f"{score['category']}: {score['confidence']:.1%}")
