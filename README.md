# prompt_lens

`prompt_lens` is a tiny Python module for looking at the shape of a prompt before you send it anywhere expensive or annoying.

It splits prompt text into rough tokens, counts a few things, finds `{brace_variables}`, and reports repeated terms. That is it. I wrote it because prompt reviews are easier when you can see the prompt's shape instead of just squinting at a blob of text. Also, full tokenizer packages felt like too much machinery for the kind of quick prompt review I kept doing.

Important bit up front: this is **not** a model-accurate tokenizer. It does not try to match OpenAI, Anthropic, SentencePiece, tiktoken, or whatever your vendor shipped last Tuesday. It is approximate on purpose.

## Using it

```python
from prompt_lens import inspect, tokenize, top_terms

text = """Write a {tone} email to {customer_name}.
Mention the invoice twice, but do not sound like a robot."""

print(tokenize(text))
print(inspect(text))
print(top_terms(text, min_count=2))
```

Typical output looks like this:

```python
['Write', 'a', '{tone}', 'email', 'to', '{customer_name}', '.', 'Mention', ...]

{
    'chars': 98,
    'line_count': 2,
    'token_count': 20,
    'estimated_model_tokens': 25,
    'rough_size': 'small',
    'variables': ['tone', 'customer_name'],
    'repeated_terms': [('invoice', 2)]
}
```

There is also a small CSV of prompts under `data/prompts.csv`, mostly things I keep using while fiddling with the splitter:

```python
from prompt_lens import load_prompt_csv, inspect

for prompt in load_prompt_csv():
    print(inspect(prompt))
```

If your CSV uses a different column name:

```python
prompts = load_prompt_csv("my_prompts.csv", text_column="body")
```

## What gets counted

The tokenizer keeps these as individual chunks:

- `{variables}` used in prompt templates
- words and simple contractions
- numbers, including boring decimals
- punctuation as separate tokens

`top_terms()` only counts word-ish tokens. Punctuation and `{variables}` are ignored there because they make the repeated-term list noisy and not very useful.

## Project layout

```text
prompt_lens.py          the whole library
_data/prompts.csv       no, kidding: the real file is data/prompts.csv
data/prompts.csv        bundled sample prompts
tests/                  pytest tests
```

## What this does not do

It does not estimate billing exactly. It does not know your model context window. It does not parse chat message arrays. It does not mutate prompt files or write reports into this repo. If you need real tokenizer parity, install the real tokenizer and use that. This is the little flashlight, not the lab equipment.

## Running tests

```bash
python -m pytest
```

No network, no services, no configuration dance.
