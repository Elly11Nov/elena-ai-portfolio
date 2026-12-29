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
    """Retrieve relevant chunks using semantic and keyword matching."""

    if not question.strip() or len(chunks) == 0:
        return []

    # 1. Semantic similarity
    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    similarities = np.dot(embeddings, question_embedding)

    # 2. Extract meaningful keywords from the question
    stop_words = {
        "what", "which", "where", "when", "who", "why", "how",
        "does", "did", "has", "have", "had", "was", "were",
        "is", "are", "the", "and", "or", "for", "with", "from",
        "her", "his", "she", "he", "elena", "about", "tell",
        "me", "experience", "used", "use", "any", "particular"
    }

    keywords = {
        word.lower()
        for word in re.findall(r"\b[\w.+-]+\b", question)
        if len(word) > 1 and word.lower() not in stop_words
    }

    # 3. Score each chunk using semantic and keyword relevance
    results = []

    for index, chunk in enumerate(chunks):
        chunk_lower = chunk.lower()

        matched_keywords = sum(
            1 for keyword in keywords
            if keyword in chunk_lower
        )

        keyword_score = (
            matched_keywords / len(keywords)
            if keywords else 0
        )

        semantic_score = float(similarities[index])

        combined_score = (
            0.75 * semantic_score
            + 0.25 * keyword_score
        )

        results.append({
            "text": chunk,
            "score": combined_score,
            "semantic_score": semantic_score,
            "keyword_score": keyword_score
        })

    # 4. Rank by combined relevance
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # 5. Diversify results to reduce repeated employer passages
    selected = []
    employer_counts = {}

    employer_names = [
        "symantec",
        "arm",
        "expert system",
        "expert.ai",
        "adp hr solutions",
        "vulog",
        "amadeus",
        "appfire",
        "spitch",
        "world programming"
    ]

    for result in results:
        text_lower = result["text"].lower()

        employer = next(
            (
                name for name in employer_names
                if name in text_lower
            ),
            "other"
        )

        # Allow no more than two chunks per employer.
        if employer_counts.get(employer, 0) >= 2:
            continue

        selected.append(result)
        employer_counts[employer] = (
            employer_counts.get(employer, 0) + 1
        )

        if len(selected) >= top_k:
            break

    return selected

