"""Checks whether the right section is ranked first, or in the first three.

The questions and answers in questions.json were written by hand. Run from the
repository root:

    python evaluation/evaluate.py
"""

import json
from pathlib import Path

from persona_analyst import analyse

ROOT = Path(__file__).resolve().parent.parent


def main():
    pdfs = ROOT / "examples/pdfs"
    documents = [{"filename": path.name} for path in sorted(pdfs.glob("*.pdf"))]
    questions = json.loads((ROOT / "evaluation/questions.json").read_text(encoding="utf-8"))
    first = first_three = 0
    for question in questions:
        request = {
            "documents": documents,
            "persona": {"role": question["role"]},
            "job_to_be_done": {"task": question["task"]},
        }
        found = analyse(request, pdfs, top=1000)["extracted_sections"]
        titles = [section["section_title"] for section in found]
        rank = titles.index(question["answer"]) + 1 if question["answer"] in titles else None
        first += rank == 1
        first_three += rank is not None and rank <= 3
        print(f"{rank or 'not found':>9}  {question['role']}: {question['task']}")
    print(f"\nFirst: {first} of {len(questions)}. First three: {first_three} of {len(questions)}.")


if __name__ == "__main__":
    main()
