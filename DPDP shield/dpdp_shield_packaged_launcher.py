import subprocess
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk


if getattr(sys, "frozen", False):
    # When packaged, the launcher sits in its own folder inside dist.
    bundle_root = Path(sys.executable).resolve().parent.parent
else:
    # When run from Python, locate the test builds in the project folder.
    project_folder = Path(__file__).resolve().parent
    bundle_root = project_folder / "packaging_test" / "dist"


def open_tool(bundle_name):
    executable = bundle_root / bundle_name / f"{bundle_name}.exe"

    if not executable.is_file():
        messagebox.showerror(
            "Executable not found",
            f"Could not find:\n\n{executable}\n\n"
            "Make sure the test build folder is in the expected location."
        )
        return

    try:
        subprocess.Popen(
            [str(executable)],
            cwd=str(executable.parent)
        )
    except OSError as error:
        messagebox.showerror(
            "Unable to open tool",
            f"Could not open {bundle_name}:\n\n{error}"
        )


root = tk.Tk()
root.title("DPDP Shield — Packaged Test")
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
    text="Open one of the packaged prototype tools:",
    wraplength=580
).pack(anchor="w", pady=(5, 15))

ttk.Button(
    main,
    text="Open rule-based masking",
    command=lambda: open_tool("DPDP-Rule-Test")
).pack(fill="x", pady=5)

ttk.Button(
    main,
    text="Open AI-assisted name review",
    command=lambda: open_tool("DPDP-AI-Test")
).pack(fill="x", pady=5)

ttk.Button(
    main,
    text="Open document search and Qwen draft",
    command=lambda: open_tool("DPDP-RAG-Test")
).pack(fill="x", pady=5)

ttk.Label(
    main,
    text=(
        "The tools open in separate windows. Qwen requires Ollama "
        "and the model to be installed and running separately."
    ),
    wraplength=580
).pack(anchor="w", pady=(18, 5))

ttk.Label(
    main,
    text=(
        "Use fictional data. Masking and AI answers can be incorrect "
        "or incomplete. This prototype is not legal advice or a "
        "guarantee of DPDP compliance."
    ),
    wraplength=580
).pack(anchor="w", pady=(5, 0))

root.mainloop()