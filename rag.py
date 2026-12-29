from pathlib import Path
import re
import numpy as np
from sentence_transformers import SentenceTransformer

# Embedding model: converts text into numerical representations.
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Maximum approximate number of characters per knowledge chunk.
CHUNK_SIZE = 1000


def load_knowledge(source_path, chunk_size=CHUNK_SIZE):
    """
    Load Markdown files and create chunks that retain their
    heading context, including employer and project headings.
    """

    path = Path(source_path)

    if not path.exists():
        raise FileNotFoundError(
            f"Knowledge source not found: {path}"
        )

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
        lines = file_path.read_text(
            encoding="utf-8"
        ).splitlines()

        headings = []
        current_chunk = ""

        for line in lines:

            stripped_line = line.strip()

            # Track Markdown heading hierarchy.
            if stripped_line.startswith("#"):
                heading_level = len(stripped_line) - len(
                    stripped_line.lstrip("#")
                )

                heading_text = stripped_line[heading_level:].strip()

                # Remove headings at the same or deeper level.
                headings = [
                    item for item in headings
                    if item[0] < heading_level
                ]

                # Add the current heading once.
                headings.append(
                    (heading_level, heading_text)
                )

            if not stripped_line:
                continue

            # Include the full heading hierarchy as context.
            heading_context = "\n".join(
                heading[1] for heading in headings
            )

            content = (
                f"{heading_context}\n\n{stripped_line}"
                if heading_context
                else stripped_line
            )

            # Split content into manageable chunks.
            if len(current_chunk) + len(content) + 2 > chunk_size:
                if current_chunk:
                    chunks.append(current_chunk)

                current_chunk = content

            else:
                current_chunk = (
                    current_chunk + "\n\n" + content
                    if current_chunk
                    else content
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
    top_k=10
):
    """Find the most relevant knowledge chunks."""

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
