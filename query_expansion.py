"""Controlled phrase-based query expansion; no network or model needed."""

import json
from pathlib import Path
from keyword_search import tokenize

DEFAULT_SYNONYMS = Path(__file__).resolve().parent / "data" / "synonyms.json"


def contains_phrase(tokens, phrase):
    return any(tokens[i:i + len(phrase)] == phrase
               for i in range(len(tokens) - len(phrase) + 1))


def load_synonyms(path=DEFAULT_SYNONYMS):
    groups = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(groups, list):
        raise ValueError("Synonyms must be a list of groups.")
    for group in groups:
        if not isinstance(group, dict) or not isinstance(group.get("terms"), list):
            raise ValueError("Each synonym group needs a terms list.")
        if len(group["terms"]) < 2 or any(not isinstance(t, str) or not tokenize(t) for t in group["terms"]):
            raise ValueError("Each group needs at least two nonempty text terms.")
    return groups


def expand_query(query, groups):
    original = tokenize(query)
    if not original:
        raise ValueError("Enter at least one word or number to search.")
    tokens = list(original)
    seen = set(tokens)
    added_phrases = []
    matched_groups = []
    for group in groups:
        phrases = [(term, tokenize(term)) for term in group["terms"]]
        # Match only contiguous whole-token phrases in the ORIGINAL query.
        # This avoids substring matches and recursive expansion cascades.
        if not any(contains_phrase(original, words) for _, words in phrases):
            continue
        matched_groups.append(group["terms"])
        for phrase, words in phrases:
            new = [word for word in words if word not in seen]
            if new:
                added_phrases.append(phrase)
                for word in new:
                    if word not in seen:
                        tokens.append(word)
                        seen.add(word)
    return {"original_query": query, "expanded_query": " ".join(tokens),
            "added_phrases": added_phrases, "matched_groups": matched_groups}
