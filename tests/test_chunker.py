from app.services.chunker import split_text


def test_split_text_returns_chunks():
    chunks = split_text("A short test sentence. " * 100)
    assert chunks
    assert all(isinstance(chunk, str) for chunk in chunks)


def test_split_text_empty_input():
    assert split_text("") == []
