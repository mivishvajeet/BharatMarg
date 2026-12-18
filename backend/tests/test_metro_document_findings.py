from app.etl.metro_document_findings import compact_words, page_topic_score, relevant_snippet


def test_relevant_snippet_selects_topic_sentence_and_limits_words():
    text = (
        "This page contains a general introduction. "
        "The corridor alignment is 6.032 km long with five stations. "
        "A separate paragraph discusses funding."
    )
    snippet = relevant_snippet(text, "alignment", limit=8)
    assert snippet == "The corridor alignment is 6.032 km long with five"
    assert len(snippet.split()) <= 8


def test_relevant_snippet_falls_back_when_topic_is_absent():
    assert relevant_snippet("General document overview.", "fleet") == "General document overview."


def test_compact_words_normalizes_whitespace():
    assert compact_words("  one\n two   three ", 2) == "one two"


def test_page_topic_score_counts_topic_terms_case_insensitively():
    assert page_topic_score("Station and STATION; terminal", ("station", "terminal")) == 3
