\# DPDP Shield



DPDP Shield is a Windows desktop prototype that identifies and masks

some personal-information patterns in text.



The aim is to help a user review text before sharing it. For example,

a user can open a fictional support note, mask matching information,

review the result, and save a separate copy.



\## Important limitations



This is a prototype, not a guarantee of privacy or DPDP compliance.



\- The app can miss personal information or mask unrelated text.

\- It uses pattern matching (regular expressions), not an AI model.

\- A 12-digit order reference may be masked as `\[AADHAAR]`.

\- PAN, Aadhaar and UPI-like matches are not verified as real IDs.

\- Name detection supports only a few labeled, single-word formats.

\- A report count of zero does not mean a document is safe to share.

\- Review the complete output before copying, saving or sharing it.

\- The original file is not automatically changed or deleted.

\- Copied text may remain in the system clipboard or clipboard history.



Use fictional data for testing.



\## Features



\- Enter text directly or open a UTF-8 `.txt` file.

\- Mask selected email, phone, UPI-like, PAN-like and

&#x20; Aadhaar-like patterns.

\- Mask some single-word names after supported labels.

\- Show the number of pattern replacements.

\- Review and copy the masked result.

\- Save the result as a separate text file.

\- Run unit tests and a small set of evaluation examples.



\## Example



Input:



My name is Alex. Email: test@example.com



Possible output:



My name is \[NAME]. Email: \[EMAIL]



The app cannot guarantee that all sensitive details are detected.



\## Project files



\- `shield.py` — masking rules and report.

\- `app\_gui.py` — desktop interface.

\- `evaluate\_shield.py` — small evaluation set.

\- `test\_\*.py` — unit tests.



\## Run from source on Windows



Open PowerShell in the project folder.



If you are setting up the project for the first time:



&#x20;   py -m venv .venv



Run the application:



&#x20;   .\\.venv\\Scripts\\python.exe app\_gui.py



The application uses Python's standard library. Tkinter must be

available in the Python installation.



\## Run tests



&#x20;   .\\.venv\\Scripts\\python.exe -m unittest -v



Run the small evaluation:



&#x20;   .\\.venv\\Scripts\\python.exe evaluate\_shield.py



The evaluation examples are limited. Their results should not be

treated as a measure of overall privacy or production readiness.



\## Build a Windows executable



Install PyInstaller:



&#x20;   .\\.venv\\Scripts\\python.exe -m pip install pyinstaller



Build:



&#x20;   .\\.venv\\Scripts\\python.exe -m PyInstaller --onedir --windowed --name DPDP-Shield app\_gui.py



The executable should appear at:



&#x20;   dist\\DPDP-Shield\\DPDP-Shield.exe



Keep the executable and its supporting files in the same folder.

Test the built version before distributing it.



\## Privacy notes



The current masking code runs locally and does not send text to an AI

service. However, input files remain on the computer, and saved or

copied output can still contain information that the rules missed.



Do not upload real personal data, private documents, credentials or

secrets to a public repository.



\## Future improvements



\- Test against more varied fictional examples.

\- Improve name and phone-number detection.

\- Make uncertain matches easier to review.

\- Explore local AI-based detection after evaluating its limitations.

\- Improve packaging and documentation.

