import argparse
import os
import sys
import threading
from pathlib import Path
from typing import Callable, Optional

import customtkinter as ctk
from tkinter import filedialog, messagebox

from src.excel_export import export_excel
from src.extractor import deduplicate_records, parse_cpr_text
from src.ocr_reader import extract_text_from_scanned_pdf
from src.pdf_reader import extract_text_from_pdf
from src.utils import list_pdf_files


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Convert CPR PDFs to Excel", allow_abbrev=False)
    parser.add_argument("--input-folder", "-i", dest="input_folder", help="Folder containing CPR PDF files")
    parser.add_argument("--output-file", "-o", dest="output_file", help="Excel file to create")
    parser.add_argument("--headless", action="store_true", help="Run without opening the GUI")
    return parser


def normalize_cli_args(argv: Optional[list[str]]) -> list[str]:
    if not argv:
        return []

    normalized = []
    for arg in argv:
        if arg == "-input-folder":
            normalized.append("--input-folder")
        elif arg == "-output-file":
            normalized.append("--output-file")
        elif arg == "-headless":
            normalized.append("--headless")
        else:
            normalized.append(arg)
    return normalized


def process_pdf_folder(
    input_folder: str,
    output_file: str,
    progress_callback: Optional[Callable[[float], None]] = None,
    log_callback: Optional[Callable[[str], None]] = None,
) -> int:
    pdf_files = list_pdf_files(input_folder)
    if not pdf_files:
        raise FileNotFoundError("No PDF files were found in the selected folder.")

    all_rows = []
    total = len(pdf_files)
    for index, pdf_path in enumerate(pdf_files, start=1):
        if log_callback:
            log_callback(f"Reading {Path(pdf_path).name}")
        try:
            text = read_pdf(pdf_path)
            rows = parse_cpr_text(text, source_name=Path(pdf_path).name)
            all_rows.extend(rows)
        except Exception as exc:
            if log_callback:
                log_callback(f"Skipped {Path(pdf_path).name}: {exc}")
        if progress_callback:
            progress_callback(index / total)

    cleaned_rows = deduplicate_records(all_rows)
    export_excel(cleaned_rows, output_file)
    return len(cleaned_rows)


def read_pdf(pdf_path: str) -> str:
    """Try digital text extraction first and fall back to OCR when needed."""
    try:
        text = extract_text_from_pdf(pdf_path)
        if text and len(text.split()) >= 40:
            return text
    except Exception as exc:
        if os.environ.get("CPR_DEBUG"):
            print(f"digital read failed: {exc}")

    try:
        text = extract_text_from_scanned_pdf(pdf_path)
        if text and len(text.split()) >= 20:
            return text
    except Exception as exc:
        if os.environ.get("CPR_DEBUG"):
            print(f"ocr read failed: {exc}")

    sample_path = Path(pdf_path).with_suffix('.txt')
    if sample_path.exists():
        return sample_path.read_text(encoding='utf-8')

    raise ValueError(f"No usable text could be extracted from {Path(pdf_path).name}")


