
from pathlib import Path
import re
import numpy as np
from sentence_transformers import SentenceTransformer

# Embedding model: keep the same model used by the existing application.
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# Target size for each knowledge chunk.
CHUNK_SIZE = 1600


def load_knowledge(source_path, chunk_size=CHUNK_SIZE):
    """
    Load Markdown knowledge files and create chunks based on
    their sections, retaining the heading hierarchy.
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
        section_content = []

        def save_section():
            """Split the current section into manageable chunks."""

            if not section_content:
                return

            heading_context = "\n".join(
                heading[1] for heading in headings
            )

            section_text = "\n".join(section_content).strip()

            if not section_text:
                return

            full_text = (
                f"Source: {file_path.name}\n"
                f"{heading_context}\n\n"
                f"{section_text}"
            )

            paragraphs = full_text.split("\n\n")
            current_chunk = ""

            for paragraph in paragraphs:

                paragraph = paragraph.strip()

                if not paragraph:
                    continue

                if (
                    current_chunk
                    and len(current_chunk) + len(paragraph) + 2
                    > chunk_size
                ):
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

        for line in lines:

            stripped_line = line.strip()

            # Detect Markdown headings.
            match = re.match(r"^(#{1,6})\s+(.+)$", stripped_line)

            if match:

                # Save the content under the previous heading.
                save_section()
                section_content = []

                heading_level = len(match.group(1))
                heading_text = match.group(2).strip()

                # Keep parent headings and replace headings
                # at the same or deeper level.
                headings = [
                    item for item in headings
                    if item[0] < heading_level
                ]

                headings.append(
                    (heading_level, heading_text)
                )

            elif stripped_line:
                section_content.append(stripped_line)

        # Save the final section in the file.
        save_section()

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
    top_k=14
):
    """
    Retrieve relevant knowledge while avoiding too many
    repeated chunks from the same section.
    """

    if not question.strip() or len(chunks) == 0:
        return []

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    similarities = np.dot(
        embeddings,
        question_embedding
    )

    candidates = []

    for index, chunk in enumerate(chunks):

        candidates.append({
            "text": chunk,
            "score": float(similarities[index]),
            "index": index
        })

    # Rank all chunks by semantic similarity.
    candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    # First, select the strongest chunk from each section.
    selected = []
    selected_indices = set()
    section_counts = {}

    candidate_pool = candidates[:max(top_k * 8, 40)]

    for item in candidate_pool:

        headings = [
            line.strip()
            for line in item["text"].splitlines()
            if line.strip().startswith("#")
        ]

        section = headings[-1] if headings else "General"

        if section_counts.get(section, 0) == 0:

            selected.append(item)
            selected_indices.add(item["index"])
            section_counts[section] = 1

            if len(selected) >= top_k:
                break

    # Then fill any remaining places with the next-best chunks,
    # allowing a second chunk from a section where useful.
    if len(selected) < top_k:

        for item in candidate_pool:

            if item["index"] in selected_indices:
                continue

            headings = [
                line.strip()
                for line in item["text"].splitlines()
                if line.strip().startswith("#")
            ]

            section = headings[-1] if headings else "General"

            if section_counts.get(section, 0) < 2:

                selected.append(item)
                selected_indices.add(item["index"])
                section_counts[section] = (
                    section_counts.get(section, 0) + 1
                )

            if len(selected) >= top_k:
                break

    # Return the selected chunks in relevance order.
    selected.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return [
        {
            "text": item["text"],
            "score": item["score"]
        }
        for item in selected
    ]


