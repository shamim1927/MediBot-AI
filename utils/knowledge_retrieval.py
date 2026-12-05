
from pathlib import Path
import re


# MEDICAL KNOWLEDGE DIRECTORY
KNOWLEDGE_FOLDER = (
    Path(__file__).resolve().parent.parent
    / "knowledge_base"
)


# WORDS THAT SHOULD NOT AFFECT SEARCH
STOP_WORDS = {
    "what", "is", "are", "the", "a", "an",
    "of", "in", "to", "and", "can", "how",
    "does", "do", "i", "my", "me", "for",
    "with", "about", "tell", "explain",
    "please", "who", "why", "when",
    "be", "it", "should", "could",
    "include", "includes", "including",
    "give", "describe", "information",
    "symptom", "symptoms"
}


# MEDICAL WORD NORMALIZATION
SYNONYMS = {
    "diabetic": "diabetes",
    "diabetics": "diabetes",
    "hypertensive": "hypertension",

    "managed": "manage",
    "managing": "manage",
    "management": "manage",

    "treatments": "treatment",
    "treated": "treatment",
    "treating": "treatment",

    "prevent": "prevention",
    "preventing": "prevention",
    "prevents": "prevention",

    "symptom": "symptoms",
    "sign": "signs",

    "tests": "test",
    "testing": "test",

    "diagnosed": "diagnosis",
    "diagnosing": "diagnosis",

    "causes": "cause",
    "risks": "risk",

    "complication": "complications"
}


# DOCUMENT METADATA HEADINGS
METADATA_HEADINGS = {
    "MEDICAL TOPIC",
    "SOURCE",
    "PURPOSE",
    "SOURCE VERIFICATION",
    "OFFICIAL REFERENCE",
    "ORGANIZATION",
    "DOCUMENT"
}


# LOAD MEDICAL DOCUMENTS
def load_knowledge_base():
    documents = []

    if not KNOWLEDGE_FOLDER.exists():
        return documents

    for file_path in sorted(KNOWLEDGE_FOLDER.glob("*.txt")):
        try:
            content = file_path.read_text(encoding="utf-8")

            if content.strip():
                documents.append({
                    "filename": file_path.name,
                    "content": content
                })

        except OSError as error:
            print(f"Could not read {file_path.name}: {error}")

    return documents


# NORMALIZE WORDS
def normalize_words(text):
    words = re.findall(r"[a-z0-9]+", text.lower())

    normalized = set()

    for word in words:
        normalized.add(SYNONYMS.get(word, word))

    return normalized


# SPLIT DOCUMENT INTO SECTIONS
def split_into_sections(content):
    lines = content.splitlines()

    sections = []
    current_heading = "GENERAL INFORMATION"
    current_lines = []

    for line in lines:
        stripped = line.strip()

        is_heading = (
            stripped
            and stripped.isupper()
            and len(stripped) <= 100
        )

        if is_heading:
            if current_lines:
                section_content = "\n".join(
                    current_lines
                ).strip()

                if section_content:
                    sections.append({
                        "heading": current_heading,
                        "content": section_content
                    })

            current_heading = stripped
            current_lines = []

        else:
            current_lines.append(line)

    if current_lines:
        section_content = "\n".join(
            current_lines
        ).strip()

        if section_content:
            sections.append({
                "heading": current_heading,
                "content": section_content
            })

    return sections


# DETECT QUESTION INTENT
def detect_question_intent(question):
    words = normalize_words(question)

    intents = {
        "symptoms": {
            "symptoms", "signs"
        },

        "diagnosis": {
            "diagnosis", "test"
        },

        "types": {
            "type", "types", "kinds", "classification"
        },

        "management": {
            "management", "manage",
            "treatment", "control",
            "prevention", "lower", "reduce"
        },

        "risk_factors": {
            "risk", "factor", "cause"
        },

        "complications": {
            "complications"
        }
    }

    for intent, keywords in intents.items():
        if words & keywords:
            return intent

    return None


