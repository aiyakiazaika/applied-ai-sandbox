from app import parse_tags


def test_normal_input():
    assert parse_tags("school, math") == ["school", "math"]


def test_empty_string():
    assert parse_tags("") == []


def test_whitespace_only():
    assert parse_tags("  ,  , ") == []


def test_single_tag():
    assert parse_tags("work") == ["work"]
