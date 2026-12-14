"""Minimal built-in Tkinter GUI for excel-batch-consolidator (zero extra deps)."""

from __future__ import annotations

import os
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from excel_consolidator.batch_scanner import BatchConsolidator


def launch_gui() -> None:
    root = tk.Tk()
    root.title("Excel Batch Consolidator")
    root.geometry("620x360")
    root.resizable(False, False)

    folder_var = tk.StringVar()
    output_var = tk.StringVar()
    recursive_var = tk.BooleanVar(value=False)
    status_var = tk.StringVar(value="Chọn thư mục chứa các file Excel/CSV để bắt đầu.")

    frame = ttk.Frame(root, padding=16)
    frame.pack(fill=tk.BOTH, expand=True)

    ttk.Label(frame, text="Thư mục nguồn (.xlsx, .xls, .csv):").grid(row=0, column=0, sticky="w", pady=(0, 4))
    ttk.Entry(frame, textvariable=folder_var, width=58).grid(row=1, column=0, sticky="ew", padx=(0, 8))

    def pick_folder() -> None:
        chosen = filedialog.askdirectory(title="Chọn thư mục chứa file Excel/CSV")
        if chosen:
            folder_var.set(chosen)

    ttk.Button(frame, text="Chọn thư mục...", command=pick_folder).grid(row=1, column=1, sticky="ew")

    ttk.Label(frame, text="File Excel đầu ra (để trống = tự lưu vào Downloads):").grid(
        row=2, column=0, sticky="w", pady=(12, 4)
    )
    ttk.Entry(frame, textvariable=output_var, width=58).grid(row=3, column=0, sticky="ew", padx=(0, 8))

    def pick_output() -> None:
        chosen = filedialog.asksaveasfilename(
            title="Lưu file Excel tổng hợp",
            defaultextension=".xlsx",
            filetypes=[("Excel Workbook", "*.xlsx")],
        )
        if chosen:
            output_var.set(chosen)

    ttk.Button(frame, text="Chọn nơi lưu...", command=pick_output).grid(row=3, column=1, sticky="ew")

    ttk.Checkbutton(frame, text="Quét cả thư mục con (recursive)", variable=recursive_var).grid(
        row=4, column=0, sticky="w", pady=(10, 10)
    )

    log_box = tk.Text(frame, height=7, width=70, state=tk.DISABLED, wrap="word")
    log_box.grid(row=6, column=0, columnspan=2, sticky="nsew", pady=(10, 8))

    def append_log(text: str) -> None:
        log_box.configure(state=tk.NORMAL)
        log_box.insert(tk.END, text + "\n")
        log_box.see(tk.END)
        log_box.configure(state=tk.DISABLED)

    run_btn = ttk.Button(frame, text="Gộp & Chuẩn Hóa Excel")
    run_btn.grid(row=5, column=0, columnspan=2, sticky="ew", pady=(4, 4))

    def on_run() -> None:
        src = folder_var.get().strip()
        if not src:
            messagebox.showwarning("Thiếu thư mục", "Vui lòng chọn thư mục nguồn trước.")
            return

        run_btn.configure(state=tk.DISABLED)
        status_var.set("Đang xử lý...")
        append_log(f"Đang quét: {src}")

        def worker() -> None:
            consolidator = BatchConsolidator()
            res = consolidator.consolidate_folder(
                folder_path=src,
                output_excel_path=output_var.get().strip() or None,
                recursive=recursive_var.get(),
            )

            def finish() -> None:
                run_btn.configure(state=tk.NORMAL)
                status_var.set(res.message)
                append_log(res.message)
                if res.output_path:
                    append_log(f"Đã lưu: {res.output_path}")
                if res.success and res.output_path and Path(res.output_path).exists():
                    if messagebox.askyesno("Hoàn tất", f"{res.message}\n\nMở file kết quả ngay?"):
                        os.startfile(res.output_path)

            root.after(0, finish)

        threading.Thread(target=worker, daemon=True).start()

    run_btn.configure(command=on_run)

    ttk.Label(frame, textvariable=status_var, foreground="#444").grid(
        row=7, column=0, columnspan=2, sticky="w"
    )
    frame.columnconfigure(0, weight=1)
    root.mainloop()
