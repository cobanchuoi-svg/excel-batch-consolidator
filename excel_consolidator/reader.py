"""Direct binary spreadsheet reader (.xlsx, .xls, .csv) without OCR or Excel UI."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any, Dict, List

from excel_consolidator.audit import sanitize_table_and_track_audit


SUPPORTED_SPREADSHEET_EXTS = {".xlsx", ".xls", ".csv"}


def read_spreadsheet(file_path: str | Path, sanitize: bool = True) -> Dict[str, Any]:
    """Read .xlsx, .xls, or .csv directly into structured rows + audit log."""
    path = Path(file_path).expanduser().resolve()
    if not path.exists() or not path.is_file():
        return {"success": False, "rows": [], "audit_log": [], "error": f"File not found: {file_path}"}

    ext = path.suffix.casefold()
    rows: List[List[str]] = []

    try:
        if ext == ".csv":
            with open(path, newline="", encoding="utf-8-sig") as f:
                reader = csv.reader(f)
                rows = [[str(c) for c in row] for row in reader if any(str(c).strip() for c in row)]
        elif ext == ".xlsx":
            import openpyxl

            wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
            try:
                ws = wb.active
                for row in ws.iter_rows(values_only=True):
                    cells = [str(c) if c is not None else "" for c in row]
                    if any(c.strip() for c in cells):
                        rows.append(cells)
            finally:
                wb.close()
        elif ext == ".xls":
            import xlrd

            wb = xlrd.open_workbook(str(path))
            ws = wb.sheet_by_index(0)
            for i in range(ws.nrows):
                cells = [str(ws.cell_value(i, j)) for j in range(ws.ncols)]
                if any(c.strip() for c in cells):
                    rows.append(cells)
        else:
            return {
                "success": False,
                "rows": [],
                "audit_log": [],
                "error": f"Unsupported spreadsheet extension: {ext}",
            }
    except Exception as exc:
        return {"success": False, "rows": [], "audit_log": [], "error": str(exc)}

    audit_log: List[Dict[str, Any]] = []
    if sanitize and rows:
        headers = rows[0]
        data_rows = rows[1:] if len(rows) > 1 else []
        if data_rows:
            sanitized_data, audit_log = sanitize_table_and_track_audit(
                data_rows, headers=headers, source_file=path.name
            )
            rows = [headers] + sanitized_data

    return {
        "success": True,
        "rows": rows,
        "audit_log": audit_log,
        "row_count": len(rows),
        "source_file": path.name,
    }
