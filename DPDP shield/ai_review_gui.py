import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

import spacy

from ai_shield import mask_with_ai


# We load the model only when the user first clicks Analyze.
nlp = None


def clear_results():
    """Remove results that may no longer match the input."""
    output_box.delete("1.0", tk.END)
    names_box.delete("1.0", tk.END)
    report_label.config(text="No analysis yet.")


def input_changed(event=None):
    """Clear old results whenever the input text changes."""
    if input_box.edit_modified():
        input_box.edit_modified(False)
        clear_results()
        status_label.config(
            text="Input changed. Click Analyze again."
        )


def analyze_text():
    global nlp

    message = input_box.get("1.0", "end-1c")

    # Do not leave an old result visible if this attempt fails.
    clear_results()

    if not message.strip():
        status_label.config(text="Enter some text first.")
        messagebox.showinfo(
            "No text",
            "Please enter some text to review."
        )
        return

    try:
        if nlp is None:
            status_label.config(text="Loading AI model. Please wait...")
            root.update_idletasks()

            # The model is loaded locally.
            nlp = spacy.load("en_core_web_md")

        status_label.config(text="Analyzing text. Please wait...")
        root.update_idletasks()

        masked_text, report, suggested_names = mask_with_ai(message, nlp)

        # Display the masked result. This box is editable so the user
        # can make corrections during review.
        output_box.insert("1.0", masked_text)

        if suggested_names:
            names_box.insert(
                "1.0",
                "\n".join(suggested_names)
            )
        else:
            names_box.insert("1.0", "No names suggested by the AI model.")

        report_parts = [
            f"AI name suggestions: {len(suggested_names)}"
        ]

        for category, count in report.items():
            report_parts.append(f"{category}: {count}")

        report_label.config(text=" | ".join(report_parts))

        status_label.config(
            text="Analysis complete. Review and correct the output before sharing."
        )

    except Exception as error:
        status_label.config(text="Analysis failed.")
        messagebox.showerror(
            "Unable to analyze text",
            f"An error occurred:\n\n{error}"
        )


# -------------------------
# Build the application window
# -------------------------

root = tk.Tk()
root.title("DPDP Shield — AI Review Prototype")
root.geometry("950x800")
root.minsize(700, 600)

main = ttk.Frame(root, padding=12)
main.pack(fill="both", expand=True)

ttk.Label(
    main,
    text="DPDP Shield — AI Review Prototype",
    font=("Segoe UI", 16, "bold")
).pack(anchor="w")

ttk.Label(
    main,
    text=(
        "Use fictional text while testing. AI and rules can miss "
        "personal information or mask the wrong text."
    ),
    wraplength=900
).pack(anchor="w", pady=(4, 12))

ttk.Label(
    main,
    text="1. Enter text to review",
    font=("Segoe UI", 10, "bold")
).pack(anchor="w")

input_box = scrolledtext.ScrolledText(main, height=7, wrap="word")
input_box.pack(fill="both", expand=True, pady=(4, 10))

ttk.Button(
    main,
    text="Analyze and mask",
    command=analyze_text
).pack(anchor="w", pady=(0, 10))

ttk.Label(
    main,
    text="2. Review AI-suggested names",
    font=("Segoe UI", 10, "bold")
).pack(anchor="w")

names_box = scrolledtext.ScrolledText(main, height=3, wrap="word")
names_box.pack(fill="x", pady=(4, 10))

ttk.Label(
    main,
    text="3. Review and edit the masked output",
    font=("Segoe UI", 10, "bold")
).pack(anchor="w")

output_box = scrolledtext.ScrolledText(main, height=7, wrap="word")
output_box.pack(fill="both", expand=True, pady=(4, 8))

report_label = ttk.Label(
    main,
    text="No analysis yet.",
    wraplength=900
)
report_label.pack(anchor="w", pady=(0, 8))

status_label = ttk.Label(
    main,
    text="Enter text and click Analyze.",
    wraplength=900
)
status_label.pack(anchor="w")

# Clear the old analysis if the user changes the input.
input_box.bind("<<Modified>>", input_changed)
input_box.edit_modified(False)

root.mainloop()