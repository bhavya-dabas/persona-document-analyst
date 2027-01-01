# Persona document analyst

[![CI](https://github.com/bhavya-dabas/persona-document-analyst/actions/workflows/ci.yml/badge.svg)](https://github.com/bhavya-dabas/persona-document-analyst/actions/workflows/ci.yml)

You have several long PDFs and one job to do. This tool takes the PDFs, who you are and what you need, and tells you which sections to read first. It runs offline on a CPU.

The first version was built for Round 1B of the Adobe India Hackathon 2025. This is a rewrite.

## Example

A consultant wants to bid for a library project and has three PDFs ([request](examples/library_bid.json), [full result](examples/library_bid_result.json)):

> **Who:** Consultant who writes bids for library projects<br>
> **Job:** Find how proposals are evaluated, the deadlines, and the funding

| Rank | Section to read | Page | Score |
| ---: | --- | ---: | ---: |
| 1 | Approach and Specific Proposal Requirements | 7 | 0.215 |
| 2 | Evaluation and Awarding of Contract | 8 | 0.202 |
| 3 | Appendix A: ODL Envisioned Phases & Funding | 9 | 0.188 |
| 4 | Funding Source | 10 | 0.148 |
| 5 | For each Ontario library it could mean: | 6 | 0.140 |

All five come from the request for proposal. The result also holds the most useful passage of each section. The deadlines are in a section called "Milestones", which this request misses. See [Limits](#limits).

## How it works

```mermaid
flowchart LR
    PDFs --> S[Split each PDF<br/>into sections]
    R[Who you are<br/>+ your job] --> Q[One search query]
    S --> T[Score headings and<br/>text with TF-IDF]
    Q --> T
    T --> K[Rank all sections<br/>together]
    K --> P[Pick the best passage<br/>of each section]
    P --> JSON
```

1. **Split.** [pdf-outline-extractor](https://github.com/bhavya-dabas/pdf-outline-extractor) finds the headings and the text below each one.
2. **Prepare the words.** Common words are removed and the rest are cut to their stem, so "evaluated" matches "evaluation".
3. **Score.** TF-IDF gives more weight to words that are rare in the collection. A section's score is 40% from its heading and 60% from its text.
4. **Rank.** Sections from all PDFs compete in one list. Sections with no matching word are left out.
5. **Pick a passage.** In each top section, the tool picks the run of about 120 words that fits the query best.

| File | Purpose |
| --- | --- |
| [`persona_analyst/analyst.py`](persona_analyst/analyst.py) | Reads, ranks and builds the result |
| [`persona_analyst/ranking.py`](persona_analyst/ranking.py) | TF-IDF scores |
| [`persona_analyst/__main__.py`](persona_analyst/__main__.py) | The `persona-analyst` command |
| [`evaluation/`](evaluation) | Test questions and the script that checks them |

## Run it

You need Python 3.11 or later and Git. Scanned PDFs also need [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html).

```bash
git clone https://github.com/bhavya-dabas/persona-document-analyst.git
cd persona-document-analyst
python3 -m venv .venv
source .venv/bin/activate
pip install .

persona-analyst examples/library_bid.json
```

For your own PDFs, copy [`examples/library_bid.json`](examples/library_bid.json), change the names and the job, and give the folder:

```bash
persona-analyst my_request.json --pdfs path/to/pdfs --top 10 --output result.json
```

Or with Docker:

```bash
docker build -t persona-analyst .
docker run --rm --network none -v "$PWD/examples:/data:ro" persona-analyst /data/library_bid.json
```

## Accuracy

`evaluation/questions.json` holds eight questions about the example PDFs, each with the section that answers it. `python evaluation/evaluate.py` shows the rank of that section:

- It is first for 3 of 8 questions.
- It is in the first three for 6 of 8 questions.

This is a small test on five short documents, so it only gives a rough idea.

## Limits

- It compares words, not meaning. "Deadlines" does not find "Milestones" unless another word matches.
- The role is only part of the search text. It does not change the rules for different readers.
- It depends on the headings. A section whose heading is missed is added to the one before it, and a PDF with no headings gives no results.
- Stop words and stems are for English.

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Credits and licence

The code is under the [MIT licence](LICENSE). The PDFs in `examples/` came with the hackathon task. They belong to their publishers and are not covered by that licence.
