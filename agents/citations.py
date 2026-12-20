"""Citation clean-up shared by the pipeline and the API.

LLMs don't always follow the "[n]" citation format: some write "Source 4 notes",
some repeat a citation ("[1][1]"). These helpers normalise the text so the UI
can render clickable citation badges and the quality metrics count correctly.
"""
import re

_REF_SPLIT = re.compile(r'(\n#{1,3} (?:References|Academic Sources|Citations)\b)', re.IGNORECASE)

# "Source 4", "Sources 1 and 3", "Sources 1, 2 & 5", optionally in parentheses
_SOURCE_WORDS = re.compile(
    r'\b(Sources?)\s+(\d{1,2}(?:\s*(?:,|and|&)\s*\d{1,2})*)\b',
    re.IGNORECASE
)


def _split_body(text: str):
    parts = _REF_SPLIT.split(text, maxsplit=1)
    return parts[0], "".join(parts[1:]) if len(parts) > 1 else ""


def collapse_repeated_citations(text: str) -> str:
    """"[1][1]" or "[1](#source-card-1)[1](#source-card-1)" -> one citation."""
    if not text:
        return text
    return re.sub(
        r'(\[(\d+)\](?:\(#source-card-\2\))?)(?:\s*\[\2\](?:\(#source-card-\2\))?)+',
        r'\1',
        text
    )


def numberize_source_mentions(text: str, num_sources: int = 0) -> str:
    """"Source 4 notes X" -> "Source [4] notes X" so it renders as a citation.

    Only touches the report body (not the References list) and only numbers
    that refer to an existing source when num_sources is known.
    """
    if not text:
        return text
    body, rest = _split_body(text)

    def repl(m):
        word, nums_str = m.group(1), m.group(2)
        nums = re.findall(r'\d{1,2}', nums_str)
        if num_sources and any(not (1 <= int(n) <= num_sources) for n in nums):
            return m.group(0)
        # keep the connecting words: "Sources 1 and 3" -> "Sources [1] and [3]"
        bracketed = re.sub(r'\d{1,2}', lambda d: f'[{d.group(0)}]', nums_str)
        return f'{word} {bracketed}'

    body = _SOURCE_WORDS.sub(repl, body)
    return body + rest


def convert_native_citation_tags(text: str) -> str:
    """gpt-oss sometimes cites as "【1†L1-L4】" or "【1】"; turn those into "[1]"."""
    if not text:
        return text
    text = re.sub(r'【\s*(\d+)(?:†[^】]*)?】', r'[\1]', text)
    return re.sub(r'【[^】]*】', '', text)  # drop any other tool-style tags


def normalize_citations(text: str, num_sources: int = 0) -> str:
    text = convert_native_citation_tags(text)
    return collapse_repeated_citations(numberize_source_mentions(text, num_sources))


CITATION_RULES = """

CITATION AND FORMAT RULES (mandatory, follow exactly):
- Cite sources ONLY with bracketed numbers that match the SOURCE numbers above, placed right after the claim, e.g. "TCP/IP was adopted in 1983 [2]." For two sources write [1][3].
- Never write "Source 1", "source 2 says" or "according to Source 3" in the text; use the bracketed number instead.
- Never repeat the same citation twice in a row.
- Every table row must have a value in every column.
- Only state facts, names, numbers and dates that appear in the sources above.
"""
