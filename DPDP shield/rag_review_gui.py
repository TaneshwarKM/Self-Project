import json
import queue
import re
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

from ask_dpdp import (
    ask_ollama,
    chunks_path,
    get_neighboring_context,
    model_name
)
from search_chunks import search_chunks


# Holds the passages selected by the latest search.
selected_chunks = []

# The background worker puts its result here.
answer_queue = queue.Queue()


def clear_previous_results(*args):
    """Clear results whenever the question changes."""
    global selected_chunks

    selected_chunks = []
    source_box.delete("1.0", tk.END)
    answer_box.delete("1.0", tk.END)
    ask_button.config(state="disabled")
    status_label.config(text="Enter a question and find passages.")


def search_document():
    global selected_chunks

    question = question_var.get().strip()
    selected_chunks = []
    source_box.delete("1.0", tk.END)
    answer_box.delete("1.0", tk.END)
    ask_button.config(state="disabled")

    if not question:
        messagebox.showinfo("Question needed", "Please enter a question.")
        return

    try:
        with chunks_path.open("r", encoding="utf-8") as file:
            chunks = json.load(file)
    except (OSError, json.JSONDecodeError) as error:
        messagebox.showerror(
            "Unable to load chunks",
            f"Could not read the document chunks:\n\n{error}"
        )
        return

    results = search_chunks(question, chunks)

    if not results:
        source_box.insert(
            tk.END,
            "No matching passages found.\n\n"
            "Try different keywords. This does not prove the information "
            "is absent from the document."
        )
        status_label.config(text="No matching passages found.")
        return

    _, top_chunk, matched_words = results[0]
    selected_chunks = get_neighboring_context(top_chunk, chunks)

    source_box.insert(tk.END, f"Question: {question}\n")
    source_box.insert(tk.END, f"Top match: {top_chunk['chunk_id']}\n")
    source_box.insert(
        tk.END,
        f"Matched words: {', '.join(matched_words)}\n\n"
    )
    source_box.insert(
        tk.END,
        "Review these passages against the original PDF. "
        "They may be incomplete or irrelevant.\n\n"
    )

    for number, chunk in enumerate(selected_chunks, start=1):
        if chunk["chunk_id"] == top_chunk["chunk_id"]:
            label = "top match"
        else:
            label = "neighbor"

        source_box.insert(
            tk.END,
            f"--- Source {number}: {label} ---\n"
            f"Document: {chunk['document']}\n"
            f"PDF page: {chunk['pdf_page']}\n"
            f"Chunk: {chunk['chunk_id']}\n\n"
            f"{chunk['text']}\n\n"
        )

    ask_button.config(state="normal")
    status_label.config(
        text="Passages found. Review them or ask Qwen for a draft."
    )


def generate_answer():
    """Start Qwen in a background thread so the window stays responsive."""
    if not selected_chunks:
        messagebox.showinfo(
            "Find passages first",
            "Search for passages before asking Qwen."
        )
        return

    question = question_var.get().strip()
    context = list(selected_chunks)

    answer_box.delete("1.0", tk.END)
    answer_box.insert(tk.END, "Waiting for Qwen...\n")

    # Prevent the question or sources from changing during generation.
    question_entry.config(state="disabled")
    search_button.config(state="disabled")
    ask_button.config(state="disabled")
    status_label.config(text=f"Asking {model_name}. Please wait...")

    def worker():
        try:
            answer = ask_ollama(question, context)
            answer_queue.put(("success", answer))
        except Exception as error:
            answer_queue.put(("error", str(error)))

    threading.Thread(target=worker, daemon=True).start()
    root.after(200, check_for_answer)


def check_for_answer():
    """Check for the worker's result from the main GUI thread."""
    try:
        result_type, result = answer_queue.get_nowait()
    except queue.Empty:
        root.after(200, check_for_answer)
        return

    question_entry.config(state="normal")
    search_button.config(state="normal")
    ask_button.config(state="normal")
    answer_box.delete("1.0", tk.END)

    if result_type == "error":
        answer_box.insert(
            tk.END,
            f"Unable to get an answer from Ollama:\n\n{result}\n\n"
            "Make sure Ollama is running and the model is installed."
        )
        status_label.config(text="Qwen request failed.")
        return

    if not result:
        answer_box.insert(tk.END, "Qwen returned an empty response.")
        status_label.config(text="Qwen returned no answer.")
        return

    answer_box.insert(tk.END, "UNVERIFIED AI DRAFT\n\n")
    answer_box.insert(tk.END, result + "\n\n")

    labels = re.findall(
        r"\[Source\s+(\d+)\]",
        result,
        flags=re.IGNORECASE
    )

    if not labels:
        answer_box.insert(tk.END, "Note: No [Source N] labels were found.\n")
    elif any(
        not 1 <= int(label) <= len(selected_chunks)
        for label in labels
    ):
        answer_box.insert(tk.END, "Warning: An invalid source number was used.\n")
    else:
        answer_box.insert(
            tk.END,
            "Source numbers exist, but their accuracy has not been checked.\n"
        )

    answer_box.insert(
        tk.END,
        "\nCheck every claim, condition, exception, and citation against "
        "the source passages and original PDF."
    )
    status_label.config(text="Draft ready. Review it carefully.")


root = tk.Tk()
root.title("DPDP Shield — RAG Review Prototype")
root.geometry("1000x800")
root.minsize(700, 600)

main = ttk.Frame(root, padding=12)
main.pack(fill="both", expand=True)

ttk.Label(
    main,
    text="DPDP Shield — RAG Review Prototype",
    font=("Segoe UI", 16, "bold")
).pack(anchor="w")

ttk.Label(
    main,
    text=(
        "Use fictional questions. AI answers can be incomplete or wrong. "
        "This prototype is not legal advice."
    ),
    wraplength=950
).pack(anchor="w", pady=(4, 10))

ttk.Label(main, text="Enter your question:").pack(anchor="w")

question_var = tk.StringVar()
question_entry = ttk.Entry(main, textvariable=question_var)
question_entry.pack(fill="x", pady=(4, 8))

buttons = ttk.Frame(main)
buttons.pack(anchor="w", pady=(0, 10))

search_button = ttk.Button(
    buttons,
    text="1. Find passages",
    command=search_document
)
search_button.pack(side="left", padx=(0, 8))

ask_button = ttk.Button(
    buttons,
    text="2. Ask Qwen",
    command=generate_answer,
    state="disabled"
)
ask_button.pack(side="left")

ttk.Label(main, text="Source passages:").pack(anchor="w")

source_box = scrolledtext.ScrolledText(main, height=10, wrap="word")
source_box.pack(fill="both", expand=True, pady=(4, 10))

ttk.Label(main, text="Unverified AI draft:").pack(anchor="w")

answer_box = scrolledtext.ScrolledText(main, height=7, wrap="word")
answer_box.pack(fill="both", expand=True, pady=(4, 8))

status_label = ttk.Label(
    main,
    text="Enter a question and find passages.",
    wraplength=950
)
status_label.pack(anchor="w")

# Clear old sources and answers if the question changes.
question_var.trace_add("write", clear_previous_results)

question_entry.focus()
root.mainloop()