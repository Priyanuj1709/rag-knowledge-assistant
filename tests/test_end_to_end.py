import pytest

from answer import answer

pytestmark = pytest.mark.llm


def test_answerable_question_gets_the_right_fact_and_source():
    result = answer("How much is next-day delivery?")
    assert result.status == "answered"
    assert "£6.99" in result.text
    assert any(s.startswith("delivery_policy.pdf") for s in result.sources)


def test_question_not_in_the_documents_is_refused():
    assert answer("Do you have a loyalty scheme?").status == "not_in_documents"


def test_off_topic_question_is_refused_by_the_cut_off():
    assert answer("What is the capital of France?").status == "off_topic"