
import re

from rag import load_documents, search_documents
from order_lookup import lookup_order
from create_ticket import create_ticket


# --------------------------------------------------
# 1. LOAD KNOWLEDGE BASE
# --------------------------------------------------

documents = load_documents()


# --------------------------------------------------
# 2. QUESTION PROCESSING
# --------------------------------------------------

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were",
    "i", "my", "me", "we", "our", "can", "could",
    "do", "does", "did", "to", "of", "for", "and",
    "or", "in", "on", "it", "this", "that", "what",
    "how", "when", "where", "who", "why", "please",
    "you", "your", "would", "will", "be", "about",
    "tell", "explain", "give", "have", "has", "had",
    "much", "long", "doesn't", "don't"
}


def tokenize(text):
    """Convert text into lowercase words."""
    return re.findall(r"[a-z0-9]+", text.lower())


def get_meaningful_terms(text):
    """Remove common question words."""
    terms = set(tokenize(text))
    return terms - STOP_WORDS or terms


# --------------------------------------------------
# 3. IDENTIFY CUSTOMER QUESTION TOPIC
# --------------------------------------------------

def detect_topic(question):
    """Identify common support topics using simple local rules."""
    terms = set(tokenize(question))
    text = question.lower()

    if terms & {"refund", "refunds", "reimbursement"}:
        return "refund"

    if terms & {"return", "returns", "exchange", "exchanges"}:
        return "return"

    if terms & {"warranty", "assured"}:
        return "warranty"

    if terms & {"cancel", "cancellation", "cancelled", "canceled"}:
        return "cancellation"

    if terms & {"delivery", "delivered", "shipping", "shipment"}:
        return "delivery"

    if terms & {"damaged", "defective", "broken", "missing"}:
        return "damaged"

    if "order" in terms and any(
        phrase in text
        for phrase in ("where", "track", "status")
    ):
        return "order"

    return "general"


# --------------------------------------------------
# 4. SELECT RELEVANT POLICY SECTIONS
# --------------------------------------------------

def select_relevant_results(question, results):
    """
    Prefer sections associated with the question topic.

    This is a heuristic. The selected passages must still be
    checked to ensure they actually answer the question.
    """
    topic = detect_topic(question)

    section_prefixes = {
        "refund": ("REF-", "RET-"),
        "return": ("RET-", "REF-"),
        "warranty": ("WAR-",),
        "cancellation": ("CAN-", "CNL-"),
        "delivery": ("DEL-", "DWM-"),
        "damaged": ("DWM-", "RET-", "REF-"),
    }

    prefixes = section_prefixes.get(topic)

    if not prefixes:
        return results[:1]

    relevant = []

    for result in results:
        section_id = result.get("section_id", "")
        source = result.get("source", "").lower()

        # Exclude general knowledge-base guidance from customer answers.
        if source == "00_about_this_knowledge_base.md":
            continue

        if section_id.startswith(prefixes):
            relevant.append(result)

    # Do not silently discard all evidence if naming conventions differ.
    return relevant if relevant else results[:1]


# --------------------------------------------------
# 5. EXTRACT RELEVANT SENTENCES
# --------------------------------------------------

def clean_text(text):
    """Remove Markdown formatting from a sentence."""
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"`([^`]*)`", r"\1", text)
    text = re.sub(r"^\s*#{1,6}\s*", "", text)
    text = re.sub(
        r"^\s*\[(?:RET|REF|WAR|CAN|CNL|DEL|DWM)-[A-Z0-9_-]+\]\s*",
        "",
        text
    )
    text = text.replace("â‚¹", "₹")
    text = text.replace("â€™", "'")
    return " ".join(text.split()).strip()


def extract_sentences(text):
    """Split a policy passage into candidate sentences."""
    text = re.sub(r"(?m)^\s*#{1,6}\s*", "", text)
    text = re.sub(r"\*\*", "", text)
    text = re.sub(r"`", "", text)
    text = re.sub(
        r"(?m)^\s*\[(?:RET|REF|WAR|CAN|CNL|DEL|DWM)-[A-Z0-9_-]+\]\s*",
        "",
        text
    )

    # Avoid splitting on headings alone.
    text = re.sub(r"\s+", " ", text).strip()
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)

    return [
        clean_text(part)
        for part in parts
        if clean_text(part)
    ]


def make_customer_answer(question, results):
    """
    Select useful sentences from the topic-filtered evidence.
    Does not call an LLM or invent policy details.
    """
    if not results:
        return None

    topic = detect_topic(question)
    question_terms = get_meaningful_terms(question)

    candidates = []
    seen = set()

    for result in results:
        text = result.get("text", "")

        for sentence in extract_sentences(text):
            if len(tokenize(sentence)) < 5:
                continue

            normalized = sentence.lower()

            if normalized in seen:
                continue

            seen.add(normalized)
            sentence_terms = set(tokenize(sentence))

            # Score direct question overlap and topic-specific wording.
            overlap = len(sentence_terms & question_terms)
            score = overlap * 3

            if topic == "refund":
                score += 4 * bool(
                    sentence_terms & {
                        "refund", "refunded", "initiated",
                        "initiation", "business", "days"
                    }
                )

            elif topic == "return":
                score += 4 * bool(
                    sentence_terms & {
                        "return", "returns", "returned",
                        "eligible", "pickup", "exchange"
                    }
                )

            elif topic == "warranty":
                score += 5 * bool(
                    sentence_terms & {
                        "warranty", "assured", "months",
                        "manufacturer", "delivery"
                    }
                )

            elif topic == "cancellation":
                score += 4 * bool(
                    sentence_terms & {
                        "cancel", "cancellation", "order",
                        "refund", "dispatch"
                    }
                )

            elif topic == "delivery":
                score += 4 * bool(
                    sentence_terms & {
                        "delivery", "delivered", "shipment",
                        "tracking", "days"
                    }
                )

            candidates.append((score, sentence))

    if not candidates:
        return None

    candidates.sort(key=lambda item: item[0], reverse=True)

    # Keep only a small number of sentences for voice delivery.
    selected = [
        sentence
        for _, sentence in candidates[:4]
    ]

    return " ".join(selected)


