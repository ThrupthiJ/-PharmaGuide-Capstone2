
import streamlit as st
import tempfile
import os

from src.agents import answer_question
from src.ingestion import ingest_pdf
from src.retrieval import get_retriever

st.set_page_config(
    page_title="PharmaGuide Assistant",
    page_icon="💊",
    layout="wide"
)

st.title("💊 PharmaGuide Assistant")
st.caption("AI-powered pharmaceutical drug information assistant")

with st.sidebar:
    st.header("System Status")
    try:
        retriever = get_retriever()
        count = retriever.collection.count() if retriever.collection else 0
        st.metric("Indexed chunks", count)
    except Exception as e:
        st.warning("Knowledge base is not initialized.")

    st.divider()
    st.header("Upload Drug Label")
    uploaded_file = st.file_uploader("Upload a PDF", type=["pdf"])
    drug_name = st.text_input("Drug name", "Uploaded drug label")

    if st.button("Index PDF") and uploaded_file:
        with tempfile.NamedTemporaryFile(
            delete=False, suffix=".pdf"
        ) as temp:
            temp.write(uploaded_file.getvalue())
            temp_path = temp.name

        try:
            with st.spinner("Indexing PDF..."):
                result = ingest_pdf(temp_path, drug_name)
            st.success("PDF indexed successfully!")
            st.json(result)
        except Exception as e:
            st.error(str(e))
        finally:
            os.unlink(temp_path)

question = st.chat_input("Ask a pharmaceutical question")

if question:
    with st.chat_message("user"):
        st.write(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching pharmaceutical information..."):
                answer, sources = answer_question(question)

            st.markdown(answer)

            if sources:
                with st.expander("View sources"):
                    st.write(sources)

        except Exception as e:
            st.error(f"Unable to answer: {e}")

st.divider()
st.caption(
    "This assistant does not replace a qualified healthcare professional."
)
