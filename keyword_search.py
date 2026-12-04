"""Boolean AND keyword baseline over saved DailyMed indication text."""

import argparse
import csv
import re
from pathlib import Path

DATASET_FILENAME = "final_dataset_500Records.csv"
DEFAULT_DATA = Path(__file__).resolve().parent / "data" / DATASET_FILENAME


def tokenize(text):
    """Case-insensitive whole words; punctuation and hyphens separate words."""
    return re.findall(r"[^\W_]+", text.lower(), flags=re.UNICODE)


def load_documents(path=DEFAULT_DATA):
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"drug_id", "drug_name", "indications", "source_url"}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError("Dataset must contain drug_id, drug_name, indications, source_url.")
        documents = list(reader)
    if not documents:
        raise ValueError("Dataset is empty. Run collect_data.py first.")
    if any(not all(row.get(field, "").strip() for field in required) for row in documents):
        raise ValueError("Dataset contains a record with missing required values.")
    return documents


def search(documents, query):
    """Require every query token anywhere in indications; return stable alphabetical order.

    No stemming, synonyms, stopword removal, or medical inference is performed.
    All matches are tied under this Boolean baseline.
    """
    terms = set(tokenize(query))
    if not terms:
        raise ValueError("Enter at least one word or number to search.")
    return sorted(
        (row for row in documents if terms.issubset(set(tokenize(row["indications"])))),
        key=lambda row: (row["drug_name"].casefold(), row["drug_id"]),
    )


def supporting_passages(text, query):
    """Return original paragraphs covering the terms, without truncating qualifiers."""
    remaining = set(tokenize(query))
    passages = []
    for paragraph in re.split(r"\n\s*\n", text):
        found = remaining.intersection(tokenize(paragraph))
        if found:
            passages.append(paragraph)
            remaining -= found
        if not remaining:
            break
    return passages


def display_results(documents, query, limit):
    results = search(documents, query)
    print(f"\nQuery: {query}")
    print(f"Found {len(results)} matching label(s); showing {min(limit, len(results))}.")
    if not results:
        print("No keyword matches. Try terminology present in the labels; synonyms are not enabled.")
        return
    print("Order: alphabetical (Boolean matches have no relevance score).")
    print("These are text matches, not confirmed treatment relationships or recommendations.")
    for index, row in enumerate(results[:limit], 1):
        print(f"\n{index}. {row['drug_name']}")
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
        documents = load_documents(args.data)
    except (OSError, ValueError, csv.Error) as error:
        parser.exit(1, f"Could not load dataset: {error}\n")
    if args.query:
        try:
            display_results(documents, " ".join(args.query), args.limit)
        except ValueError as error:
            parser.error(str(error))
        return
    print(f"Drug-Condition Search: {len(documents)} labels loaded.")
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
            display_results(documents, query, args.limit)
        except ValueError as error:
            print(error)


if __name__ == "__main__":
    main()
