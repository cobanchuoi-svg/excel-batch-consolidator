"""Audit log generation and tracking for excel_consolidator."""

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

from excel_consolidator.sanitizer import sanitize_table_matrix


@dataclass
class AuditEntry:
    """Individual cell correction record for auditing."""

    cell: str
    original: str
    repaired: str
    reason: str
    rule_case: str
    source_file: str = ""
    source_sheet: str = "Sheet1"
    source_row: int = 0
    master_row: int = 0

    def to_dict(self) -> Dict[str, Any]:
        return {
            "cell": self.cell,
            "original": self.original,
            "repaired": self.repaired,
            "reason": self.reason,
            "rule_case": self.rule_case,
            "source_file": self.source_file,
            "source_sheet": self.source_sheet,
            "source_row": self.source_row,
            "master_row": self.master_row,
        }


class AuditTracker:
    """Collects and organizes audit records across single and batch operations."""

    def __init__(self) -> None:
        self.entries: List[AuditEntry] = []

    def record(
        self,
        cell: str,
        original: str,
        repaired: str,
        reason: str,
        rule_case: str = "PASS",
        source_file: str = "",
        source_sheet: str = "Sheet1",
        source_row: int = 0,
        master_row: int = 0,
    ) -> AuditEntry:
        entry = AuditEntry(
            cell=cell,
            original=original,
            repaired=repaired,
            reason=reason,
            rule_case=rule_case,
            source_file=source_file,
            source_sheet=source_sheet,
            source_row=source_row,
            master_row=master_row,
        )
        self.entries.append(entry)
        return entry

    def extend_from_dicts(self, dict_list: List[Dict[str, Any]], source_file: str = "") -> None:
        for d in dict_list:
            self.record(
                cell=str(d.get("cell", "")),
                original=str(d.get("original", "")),
                repaired=str(d.get("repaired", "")),
                reason=str(d.get("reason", "")),
                rule_case=str(d.get("rule_case", "")),
                source_file=source_file or str(d.get("source_file", "")),
                source_sheet=str(d.get("source_sheet", "Sheet1")),
                source_row=int(d.get("source_row", 0)),
                master_row=int(d.get("master_row", 0)),
            )

    def to_dict_list(self) -> List[Dict[str, Any]]:
        return [e.to_dict() for e in self.entries]


def sanitize_table_and_track_audit(
    rows: List[List[str]],
    headers: Optional[List[str]] = None,
    source_file: str = "",
) -> Tuple[List[List[str]], List[Dict[str, Any]]]:
    """Sanitize table rows and generate enriched audit logs."""
    raw_audit_log: List[Dict[str, str]] = []
    sanitized_rows = sanitize_table_matrix(rows, headers, audit_log=raw_audit_log)

    enriched_audit: List[Dict[str, Any]] = []
    for item in raw_audit_log:
        enriched_item = dict(item)
        if source_file:
            enriched_item["source_file"] = source_file
        enriched_audit.append(enriched_item)

    return sanitized_rows, enriched_audit
