from types import SimpleNamespace

from evaluate import contains_any, score
from retrieve import Result


def test_contains_any_accepts_any_alternative_and_ignores_case():
    assert contains_any("Gift cards last Two Years.", "24 months|2 years|two years")
    assert not contains_any("Gift cards last 12 months.", "24 months|2 years")


def make_answer(status, text="", sources=(), retrieved_sources=("delivery_policy.pdf",)):
    retrieved = [Result("passage", s, 1, 0.2) for s in retrieved_sources]
    return SimpleNamespace(status=status, text=text, sources=list(sources), retrieved=retrieved)


def test_correct_answer_with_right_citation_scores_fully():
    row = {"category": "answerable", "expected_source": "delivery_policy.pdf", "must_contain": "£39"}
    marks = score(row, make_answer("answered", "It costs £39 [1].", ["delivery_policy.pdf, page 1"]))
    assert marks == {"retrieval_hit": True, "correct": True, "cited_ok": True}


def test_refusing_an_answerable_question_is_wrong():
    row = {"category": "answerable", "expected_source": "delivery_policy.pdf", "must_contain": "£39"}
    assert score(row, make_answer("not_in_documents"))["correct"] is False


def test_refusing_a_question_the_documents_do_not_cover_is_correct():
    row = {"category": "not_in_docs", "expected_source": "", "must_contain": ""}
    assert score(row, make_answer("not_in_documents"))["correct"] is True
    assert score(row, make_answer("answered", "No."))["correct"] is False