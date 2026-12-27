import json
import math
import re
from collections import Counter
from pathlib import Path


project_folder = Path(__file__).resolve().parent
chunks_path = project_folder / "documents" / "dpdp_chunks.json"

stop_words = {
    "a", "about", "act", "an", "and", "are", "as", "at",
    "be", "by", "can", "does", "explain", "for", "from",
    "how", "i", "in", "is", "it", "me", "my", "of", "on",
    "or", "say", "tell", "the", "to", "under", "what", "when",
    "where", "which", "who", "with"
}

# A small, manually defined group of related search terms.
deletion_words = {
    "delete", "deletes", "deleted", "deleting", "deletion",
    "erase", "erases", "erased", "erasing", "erasure"
}


def get_words(text):
    """Turn text into lowercase words and remove common words."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in stop_words]


def expand_query(words):
    """Add related terms for the deletion/erasure test."""
    expanded = set(words)

    if expanded.intersection(deletion_words):
        expanded.update(deletion_words)

    return expanded


def search_chunks(question, chunks, limit=3):
    """Rank chunks using matching words and their rarity."""
    query_words = expand_query(get_words(question))

    if not query_words:
        return []

    chunk_words = [set(get_words(chunk["text"])) for chunk in chunks]

    # Count how many chunks contain each word.
    word_frequency = Counter()
    for words in chunk_words:
        word_frequency.update(words)

    total_chunks = len(chunks)
    results = []

    for chunk, words in zip(chunks, chunk_words):
        matched_words = query_words.intersection(words)

        if not matched_words:
            continue

        # A word found in fewer chunks contributes more to the score.
        score = sum(
            math.log((total_chunks + 1) / (word_frequency[word] + 1)) + 1
            for word in matched_words
        )

        results.append((score, chunk, sorted(matched_words)))

    results.sort(key=lambda result: result[0], reverse=True)
    return results[:limit]


def main():
    if not chunks_path.exists():
        print(f"Chunks file not found: {chunks_path}")
        print("Run create_chunks.py first.")
        return

    with chunks_path.open("r", encoding="utf-8") as file:
        chunks = json.load(file)

    if not chunks:
        print("The chunks file is empty.")
        return

    question = input("Enter a question about the DPDP Act: ").strip()

    if not question:
        print("Please enter a question.")
        return

    results = search_chunks(question, chunks)

    if not results:
        print("No matching chunks found. Try different keywords.")
        return

    print("\nTop matching passages:")
    print("The score ranks keyword matches; it is not a confidence level.\n")

    for number, (score, chunk, matched_words) in enumerate(results, start=1):
        print(f"--- Result {number} ---")
        print(f"Document: {chunk['document']}")
        print(f"PDF page: {chunk['pdf_page']}")
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Matched words: {', '.join(matched_words)}")
        print(f"Search score: {score:.2f}")
        print(f"Passage: {chunk['text']}")
        print()


if __name__ == "__main__":
    main()