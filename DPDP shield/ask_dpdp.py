import json
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from search_chunks import search_chunks


project_folder = Path(__file__).resolve().parent
chunks_path = project_folder / "documents" / "dpdp_chunks.json"

ollama_url = "http://127.0.0.1:11434/api/generate"
model_name = sys.argv[1] if len(sys.argv) > 1 else "qwen2.5:1.5b"


def get_neighboring_context(top_chunk, chunks):
    """Return the top chunk and its immediate same-page neighbors."""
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

    return page_chunks[start:end]


def ask_ollama(question, context_chunks):
    passages = []

    for number, chunk in enumerate(context_chunks, start=1):
        passages.append(
            f"[Source {number}]\n"
            f"Document: {chunk['document']}\n"
            f"PDF page: {chunk['pdf_page']}\n"
            f"Text: {chunk['text']}"
        )

    context = "\n\n".join(passages)

    prompt = f"""You are an assistant answering questions about a document.

Use only the supplied source passages.
If they do not contain enough information, say so.
Do not invent facts, instructions, or sources.
Include relevant conditions and exceptions stated in the passages.
After each point, cite the source using its label, such as [Source 1].
Do not present your answer as legal advice.

SOURCE PASSAGES:
{context}

QUESTION:
{question}

ANSWER:
"""

    request_data = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0
        }
    }

    request = Request(
        ollama_url,
        data=json.dumps(request_data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urlopen(request, timeout=300) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result.get("response", "").strip()


def check_source_labels(answer, number_of_sources):
    """Check label format only, not whether a claim is supported."""
    labels = re.findall(r"\[Source\s+(\d+)\]", answer, flags=re.IGNORECASE)

    if not labels:
        print("\nNote: Qwen did not use a [Source N] label.")
        print("Compare its answer with the passages below.")
        return

    invalid = [
        label for label in labels
        if not 1 <= int(label) <= number_of_sources
    ]

    if invalid:
        print("\nWarning: Qwen used a source label that does not exist.")
    else:
        print("\nSource labels were found.")
        print("Still check that each cited passage supports the claim.")


def show_sources(context_chunks, top_chunk):
    print("\n--- Source passages sent to Qwen ---")
    print("Check whether these passages support its answer.\n")

    for number, chunk in enumerate(context_chunks, start=1):
        if chunk["chunk_id"] == top_chunk["chunk_id"]:
            match_type = "top search match"
        else:
            match_type = "neighboring chunk"

        print(f"[Source {number}] ({match_type})")
        print(f"Document: {chunk['document']}")
        print(f"PDF page: {chunk['pdf_page']}")
        print(f"Chunk ID: {chunk['chunk_id']}")
        print(f"Passage: {chunk['text']}")
        print()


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
        print("No matching passages found. Try different keywords.")
        return

    # Use the highest-ranked match and its immediate neighbors.
    _, top_chunk, matched_words = results[0]
    context_chunks = get_neighboring_context(top_chunk, chunks)

    print(f"\nTop search match: {top_chunk['chunk_id']}")
    print(f"PDF page: {top_chunk['pdf_page']}")
    print(f"Matched words: {', '.join(matched_words)}")

    print("\nContext selected for Qwen:")
    for number, chunk in enumerate(context_chunks, start=1):
        print(
            f"- [Source {number}]: PDF page {chunk['pdf_page']}, "
            f"{chunk['chunk_id']}"
        )

    print(f"\nAsking {model_name}. This may take a little time...\n")

    try:
        answer = ask_ollama(question, context_chunks)
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        print(f"Ollama returned an error: {details}")
        print("Check the model name using: ollama list")
        return
    except URLError as error:
        print(f"Could not connect to Ollama: {error.reason}")
        print("Make sure Ollama is running, then try again.")
        return
    except TimeoutError:
        print("Ollama took too long to respond. Please try again.")
        return

    if not answer:
        print("The model returned an empty response.")
        return

    print("--- Qwen's answer ---")
    print(answer)

    check_source_labels(answer, len(context_chunks))
    show_sources(context_chunks, top_chunk)

    print("Check the passages and PDF before relying on the answer.")
    print("This prototype is not legal advice.")


if __name__ == "__main__":
    main()