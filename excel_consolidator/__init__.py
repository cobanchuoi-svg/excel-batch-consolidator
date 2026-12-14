"""Standalone Excel/CSV batch consolidation and schema normalization toolkit."""

from excel_consolidator.audit import AuditEntry, AuditTracker, sanitize_table_and_track_audit
from excel_consolidator.batch_scanner import BatchConsolidator
from excel_consolidator.contracts import BatchScanResult
from excel_consolidator.excel import generate_csv_from_ocr, generate_excel_from_fields, generate_excel_from_ocr
from excel_consolidator.headers import CANONICAL_HEADER_MAP, align_row_to_master, resolve_canonical_header
from excel_consolidator.reader import SUPPORTED_SPREADSHEET_EXTS, read_spreadsheet
from excel_consolidator.sanitizer import sanitize_table_matrix

__all__ = [
    "AuditEntry",
    "AuditTracker",
    "BatchConsolidator",
    "BatchScanResult",
    "CANONICAL_HEADER_MAP",
    "SUPPORTED_SPREADSHEET_EXTS",
    "align_row_to_master",
    "generate_csv_from_ocr",
    "generate_excel_from_fields",
    "generate_excel_from_ocr",
    "read_spreadsheet",
    "resolve_canonical_header",
    "sanitize_table_and_track_audit",
    "sanitize_table_matrix",
]
