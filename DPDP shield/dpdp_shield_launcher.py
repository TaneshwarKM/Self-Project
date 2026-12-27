import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


project_folder = Path(__file__).resolve().parent


def open_tool(filename):
    script_path = project_folder / filename

    if not script_path.is_file():
        messagebox.showerror(
            "File not found",
            f"Could not find:\n\n{script_path}"
        )
        return

    try:
        subprocess.Popen(
            [sys.executable, str(script_path)],
            cwd=str(project_folder)
        )
    except OSError as error:
        messagebox.showerror(
            "Unable to open tool",
            f"Could not open {filename}:\n\n{error}"
        )


root = tk.Tk()
root.title("DPDP Shield")
root.geometry("650x450")
root.minsize(550, 400)

main = ttk.Frame(root, padding=20)
main.pack(fill="both", expand=True)

ttk.Label(
    main,
    text="DPDP Shield",
    font=("Segoe UI", 20, "bold")
).pack(anchor="w")

ttk.Label(
    main,
    text=(
        "A local prototype for reviewing personal information "
        "and searching privacy documents."
    ),
    wraplength=580
).pack(anchor="w", pady=(5, 15))

ttk.Button(
    main,
    text="Open rule-based masking",
    command=lambda: open_tool("app_gui.py")
).pack(fill="x", pady=5)

ttk.Button(
    main,
    text="Open AI-assisted name review",
    command=lambda: open_tool("ai_review_gui.py")
).pack(fill="x", pady=5)

ttk.Button(
    main,
    text="Open document search and Qwen draft",
    command=lambda: open_tool("rag_review_gui.py")
).pack(fill="x", pady=5)

ttk.Label(
    main,
    text=(
        "Each tool opens in a separate window. "
        "Use fictional data while testing."
    ),
    wraplength=580
).pack(anchor="w", pady=(18, 5))

ttk.Label(
    main,
    text=(
        "Masking can miss information. AI drafts can be incorrect "
        "or incomplete. This prototype is not legal advice or a "
        "guarantee of DPDP compliance."
    ),
    wraplength=580
).pack(anchor="w", pady=(5, 0))

root.mainloop()