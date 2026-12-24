import re
import joblib
import streamlit as st

WORD = re.compile(r"[^\W\d_]+")
stop = set(open("reports/falam_stopwords.txt", encoding="utf-8").read().split())
model = joblib.load("reports/topic_model.joblib")

st.title("Falam NLP Toolkit")
st.write("Paste Falam text to find stop words and predict the topic.")

text = st.text_area("Falam text", height=200)

if text:
    words = WORD.findall(text.lower())
    n_stop = sum(w in stop for w in words)

    col1, col2 = st.columns(2)
    col1.metric("Words", len(words))
    col2.metric("Stop words", f"{n_stop} ({n_stop / max(len(words), 1):.0%})")

    highlighted = re.sub(
        r"[^\W\d_]+",
        lambda m: f"<span style='color:#999'>{m.group(0)}</span>"
                  if m.group(0).lower() in stop else f"<b>{m.group(0)}</b>",
        text,
    )
    st.markdown(highlighted, unsafe_allow_html=True)

    probs = model.predict_proba([text])[0]
    best = probs.argmax()
    topic = model.classes_[best] if probs[best] >= 0.5 else "uncertain"
    st.subheader(f"Topic: {topic} ({probs[best]:.0%})")
    st.bar_chart(dict(zip(model.classes_, probs)))