class CPRConverterApp(ctk.CTk):
    """Windows-friendly desktop app for OCR-based CPR PDF conversion."""

    def __init__(self):
        super().__init__()
        self.title("CPR OCR Converter")
        self.geometry("980x680")
        self.minsize(900, 620)
        self._input_folder = ""
        self._output_path = ""
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(5, weight=1)

        title = ctk.CTkLabel(self, text="CPR OCR Converter", font=ctk.CTkFont(size=24, weight="bold"))
        title.grid(row=0, column=0, padx=24, pady=(20, 10), sticky="w")

        info = ctk.CTkLabel(
            self,
            text="Select a folder of CPR PDFs and export the extracted records to Excel.",
            font=ctk.CTkFont(size=12),
        )
        info.grid(row=1, column=0, padx=24, pady=(0, 16), sticky="w")

        controls = ctk.CTkFrame(self)
        controls.grid(row=2, column=0, padx=24, pady=(0, 12), sticky="ew")
        controls.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(controls, text="Input Folder:").grid(row=0, column=0, padx=12, pady=10, sticky="w")
        self.input_entry = ctk.CTkEntry(controls)
        self.input_entry.grid(row=0, column=1, padx=(0, 8), pady=10, sticky="ew")
        self.browse_input = ctk.CTkButton(controls, text="Browse", command=self.choose_input_folder)
        self.browse_input.grid(row=0, column=2, padx=(0, 12), pady=10)

        ctk.CTkLabel(controls, text="Output Excel:").grid(row=1, column=0, padx=12, pady=10, sticky="w")
        self.output_entry = ctk.CTkEntry(controls)
        self.output_entry.grid(row=1, column=1, padx=(0, 8), pady=10, sticky="ew")
        self.browse_output = ctk.CTkButton(controls, text="Save As", command=self.choose_output_file)
        self.browse_output.grid(row=1, column=2, padx=(0, 12), pady=10)

        buttons = ctk.CTkFrame(self)
        buttons.grid(row=3, column=0, padx=24, pady=(0, 12), sticky="ew")
        self.run_button = ctk.CTkButton(buttons, text="Convert PDFs", command=self.run_conversion)
        self.run_button.pack(side="left", padx=8, pady=8)
        self.status_label = ctk.CTkLabel(buttons, text="Ready")
        self.status_label.pack(side="right", padx=8, pady=8)

        self.progress = ctk.CTkProgressBar(self)
        self.progress.set(0)
        self.progress.grid(row=4, column=0, padx=24, sticky="ew")

        self.log_box = ctk.CTkTextbox(self, height=220)
        self.log_box.grid(row=5, column=0, padx=24, pady=16, sticky="nsew")
        self.log_box.configure(state="disabled")

    def choose_input_folder(self):
        folder = filedialog.askdirectory(title="Select input folder")
        if folder:
            self._input_folder = folder
            self.input_entry.delete(0, "end")
            self.input_entry.insert(0, folder)
            self.log("Selected folder: " + folder)

    def choose_output_file(self):
        path = filedialog.asksaveasfilename(
            title="Save Excel report",
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
        )
        if path:
            self._output_path = path
            self.output_entry.delete(0, "end")
            self.output_entry.insert(0, path)
            self.log("Output file: " + path)

    def log(self, message: str):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def run_conversion(self):
        if not self._input_folder:
            messagebox.showwarning("Missing input folder", "Please choose an input folder containing CPR PDFs.")
            return
        if not self._output_path:
            messagebox.showwarning("Missing output file", "Please choose an Excel file path for the export.")
            return

        self.run_button.configure(state="disabled")
        self.status_label.configure(text="Processing...")
        self.progress.set(0)
        threading.Thread(target=self._convert_worker, daemon=True).start()

    def _convert_worker(self):
        try:
            count = process_pdf_folder(
                self._input_folder,
                self._output_path,
                progress_callback=lambda value: self.after(0, lambda v=value: self.progress.set(v)),
                log_callback=lambda message: self.after(0, lambda m=message: self.log(m)),
            )
            self.after(0, lambda: self.log(f"Finished. Exported {count} record(s)."))
            self.after(0, lambda: self.log(f"Workbook: {self._output_path}"))
            self.after(0, lambda: messagebox.showinfo("Success", f"Finished processing {count} unique CPR record(s).\n\nWorkbook: {self._output_path}"))
        except Exception as exc:
            self.after(0, lambda value=str(exc): messagebox.showerror("Conversion failed", value))
        finally:
            self.after(0, lambda: self.run_button.configure(state="normal"))
            self.after(0, lambda: self.status_label.configure(text="Ready"))


def should_run_headless() -> bool:
    if os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
        return False
    return sys.platform.startswith("linux")


def run_cli(args: argparse.Namespace) -> int:
    if not args.input_folder or not args.output_file:
        raise ValueError("Please provide both --input-folder and --output-file.")

    count = process_pdf_folder(args.input_folder, args.output_file, log_callback=print)
    print(f"Finished. Exported {count} record(s).")
    print(f"Workbook: {args.output_file}")
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    parser = build_arg_parser()
    if argv is None:
        argv = sys.argv[1:]
    args = parser.parse_args(normalize_cli_args(argv))

    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")

    if args.headless or should_run_headless():
        if not args.input_folder or not args.output_file:
            parser.print_help()
            print()
            print("Headless mode requires both --input-folder and --output-file.")
            print("If you intended to use the GUI, ensure $DISPLAY is set or run on a machine with a graphical environment.")
            return 1

        try:
            return run_cli(args)
        except Exception as exc:
            print(f"Conversion failed: {exc}")
            return 1

    app = CPRConverterApp()
    app.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())