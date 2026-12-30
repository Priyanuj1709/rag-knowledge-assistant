from ingest import Chunk, load_and_chunk, make_chunks, split_into_sentences


def test_sentences_are_split_after_full_stops_question_and_exclamation_marks():
    text = "Returns take 30 days. Can I return sale items? Yes! Sale items take 14 days."
    assert split_into_sentences(text) == [
        "Returns take 30 days.", "Can I return sale items?", "Yes!", "Sale items take 14 days."]


def test_markdown_symbols_and_line_breaks_are_removed():
    text = "## Delivery\n\n**Standard** delivery\ncosts £4.99."
    assert split_into_sentences(text) == ["Delivery Standard delivery costs £4.99."]


def test_chunks_stay_within_the_size_limit():
    sentences = [f"This is sentence number {i} about delivery." for i in range(40)]
    chunks = make_chunks(sentences)
    assert len(chunks) > 1
    assert all(len(chunk) <= 500 for chunk in chunks)


def test_consecutive_chunks_overlap_by_one_sentence():
    sentences = [f"This is sentence number {i} about delivery." for i in range(40)]
    chunks = make_chunks(sentences)
    for first, second in zip(chunks, chunks[1:]):
        last_sentence_of_first = first.split(". ")[-1]
        assert second.startswith(last_sentence_of_first.rstrip("."))


def test_no_sentence_is_lost():
    sentences = [f"Sentence {i}." for i in range(100)]
    joined = " ".join(make_chunks(sentences))
    assert all(sentence in joined for sentence in sentences)


def test_text_and_markdown_files_are_loaded_and_other_files_skipped(tmp_path):
    (tmp_path / "policy.txt").write_text("Gift cards last 24 months.", encoding="utf-8")
    (tmp_path / "faq.md").write_text("# FAQ\nReset links last 60 minutes.", encoding="utf-8")
    (tmp_path / "notes.docx").write_text("should be ignored", encoding="utf-8")
    chunks = load_and_chunk(tmp_path)
    assert sorted(c.source for c in chunks) == ["faq.md", "policy.txt"]
    assert all(c.page is None for c in chunks)


def test_chunk_id_contains_file_page_and_position():
    assert Chunk("text", "returns.pdf", 2, 0).id == "returns.pdf|p2|c0"
    assert Chunk("text", "faq.md", None, 3).id == "faq.md|p0|c3"


def test_the_real_documents_produce_chunks_from_all_six_files():
    chunks = load_and_chunk()
    assert len({c.source for c in chunks}) == 6
    assert all(c.text for c in chunks)