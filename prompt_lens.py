"""Small prompt inspection helpers. The tokenizer is deliberately approximate."""

import csv
import re
from collections import Counter
from pathlib import Path


# Braced variables are matched first so {customer_name} does not become
# punctuation + word + punctuation. The final branch catches stray symbols.
_TOKEN_RE = re.compile(r"\{[^{}\s]+\}|[A-Za-z]+(?:['-][A-Za-z]+)?|\d+(?:\.\d+)?|[^\s]")
_WORD_RE = re.compile(r"^[A-Za-z]+(?:['-][A-Za-z]+)?$|^\d+(?:\.\d+)?$")
_VAR_RE = re.compile(r"^\{([^{}\s]+)\}$")

_STOP_TERMS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "the",
    "to",
    "with",
    "you",
    "your",
}


def tokenize(text):
    if not text:
        return []
    return _TOKEN_RE.findall(text)


def inspect(text):
    tokens = tokenize(text)
    chars = len(text or "")

    return {
        "chars": chars,
        "line_count": _line_count(text),
        "token_count": len(tokens),
        "estimated_model_tokens": _rough_model_tokens(chars),
        "rough_size": _rough_size(chars),
        "variables": _variables(tokens),
        "repeated_terms": top_terms(text, min_count=2, limit=5),
    }


def top_terms(text, min_count=2, limit=10):
    counts = Counter()

    for token in tokenize(text):
        if _VAR_RE.match(token):
            continue
        if not _WORD_RE.match(token):
            continue

        term = token.lower()
        if term in _STOP_TERMS:
            continue
        counts[term] += 1

    items = [(term, count) for term, count in counts.items() if count >= min_count]
    items.sort(key=lambda item: (-item[1], item[0]))
    return items[:limit]


def load_prompt_csv(path=None, text_column="prompt"):
    if path is None:
        path = Path(__file__).resolve().parent / "data" / "prompts.csv"
    else:
        path = Path(path)

    with path.open("r", newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or text_column not in reader.fieldnames:
            found = ", ".join(reader.fieldnames or []) or "no columns"
            raise ValueError("CSV must contain a %r column; found %s" % (text_column, found))
        return [row[text_column] for row in reader if row.get(text_column, "").strip()]


def _variables(tokens):
    seen = set()
    names = []

    for token in tokens:
        match = _VAR_RE.match(token)
        if not match:
            continue
        name = match.group(1)
        if name not in seen:
            seen.add(name)
            names.append(name)

    return names


def _line_count(text):
    if not text:
        return 0
    return text.count("\n") + 1


def _rough_model_tokens(chars):
    if chars <= 0:
        return 0
    return (chars + 3) // 4


def _rough_size(chars):
    if chars == 0:
        return "empty"
    if chars < 500:
        return "small"
    if chars < 2500:
        return "medium"
    return "large"
