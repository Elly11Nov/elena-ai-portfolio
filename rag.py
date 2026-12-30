from pathlib import Path
import re
import numpy as np
from sentence_transformers import SentenceTransformer


# =========================================================
# 1. CONFIGURATION
# =========================================================

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

CHUNK_SIZE = 1600


# Employer names and recognised variations.
# These are used for direct employer-specific retrieval.

EMPLOYER_ALIASES = {
    "Symantec": [
        "symantec",
        "messagelabs"
    ],
    "ARM": [
        "arm"
    ],
    "Expert System": [
        "expert system",
        "expert.ai",
        "expert ai"
    ],
    "ADP HR Solutions": [
        "adp hr solutions",
        "adp"
    ],
    "Amadeus": [
        "amadeus"
    ],
    "VULOG": [
        "vulog"
    ],
    "Appfire": [
        "appfire",
        "appfire technologies"
    ],
    "Spitch": [
        "spitch"
    ],
    "World Programming": [
        "world programming"
    ],
    "Novartis": [
        "novartis"
    ],
    "Roche": [
        "roche"
    ],
    "European Parliament": [
        "european parliament"
    ],
    "Deutsche Bank": [
        "deutsche bank"
    ],
    "Philip Morris": [
        "philip morris"
    ],
    "Innovation": [
        "innovation uk"
    ],
    "Nokia": [
        "nokia"
    ],
    "GE Healthcare": [
        "ge healthcare"
    ],
    "Environment Agency": [
        "environment agency"
    ],
    "PTC": [
        "ptc"
    ]
}


def normalise_text(text):
    """Normalise text for reliable name matching."""

    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return " ".join(text.split())

def identify_employer(text):
    """Identify an employer mentioned in a heading or question."""

    normalised = normalise_text(text)

    # Check longer names first to avoid matching a shorter
    # alias when a more specific employer name is available.
    aliases = []

    for employer, names in EMPLOYER_ALIASES.items():
        for name in names:
            aliases.append((employer, normalise_text(name)))

    aliases.sort(
        key=lambda item: len(item[1]),
        reverse=True
    )

    for employer, alias in aliases:

        if not alias:
            continue

        if re.search(
            r"(?<!\w)" + re.escape(alias) + r"(?!\w)",
            normalised
        ):
            return employer
    return None

def identify_employers(text):
    """Identify all employers mentioned in a question."""

    normalised = normalise_text(text)

    aliases = []

    for employer, names in EMPLOYER_ALIASES.items():
        for name in names:
            aliases.append(
                (employer, normalise_text(name))
            )

    # Check longer names first.
    aliases.sort(
        key=lambda item: len(item[1]),
        reverse=True
    )

    found_employers = []

    for employer, alias in aliases:

        if not alias:
            continue

        if re.search(
            r"(?<!\w)" + re.escape(alias) + r"(?!\w)",
            normalised
        ):
            if employer not in found_employers:
                found_employers.append(employer)

    return found_employers

# =========================================================
# 2. LOAD KNOWLEDGE AND CREATE EMPLOYER-AWARE CHUNKS
# =========================================================

def load_knowledge(source_path, chunk_size=CHUNK_SIZE):
    """
    Load Markdown knowledge files.

    Preserve heading hierarchy and employer identity
    in every generated chunk.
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
        section_lines = []
        current_employer = None

        def save_section():
            """Save the current section as employer-aware chunks."""

            if not section_lines:
                return

            heading_context = "\n".join(
                f"{'#' * level} {heading}"
                for level, heading in headings
            )

            employer_label = (
                current_employer
                if current_employer
                else "Not specified"
            )

            prefix = (
                f"Source: {file_path.name}\n"
                f"Employer: {employer_label}\n"
            )

            if heading_context:
                prefix += heading_context + "\n"

            current_chunk = prefix

            for line in section_lines:

                line = line.strip()

                if not line:
                    continue

                proposed_chunk = (
                    current_chunk + "\n" + line
                )

                if (
                    len(proposed_chunk) > chunk_size
                    and current_chunk != prefix
                ):
                    chunks.append(current_chunk.strip())

                    current_chunk = prefix + "\n" + line

                else:
                    current_chunk = proposed_chunk

                # Handle an individual line longer than the
                # chunk size without losing its content.
                if len(current_chunk) > chunk_size * 2:
                    chunks.append(current_chunk.strip())
                    current_chunk = prefix

            if current_chunk.strip() != prefix.strip():
                chunks.append(current_chunk.strip())

        for line in lines:

            stripped_line = line.strip()

            heading_match = re.match(
                r"^(#{1,6})\s+(.+)$",
                stripped_line
            )

            if heading_match:

                # Save the content belonging to the previous
                # heading before moving to the next section.
                save_section()
                section_lines = []

                heading_level = len(
                    heading_match.group(1)
                )

                heading_text = (
                    heading_match.group(2).strip()
                )

                # Remove headings at the same or deeper level.
                headings = [
                    item for item in headings
                    if item[0] < heading_level
                ]

                headings.append(
                    (heading_level, heading_text)
                )

                # Identify the employer from the heading
                # hierarchy, retaining the parent employer
                # for headings underneath it.
                heading_text_all = " ".join(
                    item[1] for item in headings
                )

                detected_employer = identify_employer(
                    heading_text_all
                )

                if detected_employer:
                    current_employer = detected_employer

            elif stripped_line:
                section_lines.append(stripped_line)

        # Save the final section.
        save_section()

    if not chunks:
        raise ValueError(
            "The knowledge files are empty."
        )

    return chunks


# =========================================================
# 3. BUILD SEMANTIC KNOWLEDGE INDEX
# =========================================================

def build_knowledge_index(chunks, model):
    """Convert knowledge chunks into numerical embeddings."""

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings


# =========================================================
# 4. RETRIEVE RELEVANT KNOWLEDGE
# =========================================================

def retrieve_relevant_chunks(
    question,
    chunks,
    embeddings,
    model,
    top_k=14
):
    """
    Retrieve knowledge using two approaches:

    1. Direct employer matching for questions naming a company.
    2. Semantic similarity for general questions.

    Employer-specific questions return all chunks associated
    with that employer, regardless of their similarity score.
    """

    if not question or not question.strip():
        return []

    if len(chunks) == 0:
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

    # -----------------------------------------------------
    # A. Direct employer-specific retrieval
    # -----------------------------------------------------

    requested_employers = identify_employers(question)

    if requested_employers:

        employer_results = []

        for item in candidates:

            employer_match = re.search(
                r"^Employer:\s*(.+)$",
                item["text"],
                flags=re.MULTILINE
            )

            if not employer_match:
                continue

            chunk_employer = employer_match.group(1).strip()

            if chunk_employer in requested_employers:
                employer_results.append(item)

        if employer_results:

            employer_results.sort(
                key=lambda item: item["index"]
            )

            return [
                {
                    "text": item["text"],
                    "score": item["score"]
                }
                for item in employer_results
            ]

    # -----------------------------------------------------
    # B. Semantic retrieval for general questions
    # -----------------------------------------------------

    candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    selected = candidates[:top_k]

    return [
        {
            "text": item["text"],
            "score": item["score"]
        }
        for item in selected
    ]
