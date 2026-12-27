import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ask_dpdp import (
    chunks_path,
    get_neighboring_context,
    model_name,
    ollama_url
)
from search_chunks import search_chunks


def normalize_whitespace(text):
    """Make whitespace consistent before comparing quotations."""
    return re.sub(r"\s+", " ", text).strip()


def main():
    if not chunks_path.exists():
        print(f"Chunks file not found: {chunks_path}")
        return

    with chunks_path.open("r", encoding="utf-8") as file:
        chunks = json.load(file)

    question = "What does the Act say about erasure of personal data?"
    results = search_chunks(question, chunks)

    if not results:
        print("No matching passages found.")
        return

    top_chunk = results[0][1]
    context_chunks = get_neighboring_context(top_chunk, chunks)

    passages = []
    for number, chunk in enumerate(context_chunks, start=1):
        passages.append(
            f"[Source {number}] "
            f"PDF page {chunk['pdf_page']}\n"
            f"{chunk['text']}"
        )

    context = "\n\n".join(passages)

    prompt = f"""Find evidence relevant to the question in the passages.

Return a JSON object with this structure:
{{
  "evidence": [
    {{"source": 1, "quote": "exact words copied from source 1"}}
  ]
}}

Rules:
- Copy each quote exactly from its numbered source.
- Include relevant conditions and exceptions if the passages contain them.
- Do not add an answer or invent a quotation.
- If there is no relevant evidence, return {{"evidence": []}}.

PASSAGES:
{context}

QUESTION:
{question}
"""

    request_data = {
        "model": model_name,
        "prompt": prompt,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0}
    }

    request = Request(
        ollama_url,
        data=json.dumps(request_data).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    print(f"Testing evidence extraction with {model_name}...")
    print(f"Top search match: {top_chunk['chunk_id']}\n")

    try:
        with urlopen(request, timeout=300) as response:
            result = json.loads(response.read().decode("utf-8"))
    except HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        print(f"Ollama HTTP error: {details}")
        return
    except URLError as error:
        print(f"Could not connect to Ollama: {error.reason}")
        return
    except TimeoutError:
        print("Ollama took too long to respond.")
        return

    raw_answer = result.get("response", "")

    try:
        answer = json.loads(raw_answer)
    except json.JSONDecodeError:
        print("Qwen did not return valid JSON.")
        print("Raw response:")
        print(raw_answer)
        return

    if not isinstance(answer, dict) or not isinstance(
        answer.get("evidence"), list
    ):
        print("Qwen returned an unexpected JSON structure:")
        print(raw_answer)
        return

    evidence = answer["evidence"]

    if not evidence:
        print("Qwen did not select any evidence.")
        return

    for number, item in enumerate(evidence, start=1):
        print(f"--- Evidence {number} ---")

        if not isinstance(item, dict):
            print("Rejected: evidence item is not an object.\n")
            continue

        source_number = item.get("source")
        quote = item.get("quote")

        print(f"Source: {source_number}")
        print(f"Quote: {quote}")

        if type(source_number) is not int or not (
            1 <= source_number <= len(context_chunks)
        ):
            print("Rejected: source number is invalid.\n")
            continue

        if not isinstance(quote, str) or not quote.strip():
            print("Rejected: quote is empty or invalid.\n")
            continue

        source_text = context_chunks[source_number - 1]["text"]

        if normalize_whitespace(quote) in normalize_whitespace(source_text):
            print("Quote check: FOUND in the numbered passage.\n")
        else:
            print("Quote check: NOT FOUND in the numbered passage.\n")

    print("Review the selected quotes yourself.")
    print("A matching quote can still be irrelevant or incomplete.")


if __name__ == "__main__":
    main()