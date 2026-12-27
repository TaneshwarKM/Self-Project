import json
from pathlib import Path

from pypdf import PdfReader


# Find files relative to this script.
project_folder = Path(__file__).resolve().parent
pdf_path = project_folder / "documents" / "dpdp_act_2023.pdf"
output_path = project_folder / "documents" / "dpdp_chunks.json"

# Each chunk contains up to 900 characters.
# Adjacent chunks on the same page share 150 characters.
chunk_size = 900
overlap = 150


def split_into_chunks(text):
    chunks = []
    start = 0

    while start < len(text):
        chunk = text[start:start + chunk_size]
        chunks.append(chunk)

        if start + chunk_size >= len(text):
            break

        start += chunk_size - overlap

    return chunks


def main():
    if not pdf_path.exists():
        print(f"PDF not found: {pdf_path}")
        return

    reader = PdfReader(pdf_path)
    all_chunks = []
    empty_pages = []

    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        # Replace repeated spaces and line breaks with single spaces.
        text = " ".join(text.split())

        if not text:
            empty_pages.append(page_number)
            continue

        page_chunks = split_into_chunks(text)

        for chunk_number, chunk_text in enumerate(page_chunks, start=1):
            all_chunks.append({
                "document": pdf_path.name,
                "pdf_page": page_number,
                "chunk_id": f"page_{page_number}_chunk_{chunk_number}",
                "text": chunk_text
            })

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(all_chunks, file, ensure_ascii=False, indent=2)

    print(f"PDF pages: {len(reader.pages)}")
    print(f"Total chunks: {len(all_chunks)}")
    print(f"Chunks saved to: {output_path}")

    if empty_pages:
        print(f"Pages with no extracted text: {empty_pages}")

    if all_chunks:
        print("\nFirst chunk preview:")
        print(f"ID: {all_chunks[0]['chunk_id']}")
        print(f"PDF page: {all_chunks[0]['pdf_page']}")
        print(all_chunks[0]["text"][:300])
    else:
        print("No text was extracted, so no chunks were created.")


if __name__ == "__main__":
    main()