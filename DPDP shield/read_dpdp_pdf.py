from pathlib import Path

from pypdf import PdfReader


# Locate the PDF relative to this Python file.
project_folder = Path(__file__).resolve().parent
pdf_path = project_folder / "documents" / "dpdp_act_2023.pdf"

if not pdf_path.exists():
    print(f"PDF not found: {pdf_path}")
    print("Check the file name and make sure it is in the documents folder.")
else:
    reader = PdfReader(pdf_path)

    print(f"PDF loaded: {pdf_path.name}")
    print(f"Total pages: {len(reader.pages)}")

    # Find a page that appears to contain the English text.
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""

        if "personal data" in text.lower():
            print(f"\nExample text from PDF page {page_number}:")
            print(text[:500])
            break
    else:
        print("\nCould not find 'personal data' in the extracted text.")
        print("The PDF might need a different text-extraction method.")