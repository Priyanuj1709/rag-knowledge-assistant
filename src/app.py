"""Step 7: a web app for the Kestrel Home knowledge assistant.
Run it from the project folder with:  streamlit run src/app.py"""
from pathlib import Path

import streamlit as st

from answer import answer
from index import build_index, get_collection
from ingest import DATA_DIR, SUPPORTED

st.set_page_config(page_title="Kestrel Home Assistant")
st.title("Kestrel Home Assistant")
st.caption("Answers questions using only the policy documents of Kestrel Home (a fictional shop), "
           "and shows where each answer came from.")


def show(item: dict) -> None:
    with st.chat_message("user"):
        st.write(item["question"])
    result = item["result"]
    with st.chat_message("assistant"):
        if result.status == "answered":
            st.write(result.text)
        else:
            st.info(result.text)
        if result.sources:
            st.caption("Sources: " + "; ".join(result.sources))
        if result.uncited:
            st.warning("This answer has no source. Please check it with our support team.")
        with st.expander("How this answer was found"):
            st.write(f"Outcome: {result.status}")
            for number, found in enumerate(result.retrieved, start=1):
                st.markdown(f"**[{number}] {found.citation}** (distance {found.distance:.3f})")
                st.write(found.text)


with st.sidebar:
    st.header("Documents")
    uploaded = st.file_uploader("Add a PDF, Markdown or text file", type=["pdf", "md", "txt"])
    if uploaded is not None and st.button("Add document and rebuild index"):
        target = DATA_DIR / Path(uploaded.name).name
        target.write_bytes(uploaded.getvalue())
        with st.spinner("Reading and indexing the documents..."):
            count = build_index()
        st.success(f"Added {target.name}. The index now holds {count} chunks.")

    for path in sorted(DATA_DIR.iterdir()):
        if path.suffix.lower() in SUPPORTED:
            st.write(f"- {path.name}")
    st.caption(f"{get_collection().count()} chunks in the index")

if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    show(item)

question = st.chat_input("Ask about delivery, returns, payments, gift cards or your account")
if question:
    with st.spinner("Searching the documents..."):
        result = answer(question)
    item = {"question": question, "result": result}
    st.session_state.history.append(item)
    show(item)