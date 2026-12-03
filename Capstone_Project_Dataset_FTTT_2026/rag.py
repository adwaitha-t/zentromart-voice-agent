
from pathlib import Path
import re
import math
from collections import Counter


# --------------------------------------------------
# 1. CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
KB_DIR = BASE_DIR / "kb"

CHUNK_SIZE = 180
CHUNK_OVERLAP = 30

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "i", "my", "me", "we", "our", "can", "could",
    "do", "does", "did", "to", "of", "for", "and",
    "or", "in", "on", "it", "this", "that", "what",
    "how", "when", "where", "who", "why", "please",
    "you", "your", "would", "will", "be", "about",
    "tell", "explain", "give", "have", "has", "had"
}

# Supports headings such as:
# ## [WAR-2] ZentroMart Assured
# ### [RET-6] Reverse pickup and fees
HEADING_PATTERN = re.compile(
    r"(?m)^\s{0,3}#{1,6}\s+\[([A-Z][A-Z0-9_-]*-\d+)\]\s*(.*?)\s*$"
)

# Supports older section markers such as:
# **[SECTION-ID: REFUND-01]**
MARKER_PATTERN = re.compile(
    r"(?m)^\s*\*{0,2}\[SECTION-ID:?\s*([^\]]+)\]\*{0,2}\s*$"
)


# --------------------------------------------------
# 2. TOKENIZATION
# --------------------------------------------------

def tokenize(text):
    """Convert text into lowercase searchable words."""
    return re.findall(r"[a-z0-9]+", text.lower())


def get_query_terms(query):
    """Remove common words that contribute little to retrieval."""
    terms = set(tokenize(query))
    filtered = terms - STOP_WORDS
    return filtered if filtered else terms


# --------------------------------------------------
# 3. SPLIT DOCUMENTS INTO POLICY SECTIONS
# --------------------------------------------------

def split_into_sections(text):
    """
    Split Markdown documents by actual policy headings or
    legacy SECTION-ID markers.

    Each section keeps its identifier and heading.
    """
    headings = list(HEADING_PATTERN.finditer(text))

    if headings:
        sections = []

        for index, match in enumerate(headings):
            start = match.start()
            end = (
                headings[index + 1].start()
                if index + 1 < len(headings)
                else len(text)
            )

            section_text = text[start:end].strip()
            section_id = match.group(1).strip()
            section_title = match.group(2).strip()

            if section_text:
                sections.append({
                    "section_id": section_id,
                    "section_title": section_title,
                    "text": section_text
                })

        return sections

    # Backward compatibility with SECTION-ID marker files.
    markers = list(MARKER_PATTERN.finditer(text))

    if markers:
        sections = []

        for index, match in enumerate(markers):
            start = match.start()
            end = (
                markers[index + 1].start()
                if index + 1 < len(markers)
                else len(text)
            )

            section_text = text[start:end].strip()

            if section_text:
                sections.append({
                    "section_id": match.group(1).strip(),
                    "section_title": "",
                    "text": section_text
                })

        return sections

    # Documents without section identifiers remain searchable.
    text = text.strip()

    if not text:
        return []

    return [{
        "section_id": "No section ID",
        "section_title": "",
        "text": text
    }]


def split_long_section(section):
    """Split very long sections into overlapping chunks."""
    words = section["text"].split()

    if not words:
        return []

    chunks = []
    start = 0

    while start < len(words):
        chunk_text = " ".join(words[start:start + CHUNK_SIZE])

        chunks.append({
            **section,
            "text": chunk_text
        })

        if start + CHUNK_SIZE >= len(words):
            break

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks


def load_documents():
    """Load Markdown files and create section-aware chunks."""
    if not KB_DIR.exists():
        raise FileNotFoundError(
            f"Knowledge base folder not found: {KB_DIR}"
        )

    documents = []

    for path in sorted(KB_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8-sig").strip()

        if not text:
            continue

        for section in split_into_sections(text):
            for chunk in split_long_section(section):
                documents.append({
                    "source": path.name,
                    "section_id": chunk["section_id"],
                    "section_title": chunk["section_title"],
                    "text": chunk["text"]
                })

    return documents


# --------------------------------------------------
# 4. SEARCH POLICY SECTIONS
# --------------------------------------------------

def search_documents(query, documents, top_k=3, min_score=0.0):
    """
    Rank sections using TF-IDF-style keyword scoring.

    Returns source, section ID, text, score, matched terms,
    and query coverage.
    """
    if not query or not query.strip() or not documents:
        return []

    if top_k < 1:
        return []

    query_terms = get_query_terms(query)

    if not query_terms:
        return []

    token_lists = [
        tokenize(document["text"])
        for document in documents
    ]

    term_counts = [Counter(tokens) for tokens in token_lists]

    document_frequency = Counter()
    for counts in term_counts:
        for term in counts:
            document_frequency[term] += 1

    scored = []

    for document, counts in zip(documents, term_counts):
        score = 0.0
        matched_terms = []

        for term in query_terms:
            frequency = counts.get(term, 0)

            if frequency == 0:
                continue

            matched_terms.append(term)

            idf = math.log(
                1 + len(documents) /
                (1 + document_frequency[term])
            )

            score += (1 + math.log(frequency)) * idf

        if score > 0 and score >= min_score:
            coverage = len(matched_terms) / len(query_terms)

            scored.append({
                **document,
                "score": round(score, 4),
                "matched_terms": sorted(matched_terms),
                "query_coverage": round(coverage, 3)
            })

    scored.sort(
        key=lambda result: (
            result["score"],
            result["query_coverage"]
        ),
        reverse=True
    )

    return scored[:top_k]


# --------------------------------------------------
# 5. EVIDENCE HELPER
# --------------------------------------------------

def retrieve_evidence(query, documents=None, top_k=3):
    """Retrieve policy evidence for the agent or batch runner."""
    if documents is None:
        documents = load_documents()

    return search_documents(query, documents, top_k=top_k)


# --------------------------------------------------
# 6. TERMINAL TEST
# --------------------------------------------------

if __name__ == "__main__":
    documents = load_documents()

    print(f"Knowledge base: {KB_DIR}")
    print(f"Loaded {len(documents)} searchable sections/chunks.")

    while True:
        query = input(
            "\nSearch the knowledge base (or type 'exit'): "
        ).strip()

        if query.lower() == "exit":
            break

        results = retrieve_evidence(query, documents, top_k=3)

        if not results:
            print("No matching sections found.")
            print("This does not prove that the policy is absent.")
            continue

        for index, result in enumerate(results, start=1):
            print(f"\n--- Result {index} ---")
            print("Source:", result["source"])
            print("Section:", result["section_id"])
            print("Title:", result["section_title"])
            print("Score:", result["score"])
            print("Matched terms:", result["matched_terms"])
            print("Query coverage:", result["query_coverage"])
            print("\nEvidence:")
            print(result["text"])