# INTENT-RELATED SECTION HEADINGS
INTENT_HEADINGS = {
    "symptoms": [
        "SYMPTOMS",
        "SIGNS",
        "CLINICAL FEATURES"
    ],

    "diagnosis": [
        "DIAGNOSIS",
        "DIAGNOSTIC TESTS",
        "TESTS"
    ],

    "types": [
        "TYPES",
        "CLASSIFICATION"
    ],

    "management": [
        "MANAGEMENT",
        "TREATMENT",
        "PREVENTION",
        "CONTROL"
    ],

    "risk_factors": [
        "RISK FACTORS",
        "CAUSES"
    ],

    "complications": [
        "COMPLICATIONS",
        "LONG-TERM COMPLICATIONS"
    ]
}


# CHECK WHETHER SECTION MATCHES QUESTION INTENT
def heading_matches_intent(section, intent):
    if not intent:
        return True

    heading = section["heading"].upper()

    expected_headings = INTENT_HEADINGS[intent]

    return any(
        expected in heading
        for expected in expected_headings
    )


# CHECK WHETHER SECTION IS METADATA
def is_metadata_section(section):
    heading = section["heading"].upper()

    return any(
        heading.startswith(metadata)
        for metadata in METADATA_HEADINGS
    )


# CALCULATE SECTION RELEVANCE
def calculate_score(
    question_words,
    section,
    intent,
    document_topic_match
):
    heading_words = normalize_words(section["heading"])
    content_words = normalize_words(section["content"])

    heading_matches = question_words & heading_words
    content_matches = question_words & content_words

    score = (
        len(heading_matches) * 10
        + len(content_matches) * 2
    )

    if document_topic_match:
        score += 5

    if intent and heading_matches_intent(section, intent):
        score += 20

    return score


# SEARCH MEDICAL KNOWLEDGE
def search_knowledge(question, top_k=3):

    documents = load_knowledge_base()

    if not documents:
        return "No medical documents found."

    try:
        top_k = max(1, int(top_k))
    except (TypeError, ValueError):
        top_k = 3

    question_words = (
        normalize_words(question) - STOP_WORDS
    )

    if not question_words:
        return (
            "No relevant information found "
            "in the medical documents."
        )

    intent = detect_question_intent(question)

    intent_keywords = {
        "symptoms", "signs",
        "diagnosis", "test",
        "type", "types", "kinds", "classification",
        "management", "manage",
        "treatment", "control",
        "prevention", "lower", "reduce",
        "risk", "factor", "cause",
        "complications"
    }

    topic_words = question_words - intent_keywords

    results = []

    for document in documents:

        filename_words = normalize_words(
            Path(document["filename"]).stem
        )

        document_topic_match = bool(
            topic_words & filename_words
        )

        # SKIP DOCUMENTS ABOUT OTHER TOPICS
        if topic_words and not document_topic_match:
            continue

        sections = split_into_sections(
            document["content"]
        )

        for section in sections:

            # SKIP DOCUMENT METADATA
            if is_metadata_section(section):
                continue

            score = calculate_score(
                question_words,
                section,
                intent,
                document_topic_match
            )

            if score > 5:
                results.append({
                    "score": score,
                    "filename": document["filename"],
                    "heading": section["heading"],
                    "content": section["content"],
                    "intent_match": heading_matches_intent(
                        section, intent
                    )
                })

    # REQUIRE A MATCHING SECTION FOR SPECIFIC QUESTIONS
    if intent:

        matching_results = [
            result for result in results
            if result["intent_match"]
        ]

        # DO NOT SEND UNRELATED INFORMATION TO QWEN
        if not matching_results:
            return (
                "No relevant information found "
                "in the medical documents."
            )

        results = matching_results

    # SORT BY RELEVANCE
    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    if not results:
        return (
            "No relevant information found "
            "in the medical documents."
        )

    # RETURN TOP MATCHING SECTIONS
    output = []

    for index, result in enumerate(
        results[:top_k],
        start=1
    ):
        output.append(
            f"Retrieved Section {index}\n"
            f"Section: {result['heading']}\n"
            f"Source: {result['filename']}\n"
            f"Relevance Score: {result['score']}\n\n"
            f"{result['content']}"
        )

    return "\n\n--------------------\n\n".join(output)
