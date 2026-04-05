from app.utils.filters import is_meaningful_message


def test_meaningful_message() -> None:
    assert is_meaningful_message('I need help building a semantic memory backend') is True
    assert is_meaningful_message('hello') is False
