
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer


# Embedding model: converts text into numerical representations.
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Maximum approximate number of characters per knowledge chunk.
CHUNK_SIZE = 1000


def load_knowledge(source_path, chunk_size=CHUNK_SIZE):
    """
    Load Markdown knowledge files and divide their content into chunks.

    source_path can be either:
    - A directory containing Markdown files.
    - A single Markdown file.
    """

    path = Path(source_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Knowledge source not found: {path}"
        )

    # If a directory is supplied, collect all Markdown files.
    if path.is_dir():
        files = sorted(path.glob("*.md"))
    else:
        files = [path]

    if not files:
        raise ValueError(
            f"No Markdown files found in: {path}"
        )

    chunks = []

    for file_path in files:
        text = file_path.read_text(encoding="utf-8")

        paragraphs = [
            paragraph.strip()
            for paragraph in text.split("\n\n")
            if paragraph.strip()
        ]

        current_chunk = ""

        for paragraph in paragraphs:

            # Split unusually long paragraphs into smaller pieces.
            if len(paragraph) > chunk_size:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""

                for start in range(0, len(paragraph), chunk_size):
                    chunks.append(
                        paragraph[start:start + chunk_size]
                    )

            elif len(current_chunk) + len(paragraph) + 2 > chunk_size:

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

    if not chunks:
        raise ValueError(
            "The knowledge files are empty."
        )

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

    if not question.strip():
        return []

    if len(chunks) == 0:
        return []

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    # Compare the question with every stored knowledge chunk.
    similarities = np.dot(embeddings, question_embedding)

    # Retrieve the highest-scoring chunks.
    best_indexes = np.argsort(similarities)[::-1][:top_k]

    results = []

    for index in best_indexes:
        results.append({
            "text": chunks[index],
            "score": float(similarities[index])
        })

    return results
