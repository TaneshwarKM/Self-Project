\# DPDP Shield



DPDP Shield is a Windows desktop prototype for reviewing text for

selected personal-information patterns and searching a local privacy

document.



It is a learning and review tool—not legal advice, a privacy

guarantee, or proof of DPDP compliance.



\## Features



\### Rule-based masking



\- Detects and masks selected email, phone, PAN-like, Aadhaar-like,

&#x20; UPI-like, and labeled-name patterns.

\- Lets users review the output before copying or saving it.

\- Reports pattern replacement counts.



\### AI-assisted name review



\- Uses a local spaCy named-entity recognition model to suggest

&#x20; person names.

\- Applies the existing masking rules to the text.

\- Lets the user review and correct the output.



\### Document assistant



\- Searches text chunks extracted from a local DPDP Act PDF.

\- Uses keyword matching and a small set of manually related terms.

\- Displays the top match and neighboring chunks from the same page.

\- Can ask a local Qwen model through Ollama for an unverified draft.

\- Displays source passages for manual review.



\## Important limitations



\- The masking tools can miss personal information or mask ordinary

&#x20; text. Identifiers are not verified as genuine.

\- A zero count does not mean text is safe to share.

\- The document search is keyword-based, not semantic search.

\- Relevant passages can be missed, and retrieved passages can be

&#x20; incomplete or irrelevant.

\- Qwen can omit important conditions, invent information, or provide

&#x20; missing or incorrect citations.

\- Review the original document and consult a qualified professional

&#x20; when necessary.

\- Use fictional data for testing. Do not upload private documents,

&#x20; credentials, or real personal data to a public repository.



See `RAG\_EVALUATION.md` for examples and observed limitations.



\## Run from the existing development environment



In PowerShell, from the project folder, run:



`.\\.venv\\Scripts\\python.exe dpdp\_shield\_launcher.py`



The AI name-review tool requires spaCy and the `en\_core\_web\_md`

model. The document assistant requires the document chunks. The Qwen

draft feature requires Ollama and a local model.



\## Packaged test version



The packaged launcher and the three tool folders must remain together

as sibling folders. Open `DPDP-Launcher-Safe-Test.exe` inside its

launcher folder.



Ollama and the Qwen model are not included in the packaged folders.

The packaged version should be tested on another Windows computer

before distribution.



\## Tests



Run the automated tests with:



`.\\.venv\\Scripts\\python.exe -m unittest discover -v`



The tests cover selected behaviors. Passing them does not prove that

masking or generated answers are always correct.

