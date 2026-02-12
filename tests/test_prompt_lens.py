import pytest

from prompt_lens import inspect, load_prompt_csv, tokenize, top_terms


def test_normal_prompt_with_variables_and_bundled_csv():
    text = "Write a {tone} email to {customer_name}.\nMention invoice 123."

    tokens = tokenize(text)
    info = inspect(text)

    assert "{tone}" in tokens
    assert "{customer_name}" in tokens
    assert "." in tokens
    assert info["token_count"] == len(tokens)
    assert info["line_count"] == 2
    assert info["variables"] == ["tone", "customer_name"]
    assert info["rough_size"] == "small"

    prompts = load_prompt_csv()
    assert len(prompts) >= 3
    assert any("{customer_name}" in prompt for prompt in prompts)


def test_repeated_word_inspection_is_case_insensitive():
    text = "Draft draft draft a note for {name}. Note must be brief."

    assert top_terms(text, min_count=2) == [("draft", 3), ("note", 2)]

    info = inspect(text)
    assert info["repeated_terms"][0] == ("draft", 3)
    assert "name" in info["variables"]


def test_empty_input():
    assert tokenize("") == []
    assert top_terms("") == []

    info = inspect("")
    assert info["chars"] == 0
    assert info["line_count"] == 0
    assert info["token_count"] == 0
    assert info["estimated_model_tokens"] == 0
    assert info["rough_size"] == "empty"
    assert info["variables"] == []


def test_missing_csv_column_failure(tmp_path):
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("name,body\none,hello\n", encoding="utf-8")

    with pytest.raises(ValueError, match="prompt"):
        load_prompt_csv(bad_csv)
