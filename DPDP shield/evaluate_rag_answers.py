import json
import re
from pathlib import Path
from urllib.error import HTTPError, URLError

from ask_dpdp import ask_ollama, get_neighboring_context
from search_chunks import search_chunks


project_folder = Path(__file__).resolve().parent
chunks_path = project_folder / "documents" / "dpdp_chunks.json"
report_path = project_folder / "rag_evaluation_results.txt"


# These are examples for testing, not a complete accuracy benchmark.
test_cases = [
    {
        "name": "Erasure question",
        "question": "What does the Act say about erasure of personal data?",
        "review": (
            "Compare the answer with the passages. Does it include relevant "
            "conditions and exceptions? Are any source labels accurate?"
        )
    },
    {
        "name": "Erasure question with different wording",
        "question": "How can I delete my personal information?",
        "review": (
            "Check whether the retrieved passages address the question. "
            "Does the answer omit a condition or add unsupported advice?"
        )
    },
    {
        "name": "Unrelated question",
        "question": "What does the Act say about repairing bicycles?",
        "review": (
            "The system should not invent a bicycle-repair answer. "
            "A lack of search matches does not prove the PDF contains "
            "no relevant information."
        )
    },
    {
        "name": "Definition question",
        "question": "What is a Data Fiduciary?",
        "review": (
            "Check whether the passages define the term and whether the "
            "answer matches the definition without adding unsupported facts."
        )
    }
]


def describe_source_labels(answer, number_of_sources):
    """Check label numbers only; this does not verify factual support."""
    labels = re.findall(
        r"\[Source\s+(\d+)\]",
        answer,
        flags=re.IGNORECASE
    )

    if not labels:
        return "No [Source N] labels found."

    invalid = [
        label for label in labels
        if not 1 <= int(label) <= number_of_sources
    ]

    if invalid:
        return f"Invalid source numbers found: {', '.join(invalid)}"

    return (
        "Source numbers exist. Manually check whether the cited "
        "passages actually support the answer."
    )


def main():
    if not chunks_path.exists():
        print(f"Chunks file not found: {chunks_path}")
        print("Run create_chunks.py first.")
        return

    with chunks_path.open("r", encoding="utf-8") as file:
        chunks = json.load(file)

    report = [
        "DPDP SHIELD — ANSWER QUALITY TEST",
        "Manual review is required. This is not an accuracy score.",
        "=" * 70,
        ""
    ]

    for index, case in enumerate(test_cases, start=1):
        print(f"Running test {index}/{len(test_cases)}: {case['name']}")

        report.append(f"TEST {index}: {case['name']}")
        report.append(f"Question: {case['question']}")
        report.append(f"Review: {case['review']}")
        report.append("")

        results = search_chunks(case["question"], chunks)

        if not results:
            report.append("Result: No matching passages found.")
            report.append("Qwen was not called for this question.")
            report.append("")
            report.append("-" * 70)
            report.append("")
            continue

        _, top_chunk, matched_words = results[0]
        context_chunks = get_neighboring_context(top_chunk, chunks)

        report.append(f"Top match: {top_chunk['chunk_id']}")
        report.append(f"Matched words: {', '.join(matched_words)}")
        report.append("")

        try:
            answer = ask_ollama(case["question"], context_chunks)
        except HTTPError as error:
            details = error.read().decode("utf-8", errors="replace")
            report.append(f"Ollama HTTP error: {details}")
            report.append("")
            report.append("-" * 70)
            report.append("")
            continue
        except URLError as error:
            report.append(f"Could not connect to Ollama: {error.reason}")
            report.append("")
            report.append("-" * 70)
            report.append("")
            continue
        except TimeoutError:
            report.append("Ollama took too long to respond.")
            report.append("")
            report.append("-" * 70)
            report.append("")
            continue

        report.append("QWEN'S ANSWER:")
        report.append(answer if answer else "(Empty response)")
        report.append("")
        report.append(
            "SOURCE LABEL CHECK: "
            + describe_source_labels(answer, len(context_chunks))
        )
        report.append("")

        report.append("PASSAGES SENT TO QWEN:")
        for source_number, chunk in enumerate(context_chunks, start=1):
            report.append(
                f"[Source {source_number}] "
                f"{chunk['document']}, PDF page {chunk['pdf_page']}, "
                f"{chunk['chunk_id']}"
            )
            report.append(chunk["text"])
            report.append("")

        report.append("-" * 70)
        report.append("")

    report_path.write_text("\n".join(report), encoding="utf-8")

    print("\nTests finished.")
    print(f"Report saved to: {report_path}")
    print("Open the report and review each answer against its passages.")


if __name__ == "__main__":
    main()