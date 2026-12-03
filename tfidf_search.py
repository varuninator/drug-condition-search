"""Rank DailyMed indication documents using TF-IDF and cosine similarity."""

import argparse
import csv
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from keyword_search import DEFAULT_DATA, load_documents, supporting_passages, tokenize


class TfidfSearch:
    def __init__(self, documents):
        self.documents = list(documents)
        if not self.documents:
            raise ValueError("Cannot build an index from an empty dataset.")
        # Match the keyword baseline's preprocessing, including numeric tokens.
        # Learn vocabulary/IDF only from documents, never from test queries.
        self.vectorizer = TfidfVectorizer(
            tokenizer=tokenize, token_pattern=None, lowercase=False,
            norm="l2", use_idf=True, smooth_idf=True, sublinear_tf=False,
        )
        self.matrix = self.vectorizer.fit_transform(
            row["indications"] for row in self.documents
        )

    def search(self, query):
        if not tokenize(query):
            raise ValueError("Enter at least one word or number to search.")
        vector = self.vectorizer.transform([query])
        if vector.nnz == 0:
            return []
        scores = cosine_similarity(vector, self.matrix).ravel()
        results = [dict(row, score=float(score))
                   for row, score in zip(self.documents, scores) if score > 0]
        return sorted(results, key=lambda row: (
            -row["score"], row["drug_name"].casefold(), row["drug_id"]))


def display_results(index, query, limit):
    results = index.search(query)
    print(f"\nQuery: {query}")
    print(f"Found {len(results)} matching label(s); showing {min(limit, len(results))}.")
    if not results:
        print("No matching vocabulary. Synonyms and spelling correction are not enabled.")
        return
    print("Order: TF-IDF cosine similarity (highest first).")
    print("Scores measure text similarity, not treatment suitability or confidence.")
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
        index = TfidfSearch(load_documents(args.data))
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not build TF-IDF index: {error}\n")
    if args.query:
        try:
            display_results(index, " ".join(args.query), args.limit)
        except ValueError as error:
            parser.error(str(error))
        return
    print(f"TF-IDF search: {len(index.documents)} labels indexed.")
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
