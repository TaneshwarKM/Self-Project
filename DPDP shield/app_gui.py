import os
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext, ttk

from shield import mask_personal_info_with_report


opened_file_path = None
last_masked_input = None


def clear_output():
    global last_masked_input

    output_box.config(state="normal")
    output_box.delete("1.0", tk.END)
    output_box.config(state="disabled")

    report_label.config(text="No masking report yet.")
    last_masked_input = None


def open_text_file():
    global opened_file_path

    file_path = filedialog.askopenfilename(
        title="Choose a text file",
        filetypes=[("Text files", "*.txt")]
    )

    if not file_path:
        return

    try:
        with open(file_path, "rb") as file:
            file_data = file.read(1_000_001)

        if len(file_data) > 1_000_000:
            messagebox.showerror(
                "File too large",
                "Please choose a text file smaller than 1 MB."
            )
            return

        text = file_data.decode("utf-8-sig")

        input_box.delete("1.0", tk.END)
        input_box.insert(tk.END, text)

        opened_file_path = file_path
        clear_output()

    except UnicodeDecodeError:
        messagebox.showerror(
            "Unable to read file",
            "Please choose a text file saved using UTF-8 encoding."
        )

    except OSError as error:
        messagebox.showerror(
            "Unable to open file",
            str(error)
        )


def mask_text():
    global last_masked_input

    original_text = input_box.get("1.0", "end-1c")

    if not original_text.strip():
        messagebox.showinfo(
            "No text",
            "Please enter some text or open a text file first."
        )
        return

    masked_text, report = mask_personal_info_with_report(original_text)

    output_box.config(state="normal")
    output_box.delete("1.0", tk.END)
    output_box.insert(tk.END, masked_text)
    output_box.config(state="disabled")

    report_text = (
        f"Email: {report['EMAIL']}  |  "
        f"UPI-like: {report['UPI']}  |  "
        f"PAN-like: {report['PAN']}  |  "
        f"12-digit pattern: {report['AADHAAR']}  |  "
        f"Phone: {report['PHONE']}  |  "
        f"Labeled name: {report['NAME']}"
    )

    report_label.config(text=report_text)
    last_masked_input = original_text


def result_is_current():
    current_input = input_box.get("1.0", "end-1c")

    if last_masked_input is None:
        messagebox.showinfo(
            "No masked result",
            "Please mask the text first."
        )
        return False

    if current_input != last_masked_input:
        messagebox.showwarning(
            "Input changed",
            "The input has changed. Please mask it again."
        )
        return False

    return True


def copy_masked_text():
    if not result_is_current():
        return

    confirmed = messagebox.askyesno(
        "Review before copying",
        "The app may miss personal information or mask the wrong text.\n\n"
        "Have you reviewed the result and want to copy it?"
    )

    if not confirmed:
        return

    masked_text = output_box.get("1.0", "end-1c")

    try:
        window.clipboard_clear()
        window.clipboard_append(masked_text)
        window.update()

        messagebox.showinfo(
            "Copied",
            "The masked text was copied to the clipboard."
        )

    except tk.TclError as error:
        messagebox.showerror(
            "Unable to copy",
            str(error)
        )


def save_masked_file():
    if not result_is_current():
        return

    confirmed = messagebox.askyesno(
        "Review before saving",
        "The app may miss personal information or mask the wrong text.\n\n"
        "Have you reviewed the result and want to save it?"
    )

    if not confirmed:
        return

    save_path = filedialog.asksaveasfilename(
        title="Save masked text",
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt")],
        initialfile="masked_output.txt"
    )

    if not save_path:
        return

    # Avoid replacing the file that was opened.
    if opened_file_path:
        original = os.path.normcase(os.path.realpath(opened_file_path))
        destination = os.path.normcase(os.path.realpath(save_path))

        if original == destination:
            messagebox.showwarning(
                "Choose another file",
                "Please save the masked result to a different file."
            )
            return

    masked_text = output_box.get("1.0", "end-1c")

    try:
        with open(save_path, "w", encoding="utf-8") as file:
            file.write(masked_text)

        messagebox.showinfo(
            "Saved",
            "The masked text was saved successfully."
        )

    except OSError as error:
        messagebox.showerror(
            "Unable to save file",
            str(error)
        )


def clear_text():
    global opened_file_path

    input_box.delete("1.0", tk.END)
    opened_file_path = None
    clear_output()


window = tk.Tk()
window.title("DPDP Shield - Prototype")
window.geometry("900x620")

title = ttk.Label(
    window,
    text="DPDP Shield",
    font=("Arial", 20, "bold")
)
title.pack(pady=(15, 5))

notice = ttk.Label(
    window,
    text=(
        "Prototype: use fictional data only. "
        "The app may miss information or mask the wrong text."
    ),
    wraplength=850
)
notice.pack(pady=(0, 10))

input_label = ttk.Label(
    window,
    text="Enter a message or open a text file:"
)
input_label.pack(anchor="w", padx=20)

input_box = scrolledtext.ScrolledText(
    window,
    height=8,
    wrap=tk.WORD,
    font=("Arial", 11)
)
input_box.pack(fill="both", expand=True, padx=20, pady=5)

button_frame = ttk.Frame(window)
button_frame.pack(pady=10)

open_button = ttk.Button(
    button_frame,
    text="Open Text File",
    command=open_text_file
)
open_button.pack(side="left", padx=5)

mask_button = ttk.Button(
    button_frame,
    text="Mask Information",
    command=mask_text
)
mask_button.pack(side="left", padx=5)

copy_button = ttk.Button(
    button_frame,
    text="Copy Masked Text",
    command=copy_masked_text
)
copy_button.pack(side="left", padx=5)

save_button = ttk.Button(
    button_frame,
    text="Save Masked File",
    command=save_masked_file
)
save_button.pack(side="left", padx=5)

clear_button = ttk.Button(
    button_frame,
    text="Clear",
    command=clear_text
)
clear_button.pack(side="left", padx=5)

report_title = ttk.Label(
    window,
    text="Masking report:",
    font=("Arial", 10, "bold")
)
report_title.pack(anchor="w", padx=20)

report_label = ttk.Label(
    window,
    text="No masking report yet.",
    wraplength=850
)
report_label.pack(anchor="w", padx=20, pady=(2, 5))

report_notice = ttk.Label(
    window,
    text="Counts show pattern replacements, not verified personal details.",
    wraplength=850
)
report_notice.pack(anchor="w", padx=20)

output_label = ttk.Label(window, text="Masked result:")
output_label.pack(anchor="w", padx=20, pady=(10, 0))

output_box = scrolledtext.ScrolledText(
    window,
    height=8,
    wrap=tk.WORD,
    font=("Arial", 11),
    state="disabled"
)
output_box.pack(fill="both", expand=True, padx=20, pady=(5, 20))

window.mainloop()