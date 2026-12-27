import json
import re
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from ask_dpdp import (
    chunks_path,
    get_neighboring_context,
    model_name,
    ollama_url,
    project_folder
)
from search_chunks import search_chunks


report_path = project_folder / "structured_rag_results.txt"

questions = [
    "How can I delete my personal information?",
    "What is a Data Fiduciary?"
]


def normalize_whitespace(text):
    return re.sub(r"\s+", " ", text).strip()


def generate_structured(question, context_chunks):
    passages = []

    for number, chunk in enumerate(context_chunks, start=1):
        passages.append(
            f"[Source {number}]\n"
            f"PDF page: {chunk['pdf_page']}\n"
            f"Text: {chunk['text']}"
        )

    context = "\n\n".join(passages)

    prompt = f"""Answer using only the supplied passages.

Return a JSON object in this format:
{{
  "answer": "Your answer, with labels such as [Source 1].",
  "evidence": [
    {{"source": 1, "quote": "Exact words copied from Source 1"}}
  ]
}}

Rules:
- Include relevant conditions and exceptions in the answer.
- Cite the source for each point.
- Copy evidence quotes exactly, including capitalization.
- Do not invent facts, instructions, or quotes.
- If the passages are insufficient, say so in the answer.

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

    with urlopen(request, timeout=300) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result.get("response", "")


def review_evidence(evidence, context_chunks):
    """Check quote text only—not relevance or completeness."""
    lines = []

    if not isinstance(evidence, list) or not evidence:
        return ["No evidence list was returned."]

    for number, item in enumerate(evidence, start=1):
        lines.append(f"Evidence {number}:")

        if not isinstance(item, dict):
            lines.append("  Invalid evidence item.")
            continue

        source = item.get("source")
        quote = item.get("quote")

        lines.append(f"  Source: {source}")
        lines.append(f"  Quote: {quote}")

        if type(source) is not int or not 1 <= source <= len(context_chunks):
            lines.append("  Quote check: invalid source number.")
            continue

        if not isinstance(quote, str) or not quote.strip():
            lines.append("  Quote check: empty or invalid quote.")
            continue

        source_text = context_chunks[source - 1]["text"]

        if normalize_whitespace(quote) in normalize_whitespace(source_text):
            lines.append("  Quote check: FOUND in the numbered passage.")
        else:
            lines.append("  Quote check: NOT FOUND in the numbered passage.")

    return lines


def main():
    if not chunks_path.exists():
        print(f"Chunks file not found: {chunks_path}")
        return

    with chunks_path.open("r", encoding="utf-8") as file:
        chunks = json.load(file)

    report = [
        "DPDP SHIELD — STRUCTURED ANSWER EXPERIMENT",
        "Manual review is required. Quote matches do not prove correctness.",
        "=" * 70,
        ""
    ]

    for index, question in enumerate(questions, start=1):
        print(f"Running question {index}/{len(questions)}...")

        report.append(f"QUESTION {index}: {question}")
        results = search_chunks(question, chunks)

        if not results:
            report.append("No matching passages found.")
            report.append("")
            continue

        top_chunk = results[0][1]
        context_chunks = get_neighboring_context(top_chunk, chunks)

        report.append(f"Top match: {top_chunk['chunk_id']}")
        report.append("")

        try:
            raw_answer = generate_structured(question, context_chunks)
        except HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            report.append(f"Ollama HTTP error: {details}")
            report.append("")
            continue
        except URLError as error:
            report.append(f"Could not connect to Ollama: {error.reason}")
            report.append("")
            continue
        except TimeoutError:
            report.append("Ollama took too long to respond.")
            report.append("")
            continue

        try:
            answer = json.loads(raw_answer)
        except json.JSONDecodeError:
            report.append("Qwen returned invalid JSON:")
            report.append(raw_answer)
            report.append("")
            continue

        if not isinstance(answer, dict):
            report.append("Qwen returned an unexpected JSON structure:")
            report.append(raw_answer)
            report.append("")
            continue

        report.append("QWEN'S ANSWER:")
        report.append(str(answer.get("answer", "(No answer returned)")))
        report.append("")

        report.append("EVIDENCE CHECK:")
        report.extend(review_evidence(answer.get("evidence"), context_chunks))
        report.append("")

        report.append("PASSAGES SENT TO QWEN:")
        for number, chunk in enumerate(context_chunks, start=1):
            report.append(
                f"[Source {number}] PDF page {chunk['pdf_page']}, "
                f"{chunk['chunk_id']}"
            )
            report.append(chunk["text"])
            report.append("")

        report.append("-" * 70)
        report.append("")

    report_path.write_text("\n".join(report), encoding="utf-8")

    print(f"\nExperiment finished. Report saved to:\n{report_path}")
    print("Review the answer and evidence against the source passages.")


if __name__ == "__main__":
    main()