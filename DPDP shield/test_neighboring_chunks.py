import json
from pathlib import Path

from search_chunks import search_chunks


project_folder = Path(__file__).resolve().parent
chunks_path = project_folder / "documents" / "dpdp_chunks.json"


def main():
    if not chunks_path.exists():
        print(f"Chunks file not found: {chunks_path}")
        print("Run create_chunks.py first.")
        return

    with chunks_path.open("r", encoding="utf-8") as file:
        chunks = json.load(file)

    question = input("Enter a question about the DPDP Act: ").strip()

    if not question:
        print("Please enter a question.")
        return

    results = search_chunks(question, chunks)

    if not results:
        print("No matching chunks found. Try different keywords.")
        return

    # Take the highest-ranked result.
    _, top_chunk, matched_words = results[0]

    print(f"\nTop match: {top_chunk['chunk_id']}")
    print(f"PDF page: {top_chunk['pdf_page']}")
    print(f"Matched words: {', '.join(matched_words)}")

    # Find chunks from the same document and PDF page.
    page_chunks = [
        chunk for chunk in chunks
        if chunk["document"] == top_chunk["document"]
        and chunk["pdf_page"] == top_chunk["pdf_page"]
    ]

    top_index = next(
        index for index, chunk in enumerate(page_chunks)
        if chunk["chunk_id"] == top_chunk["chunk_id"]
    )

    start = max(0, top_index - 1)
    end = min(len(page_chunks), top_index + 2)

    print("\n--- Top match and neighboring chunks ---\n")

    for chunk in page_chunks[start:end]:
        if chunk["chunk_id"] == top_chunk["chunk_id"]:
            label = "TOP MATCH"
        else:
            label = "NEIGHBOR"

        print(f"[{label}] {chunk['chunk_id']}")
        print(f"PDF page: {chunk['pdf_page']}")
        print(f"Passage: {chunk['text']}\n")


if __name__ == "__main__":
    main()