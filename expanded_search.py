"""BM25 with controlled medical query expansion."""

import argparse
import csv
import sys
from pathlib import Path
from bm25_search import BM25Search
from keyword_search import DEFAULT_DATA, load_documents, supporting_passages, tokenize
from query_expansion import DEFAULT_SYNONYMS, contains_phrase, expand_query, load_synonyms


class ExpandedBM25Search:
    def __init__(self, documents, groups=None):
        self.base = BM25Search(documents)
        self.groups = load_synonyms() if groups is None else groups

    def expand(self, query):
        return expand_query(query, self.groups)

    def search(self, query):
        expansion = self.expand(query)
        results = self.base.search(expansion["expanded_query"])
        groups = expansion["matched_groups"]
        if not groups:
            return results
        # Require a complete alias for each recognized concept. Matching an
        # isolated expansion word such as "disorder" is insufficient.
        return [row for row in results if all(
            any(contains_phrase(tokenize(row["indications"]), tokenize(alias))
                for alias in group) for group in groups)]


def show(index, query, limit):
    expansion = index.expand(query)
    print(f"\nOriginal query: {query}")
    print("Added phrases: " + (", ".join(expansion["added_phrases"]) or "none"))
    print("Expanded tokens: " + expansion["expanded_query"])
    results = index.search(query)
    print(f"Found {len(results)} matching label(s); showing {min(limit, len(results))}.")
    if expansion["matched_groups"]:
        print("Matching requires a complete phrase from each recognized synonym group.")
    if not results:
        print("No matching labels. Spelling correction is not enabled.")
    for position, row in enumerate(results[:limit], 1):
        print(f"\n{position}. {row['drug_name']} | Score: {row['score']:.4f}")
        for passage in supporting_passages(row["indications"], expansion["expanded_query"]):
            print(f"   Indication text: {passage}")
        print(f"   Source: {row['source_url']}")


def main():
    # Label passages contain Unicode characters unsupported by legacy Windows pipes.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="*")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--synonyms", type=Path, default=DEFAULT_SYNONYMS)
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    try:
        index = ExpandedBM25Search(load_documents(args.data), load_synonyms(args.synonyms))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not load search resources: {error}\n")
    if args.query:
        try:
            show(index, " ".join(args.query), args.limit)
        except ValueError as error:
            parser.error(str(error))
        return
    print("BM25 + query expansion. Enter a condition, or quit to exit.")
    while True:
        try:
            query = input("\nCondition> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if query.lower() in {"quit", "exit"}:
            break
        try:
            show(index, query, args.limit)
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    main()
