"""Rank DailyMed indication documents with rank-bm25's BM25Okapi."""

import argparse
import csv
from pathlib import Path

from rank_bm25 import BM25Okapi
from keyword_search import DEFAULT_DATA, load_documents, supporting_passages, tokenize


class BM25Search:
    def __init__(self, documents):
        self.documents = list(documents)
        if not self.documents:
            raise ValueError("Cannot build an index from an empty dataset.")
        corpus = [tokenize(row["indications"]) for row in self.documents]
        if not any(corpus):
            raise ValueError("Dataset has no searchable words.")
        self.token_sets = [set(tokens) for tokens in corpus]
        self.index = BM25Okapi(corpus, k1=1.5, b=0.75, epsilon=0.25)

    def search(self, query):
        tokens = tokenize(query)
        if not tokens:
            raise ValueError("Enter at least one word or number to search.")
        scores = self.index.get_scores(tokens)
        terms = set(tokens)
        # Okapi IDF can be zero or negative in small corpora. Include actual
        # lexical matches regardless of score; never return nonmatching labels.
        results = [dict(row, score=float(score))
                   for row, score, words in zip(self.documents, scores, self.token_sets)
                   if terms.intersection(words)]
        return sorted(results, key=lambda row: (
            -row["score"], row["drug_name"].casefold(), row["drug_id"]))


def display_results(index, query, limit):
    results = index.search(query)
    print(f"\nQuery: {query}")
    print(f"Found {len(results)} matching label(s); showing {min(limit, len(results))}.")
    if not results:
        print("No matching vocabulary. Synonyms and spelling correction are not enabled.")
        return
    print("Order: BM25 score (highest first).")
    print("Scores measure text relevance, not treatment suitability; they are not percentages.")
    for position, row in enumerate(results[:limit], 1):
        print(f"\n{position}. {row['drug_name']} | Score: {row['score']:.4f}")
        for passage in supporting_passages(row["indications"], query):
            print(f"   Indication text: {passage}")
        print(f"   Source: {row['source_url']}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", nargs="*", help="Condition keywords; omit for interactive search")
    parser.add_argument("--data", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be at least 1")
    try:
        index = BM25Search(load_documents(args.data))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not build BM25 index: {error}\n")
    if args.query:
        try:
            display_results(index, " ".join(args.query), args.limit)
        except ValueError as error:
            parser.error(str(error))
        return
    print(f"BM25 search: {len(index.documents)} labels indexed.")
    print("Enter condition keywords, or type quit to exit.")
    while True:
        try:
            query = input("\nCondition> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye.")
            break
        if query.lower() in {"quit", "exit"}:
            break
        try:
            display_results(index, query, args.limit)
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    main()
