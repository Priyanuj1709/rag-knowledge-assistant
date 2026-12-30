from types import SimpleNamespace

import answer as answer_module
from answer import NOT_FOUND_MESSAGE, OFF_TOPIC_MESSAGE
from retrieve import Result

PASSAGES = [
    Result("Next-day delivery costs £6.99.", "delivery_policy.pdf", 1, 0.20),
    Result("Standard delivery is free over £40.", "delivery_policy.pdf", 1, 0.25),
    Result("Gift cards last 24 months.", "promotions_and_gift_cards.txt", 0, 0.30),
]


def fake_llm(reply: str):
    calls = []

    def chat(**kwargs):
        calls.append(kwargs)
        return SimpleNamespace(message=SimpleNamespace(content=reply))

    return chat, calls


def use_fakes(monkeypatch, results, reply="unused"):
    monkeypatch.setattr(answer_module, "retrieve", lambda question: results)
    chat, calls = fake_llm(reply)
    monkeypatch.setattr(answer_module.ollama, "chat", chat)
    return calls


def test_off_topic_question_is_refused_without_calling_the_llm(monkeypatch):
    far_away = [Result("Some passage.", "delivery_policy.pdf", 1, 0.90)]
    calls = use_fakes(monkeypatch, far_away)
    result = answer_module.answer("What is the capital of France?")
    assert result.status == "off_topic"
    assert result.text == OFF_TOPIC_MESSAGE
    assert calls == []


def test_not_found_signal_becomes_the_friendly_message(monkeypatch):
    use_fakes(monkeypatch, PASSAGES, reply="NOT_FOUND")
    result = answer_module.answer("Do you have a loyalty scheme?")
    assert result.status == "not_in_documents"
    assert result.text == NOT_FOUND_MESSAGE
    assert result.sources == []


def test_citations_are_mapped_to_real_sources_without_duplicates(monkeypatch):
    use_fakes(monkeypatch, PASSAGES, reply="Next-day costs £6.99 [1]. Free over £40 [2]. Gift cards [3].")
    result = answer_module.answer("Tell me about delivery")
    assert result.status == "answered"
    assert result.sources == ["delivery_policy.pdf, page 1", "promotions_and_gift_cards.txt"]


def test_citation_numbers_that_do_not_exist_are_ignored(monkeypatch):
    use_fakes(monkeypatch, PASSAGES, reply="Next-day costs £6.99 [7].")
    result = answer_module.answer("How much is next-day delivery?")
    assert result.sources == []
    assert result.uncited


def test_the_llm_receives_numbered_passages_and_the_question(monkeypatch):
    calls = use_fakes(monkeypatch, PASSAGES, reply="£6.99 [1]")
    answer_module.answer("How much is next-day delivery?")
    user_message = calls[0]["messages"][-1]["content"]
    assert "[1] Next-day delivery costs £6.99." in user_message
    assert user_message.endswith("Question: How much is next-day delivery?")