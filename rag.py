from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


# The embedding model converts text into numerical representations.
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def load_knowledge(file_path):
    """Read the Markdown knowledge base and divide it into chunks."""

    path = Path(file_path)
    text = path.read_text(encoding="utf-8")

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        # Keep related paragraphs together, up to about 1,000 characters.
        if len(current_chunk) + len(paragraph) > 1000:

            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = paragraph

        else:
            current_chunk = (
                current_chunk + "\n\n" + paragraph
                if current_chunk
                else paragraph
            )

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def build_knowledge_index(chunks, model):
    """Convert every knowledge chunk into an embedding."""

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings


def retrieve_relevant_chunks(
    question,
    chunks,
    embeddings,
    model,
    top_k=4
):
    """Find the knowledge chunks most relevant to a question."""

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    # Compare the question with every stored knowledge chunk.
    similarities = np.dot(embeddings, question_embedding)

    # Get the indexes of the most relevant chunks.
    best_indexes = np.argsort(similarities)[::-1][:top_k]

    results = []

    for index in best_indexes:
        results.append({
            "text": chunks[index],
            "score": float(similarities[index])
        })

    return results
