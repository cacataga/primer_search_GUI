import pathlib
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import pandas as pd

from utils.primer_check import check_primer_match, normalize_sequence, validate_sequence


class PrimerSearchApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Primer Search GUI")
        self.geometry("900x600")

        self.target_sequence_var = tk.StringVar()
        self.file_path_var = tk.StringVar()
        self.column_name_var = tk.StringVar(value="primer")

        self._build_widgets()

    def _build_widgets(self) -> None:
        input_frame = ttk.LabelFrame(self, text="Input")
        input_frame.pack(fill=tk.X, padx=12, pady=8)

        ttk.Label(input_frame, text="Target DNA sequence:").grid(
            row=0, column=0, sticky=tk.W, padx=6, pady=6
        )
        target_entry = ttk.Entry(
            input_frame, textvariable=self.target_sequence_var, width=80
        )
        target_entry.grid(row=0, column=1, columnspan=3, sticky=tk.W, padx=6, pady=6)

        ttk.Label(input_frame, text="Primer file (CSV/Excel):").grid(
            row=1, column=0, sticky=tk.W, padx=6, pady=6
        )
        file_entry = ttk.Entry(
            input_frame, textvariable=self.file_path_var, width=60, state="readonly"
        )
        file_entry.grid(row=1, column=1, sticky=tk.W, padx=6, pady=6)
        ttk.Button(input_frame, text="Browse", command=self._browse_file).grid(
            row=1, column=2, sticky=tk.W, padx=6, pady=6
        )

        ttk.Label(input_frame, text="Primer column name:").grid(
            row=2, column=0, sticky=tk.W, padx=6, pady=6
        )
        column_entry = ttk.Entry(
            input_frame, textvariable=self.column_name_var, width=20
        )
        column_entry.grid(row=2, column=1, sticky=tk.W, padx=6, pady=6)

        ttk.Button(input_frame, text="Run", command=self._run_search).grid(
            row=2, column=2, sticky=tk.W, padx=6, pady=6
        )

        result_frame = ttk.LabelFrame(self, text="Results")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        columns = ("primer", "status", "match_position", "matched_sequence")
        self.result_table = ttk.Treeview(
            result_frame, columns=columns, show="headings", height=18
        )
        self.result_table.heading("primer", text="Primer")
        self.result_table.heading("status", text="Status")
        self.result_table.heading("match_position", text="Match Position (0-based)")
        self.result_table.heading("matched_sequence", text="Matched Sequence")
        self.result_table.column("primer", width=200)
        self.result_table.column("status", width=180)
        self.result_table.column("match_position", width=160)
        self.result_table.column("matched_sequence", width=180)

        self.result_table.tag_configure("match", background="#d8f5d8")
        self.result_table.tag_configure("no_match", background="#f8d0d0")

        scrollbar = ttk.Scrollbar(
            result_frame, orient="vertical", command=self.result_table.yview
        )
        self.result_table.configure(yscrollcommand=scrollbar.set)

        self.result_table.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def _browse_file(self) -> None:
        file_path = filedialog.askopenfilename(
            title="Select primer file",
            filetypes=(
                ("CSV files", "*.csv"),
                ("Excel files", "*.xlsx *.xls"),
                ("All files", "*.*"),
            ),
        )
        if file_path:
            self.file_path_var.set(file_path)

    def _load_primer_data(self, file_path: str) -> pd.DataFrame:
        path = pathlib.Path(file_path)
        if path.suffix.lower() == ".csv":
            return pd.read_csv(file_path)
        if path.suffix.lower() in {".xlsx", ".xls"}:
            return pd.read_excel(file_path)
        raise ValueError("Unsupported file format. Please use CSV or Excel.")

    def _run_search(self) -> None:
        target_sequence = normalize_sequence(self.target_sequence_var.get())
        is_valid, error = validate_sequence(target_sequence)
        if not is_valid:
            messagebox.showerror("Input error", error or "Invalid target sequence.")
            return

        file_path = self.file_path_var.get()
        if not file_path:
            messagebox.showerror("Input error", "Please select a primer file.")
            return

        column_name = self.column_name_var.get().strip() or "primer"

        try:
            primer_df = self._load_primer_data(file_path)
        except Exception as exc:
            messagebox.showerror("File error", str(exc))
            return

        if column_name not in primer_df.columns:
            messagebox.showerror(
                "Column error",
                f"Column '{column_name}' not found. Available columns: "
                f"{', '.join(map(str, primer_df.columns))}",
            )
            return

        self.result_table.delete(*self.result_table.get_children())
        primers = primer_df[column_name].dropna().astype(str)
        if primers.empty:
            messagebox.showwarning("No data", "No primers found in the selected column.")
            return

        for primer in primers:
            result = check_primer_match(primer, target_sequence)
            tag = "match" if result.status == "Match" else "no_match"
            match_position = (
                "" if result.match_position is None else str(result.match_position)
            )
            matched_sequence = result.matched_sequence or ""
            self.result_table.insert(
                "",
                tk.END,
                values=(
                    result.primer,
                    result.status,
                    match_position,
                    matched_sequence,
                ),
                tags=(tag,),
            )


if __name__ == "__main__":
    app = PrimerSearchApp()
    app.mainloop()
