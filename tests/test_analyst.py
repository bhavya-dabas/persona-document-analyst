import json
from pathlib import Path

import pytest

from persona_analyst import analyse
from persona_analyst.__main__ import main
from persona_analyst.analyst import _best_passage, _rank
from persona_analyst.ranking import similarity

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def request(*filenames, task="Find how the contract is awarded"):
    return {
        "documents": [{"filename": name} for name in filenames],
        "persona": {"role": "Consultant"},
        "job_to_be_done": {"task": task},
    }


def test_word_forms_match():
    scores = similarity("How are bids evaluated?", ["Evaluation of a bid", "Travel costs"])
    assert scores[0] > 0
    assert scores[1] == 0


def test_text_without_words_scores_zero():
    assert similarity("anything", ["", "1 2 3"]) == [0, 0]


def test_sections_that_do_not_match_are_left_out():
    sections = [
        {"heading": "Garden", "text": "Roses and trees."},
        {"heading": "Budget", "text": "The funding is shared."},
    ]
    assert [s["heading"] for _, s in _rank("funding", sections)] == ["Budget"]


def test_best_passage_comes_from_the_matching_part():
    filler = ["Nothing of interest is on this line of the text."] * 40
    text = "\n".join(filler + ["The deadline is in June."] + filler)
    passage = _best_passage("deadline", text)
    assert "deadline" in passage
    assert len(passage.split()) < 140


def test_example_finds_the_evaluation_section_first():
    result = analyse(request("E0H1CM114.pdf", "STEMPathwaysFlyer.pdf"), EXAMPLES / "pdfs", top=3)
    assert len(result["extracted_sections"]) == 3
    best = result["extracted_sections"][0]
    assert best["section_title"] == "Evaluation and Awarding of Contract"
    assert best["page_number"] == 8


def test_missing_pdf_is_an_error():
    with pytest.raises(FileNotFoundError, match="missing.pdf"):
        analyse(request("missing.pdf"), EXAMPLES / "pdfs")


def test_damaged_pdf_is_an_error(tmp_path):
    (tmp_path / "bad.pdf").write_text("not a pdf")
    with pytest.raises(ValueError, match="bad.pdf"):
        analyse(request("bad.pdf"), tmp_path)


def test_command_writes_the_committed_example(tmp_path):
    output = tmp_path / "result.json"
    assert main([str(EXAMPLES / "library_bid.json"), "--output", str(output)]) == 0
    result = json.loads(output.read_text(encoding="utf-8"))
    expected = json.loads((EXAMPLES / "library_bid_result.json").read_text(encoding="utf-8"))
    for key in ("extracted_sections", "subsection_analysis"):
        assert [s["section_title"] for s in result[key]] == [s["section_title"] for s in expected[key]]


def test_command_reports_an_incomplete_request(tmp_path, capsys):
    file = tmp_path / "request.json"
    file.write_text('{"documents": []}')
    assert main([str(file)]) == 1
    assert "persona" in capsys.readouterr().err