# --------------------------------------------------
# 6. ANSWER WITH RETRIEVED EVIDENCE
# --------------------------------------------------

def answer_question_with_evidence(question, top_k=5):
    """Return answer, evidence, and answer status."""
    question = question.strip()

    if not question:
        return {
            "answer": "Sorry, I didn't catch that. Could you repeat your question?",
            "evidence": [],
            "status": "unknown"
        }

    query_terms = get_meaningful_terms(question)

    if not query_terms:
        return {
            "answer": "Could you please explain what you need help with?",
            "evidence": [],
            "status": "unknown"
        }

    results = search_documents(
        question,
        documents,
        top_k=max(top_k, 5)
    )

    if not results:
        return {
            "answer": (
                "I couldn't find an answer in the available documents. "
                "Please contact human support."
            ),
            "evidence": [],
            "status": "unknown"
        }

    # Keep original retrieved passages for auditability.
    evidence = [
        {
            "source": result.get("source", ""),
            "section_id": result.get("section_id", "No section ID"),
            "section_title": result.get("section_title", ""),
            "text": result.get("text", ""),
            "score": result.get("score", 0),
            "matched_terms": result.get("matched_terms", []),
            "query_coverage": result.get("query_coverage", 0.0)
        }
        for result in results
    ]

    # Use topic-specific sections for answer construction.
    answer_results = select_relevant_results(question, results)

    # A lexical match alone does not prove that the question was answered.
    best = answer_results[0] if answer_results else None

    if best is None:
        return {
            "answer": (
                "I couldn't find a sufficiently relevant answer "
                "in the available documents. Please contact support."
            ),
            "evidence": evidence,
            "status": "unknown"
        }

    matched_terms = set(best.get("matched_terms", []))
    coverage = (
        len(matched_terms & query_terms) / len(query_terms)
        if query_terms else 0
    )

    # Avoid a broad answer when retrieval matches very few terms.
    if len(query_terms) >= 3 and coverage < 0.25:
        return {
            "answer": (
                "I couldn't find a sufficiently relevant answer "
                "in the available documents. Please contact support."
            ),
            "evidence": evidence,
            "status": "unknown"
        }

    answer = make_customer_answer(question, answer_results)

    if not answer:
        return {
            "answer": (
                "I couldn't find a sufficiently clear answer "
                "in the available documents. Please contact support."
            ),
            "evidence": evidence,
            "status": "unknown"
        }

    print("\nRetrieved evidence:")
    print("Source:", best.get("source", "Unknown"))
    print("Section:", best.get("section_id", "Unknown"))
    print("Score:", best.get("score", 0))

    return {
        "answer": answer,
        "evidence": evidence,
        "status": "answered"
    }


# --------------------------------------------------
# 7. COMPATIBILITY WITH EXISTING VOICE SCRIPTS
# --------------------------------------------------

def answer_question(question):
    """Return only the response string for existing callers."""
    result = answer_question_with_evidence(question)

    print("\nZentroMart Support:", result["answer"])

    return result["answer"]


# --------------------------------------------------
# 8. ROUTE ORDER AND SUPPORT REQUESTS
# --------------------------------------------------

def route_request(user_input):
    """Route requests to existing local support tools."""
    message = user_input.lower().strip()

    order_phrases = [
        "where is my order",
        "where's my order",
        "track my order",
        "order status",
        "check my order",
        "check order",
        "track order",
        "delivery status",
        "my delivery"
    ]

    if message == "order" or any(
        phrase in message for phrase in order_phrases
    ):
        lookup_order()
        return

    ticket_phrases = [
        "create a ticket",
        "raise a ticket",
        "open a ticket",
        "human support",
        "talk to an agent",
        "talk to a human",
        "speak to a person",
        "contact support",
        "connect me to support",
        "complaint",
        "complain",
        "file a complaint",
        "report an issue"
    ]

    if message == "ticket" or any(
        phrase in message for phrase in ticket_phrases
    ):
        create_ticket()
        return

    answer_question(user_input)


# --------------------------------------------------
# 9. TERMINAL CHAT
# --------------------------------------------------

def main():
    print("=" * 45)
    print("       ZentroMart Customer Support")
    print("=" * 45)
    print("Ask about refunds, returns, warranty,")
    print("orders, cancellations, or delivery.")
    print("Type 'exit' to stop.")
    print("-" * 45)

    while True:
        try:
            user_input = input("\nYou: ").strip()

            if not user_input:
                continue

            if user_input.lower() in {"exit", "quit", "bye"}:
                print(
                    "\nZentroMart Support: "
                    "Thank you for contacting ZentroMart. Goodbye!"
                )
                break

            route_request(user_input)

        except KeyboardInterrupt:
            print("\nSupport session ended.")
            break

        except Exception as error:
            print("\nAn error occurred:", error)


if __name__ == "__main__":
    main()
