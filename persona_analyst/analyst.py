"""Reads the PDFs, ranks their sections and picks the best passages."""

from datetime import UTC, datetime
from pathlib import Path

from pdf_outline import extract_sections
from pdfminer.pdfexceptions import PDFException

from .ranking import similarity

# The heading says what a section is about, so it is scored separately from the text.
HEADING_WEIGHT = 0.4
PASSAGE_WORDS = 120


def analyse(request, pdf_folder, top=5):
    """Return the most relevant sections for request["persona"] and its job.

    Raises FileNotFoundError if a listed PDF is missing, and ValueError
    if one cannot be read.
    """
    role = request["persona"]["role"]
    task = request["job_to_be_done"]["task"]
    query = f"{role} {task}"
    filenames = [document["filename"] for document in request["documents"]]

    sections = []
    for filename in filenames:
        sections += _read_sections(Path(pdf_folder) / filename)

    best = _rank(query, sections)[:top]
    return {
        "metadata": {
            "input_documents": filenames,
            "persona": role,
            "job_to_be_done": task,
            "processing_timestamp": datetime.now(UTC).isoformat(timespec="seconds"),
        },
        "extracted_sections": [
            {
                "document": section["document"],
                "section_title": section["heading"],
                "importance_rank": rank,
                "page_number": section["page"] + 1,
                "score": round(score, 3),
            }
            for rank, (score, section) in enumerate(best, start=1)
        ],
        "subsection_analysis": [
            {
                "document": section["document"],
                "section_title": section["heading"],
                "refined_text": _best_passage(query, section["text"]),
                "page_number": section["page"] + 1,
            }
            for _, section in best
        ],
    }


def _read_sections(path):
    if not path.is_file():
        raise FileNotFoundError(f"PDF not found: {path}")
    try:
        _, sections = extract_sections(path)
    except PDFException as error:
        raise ValueError(f"cannot read {path}: {error or type(error).__name__}") from error
    # A heading with nothing below it, such as a chapter title, has nothing to read.
    return [{**s, "document": path.name} for s in sections if s["text"].strip()]


def _rank(query, sections):
    """Return (score, section) pairs, best first, without those that do not match."""
    if not sections:
        return []
    by_heading = similarity(query, [s["heading"] for s in sections])
    by_text = similarity(query, [s["text"] for s in sections])
    scored = [
        (HEADING_WEIGHT * heading + (1 - HEADING_WEIGHT) * text, section)
        for heading, text, section in zip(by_heading, by_text, sections)
    ]
    return sorted((pair for pair in scored if pair[0] > 0), key=lambda pair: -pair[0])


def _best_passage(query, text):
    """Return the run of about PASSAGE_WORDS words that fits the query best."""
    lines = text.split("\n")
    passages = []
    for start in range(len(lines)):
        passage, count = [], 0
        for line in lines[start:]:
            passage.append(line)
            count += len(line.split())
            if count >= PASSAGE_WORDS:
                break
        passages.append(" ".join(passage))
        if count < PASSAGE_WORDS:  # the rest of the text is already included
            break
    scores = similarity(query, passages)
    return passages[scores.index(max(scores))]
