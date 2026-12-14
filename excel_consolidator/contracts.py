"""Data contracts for the document_engine subsystem."""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class BatchScanResult:
    """Standardized result returned by BatchScanner."""

    success: bool
    files_scanned: int
    total_rows: int
    output_path: str
    audit_count: int
    message: str
    total_files: int = 0
    failed_files: int = 0
    errors: List[Dict[str, str]] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to legacy dictionary structure expected by existing callers."""
        return {
            "success": self.success,
            "files_scanned": self.files_scanned,
            "total_rows": self.total_rows,
            "output_path": self.output_path,
            "audit_count": self.audit_count,
            "message": self.message,
        }
