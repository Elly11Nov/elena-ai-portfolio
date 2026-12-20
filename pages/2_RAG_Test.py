import streamlit as st
from sentence_transformers import SentenceTransformer

from rag import (
    load_knowledge,
    build_knowledge_index,
    retrieve_relevant_chunks
)

st.set_page_config(
    page_title="RAG Retrieval Test",
    page_icon="🔎"
)

st.title("🔎 Elena AI Portfolio — RAG Test")

st.write(
    "Ask a question about Elena's professional experience. "
    "The retrieval engine will search the knowledge base "
    "and display the most relevant passages."
)

@st.cache_resource
def initialise_rag():
    from pathlib import Path

    KB_PATH = Path(__file__).resolve().parent.parent / "kb"
    chunks = load_knowledge(KB_PATH)

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    embeddings = build_knowledge_index(chunks, model)

    return chunks, model, embeddings


try:
    with st.spinner("Loading knowledge base and embedding model..."):
        chunks, model, embeddings = initialise_rag()

    st.success(f"Knowledge base loaded: {len(chunks)} chunks.")

    question = st.text_input(
        "Enter a question",
        placeholder="For example: What is Elena's experience with REST APIs?"
    )

    if question:
        results = retrieve_relevant_chunks(
            question,
            chunks,
            embeddings,
            model,
            top_k=4
        )

        st.subheader("Retrieved information")

        for number, result in enumerate(results, start=1):
            with st.expander(
                f"Passage {number} — similarity: {result['score']:.3f}",
                expanded=True
            ):
                st.write(result["text"])

except Exception as error:
    st.error("The retrieval test could not run.")
    st.exception(error)
