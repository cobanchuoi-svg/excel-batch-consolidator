"""Batch folder scanner for consolidating multiple Excel/CSV files into one workbook."""

from __future__ import annotations

import datetime
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

from excel_consolidator.audit import AuditTracker
from excel_consolidator.contracts import BatchScanResult
from excel_consolidator.excel import generate_excel_from_ocr
from excel_consolidator.headers import align_row_to_master
from excel_consolidator.reader import SUPPORTED_SPREADSHEET_EXTS, read_spreadsheet


class BatchConsolidator:
    """Consolidate all .xlsx/.xls/.csv files in a folder into a normalized Excel report."""

    def __init__(self, read_fn: Optional[Callable[[str], Dict[str, Any]]] = None):
        self.read_fn = read_fn or read_spreadsheet

    def consolidate_folder(
        self,
        folder_path: str | Path,
        output_excel_path: Optional[str | Path] = None,
        recursive: bool = False,
    ) -> BatchScanResult:
        """Scan all supported spreadsheets in folder_path and write a consolidated workbook."""
        f_path = Path(folder_path).expanduser().resolve()
        if not f_path.exists() or not f_path.is_dir():
            return BatchScanResult(
                success=False,
                files_scanned=0,
                total_rows=0,
                output_path="",
                audit_count=0,
                message=f"Folder not found: {folder_path}",
                total_files=0,
                failed_files=0,
            )

        iterator = f_path.rglob("*") if recursive else f_path.iterdir()
        files = sorted(
            p
            for p in iterator
            if p.is_file()
            and p.suffix.casefold() in SUPPORTED_SPREADSHEET_EXTS
            and not p.name.startswith("~$")
        )
        if not files:
            return BatchScanResult(
                success=False,
                files_scanned=0,
                total_rows=0,
                output_path="",
                audit_count=0,
                message=f"No supported Excel/CSV files found in {folder_path}",
                total_files=0,
                failed_files=0,
            )

        aggregated_rows: List[List[str]] = []
        audit_tracker = AuditTracker()
        errors: List[Dict[str, str]] = []
        scanned_count = 0
        common_header: Optional[List[str]] = None

        for doc_file in files:
            try:
                res = self.read_fn(str(doc_file))
                if res.get("success"):
                    scanned_count += 1
                    rows = res.get("rows", [])
                    if rows:
                        file_header = rows[0]
                        if common_header is None:
                            common_header = file_header
                            aggregated_rows.append(common_header)
                            raw_data_rows = rows[1:]
                        else:
                            raw_data_rows = rows[1:] if file_header == common_header else rows[1:]

                        for r in raw_data_rows:
                            aligned = align_row_to_master(r, file_header, common_header)
                            aggregated_rows.append(aligned)

                    audit = res.get("audit_log", [])
                    audit_tracker.extend_from_dicts(audit, source_file=doc_file.name)
                else:
                    errors.append({"file": doc_file.name, "error": str(res.get("error", "Read failed"))})
            except Exception as exc:
                errors.append({"file": doc_file.name, "error": str(exc)})

        if not output_excel_path:
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            export_dir = Path.home() / "Downloads" / "Excel_Consolidator_Exports"
            export_dir.mkdir(parents=True, exist_ok=True)
            out_path = str(export_dir / f"Consolidated_{stamp}.xlsx")
        else:
            out_path = str(Path(output_excel_path).expanduser().resolve())
            Path(out_path).parent.mkdir(parents=True, exist_ok=True)

        aggregated_audit_list = audit_tracker.to_dict_list()
        payload = {
            "rows": aggregated_rows,
            "audit_log": aggregated_audit_list,
            "full_text": "\n".join("\t".join(r) for r in aggregated_rows),
        }
        generate_excel_from_ocr(payload, out_path, sheet_name="Master_Data")

        return BatchScanResult(
            success=scanned_count > 0,
            files_scanned=scanned_count,
            total_rows=len(aggregated_rows),
            output_path=out_path,
            audit_count=len(aggregated_audit_list),
            message=(
                f"Đã gộp {scanned_count}/{len(files)} file ({len(aggregated_rows)} hàng) "
                f"vào {Path(out_path).name}."
            ),
            total_files=len(files),
            failed_files=len(errors),
            errors=errors,
        )
