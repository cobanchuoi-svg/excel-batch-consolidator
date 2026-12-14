"""Canonical Header Normalization and Table Alignment for document_engine."""

import re
from typing import Any, Dict, List, Optional, Tuple


# Pre-defined synonym dictionary for common invoice, receipt, and logistics documents
CANONICAL_HEADER_MAP: Dict[str, Dict[str, Any]] = {
    "invoice_number": {
        "canonical": "Số Hóa Đơn / Invoice No",
        "patterns": [
            r"invoice\s*(no|number|#)?",
            r"số\s*h(óa|oa)\s*đơn",
            r"so\s*hd",
            r"hđ\s*số",
            r"inv\s*#",
            r"số\s*chứng\s*từ",
        ],
    },
    "invoice_date": {
        "canonical": "Ngày / Date",
        "patterns": [
            r"invoice\s*date",
            r"ngày\s*h(óa|oa)\s*đơn",
            r"ngày\s*lập",
            r"bill\s*date",
            r"date",
            r"ngày",
        ],
    },
    "customer_name": {
        "canonical": "Khách Hàng / Customer",
        "patterns": [
            r"customer(\s*name)?",
            r"khách\s*hàng",
            r"tên\s*đơn\s*vị",
            r"buyer",
            r"người\s*mua",
        ],
    },
    "tax_id": {
        "canonical": "Mã Số Thuế / Tax Code",
        "patterns": [
            r"tax\s*(code|id|no)",
            r"mã\s*số\s*thuế",
            r"mst",
        ],
    },
    "description": {
        "canonical": "Mô Tả / Description",
        "patterns": [
            r"description",
            r"mô\s*tả",
            r"nội\s*dung",
            r"hàng\s*hóa",
            r"diễn\s*giải",
            r"item",
            r"tên\s*hàng",
        ],
    },
    "quantity": {
        "canonical": "Số Lượng / Qty",
        "patterns": [
            r"quantity",
            r"qty",
            r"số\s*lượng",
            r"sl",
        ],
    },
    "unit_price": {
        "canonical": "Đơn Giá / Unit Price",
        "patterns": [
            r"unit\s*price",
            r"đơn\s*giá",
            r"price",
            r"giá",
        ],
    },
    "total_amount": {
        "canonical": "Tổng Tiền / Total Amount",
        "patterns": [
            r"total(\s*amount)?",
            r"tổng\s*tiền",
            r"thành\s*tiền",
            r"tổng\s*thanh\s*toán",
            r"grand\s*total",
        ],
    },
}


def resolve_canonical_header(header_text: str) -> str:
    """Resolve a raw column header to its canonical form if a synonym matches.

    If no pattern matches, returns the cleaned original header text unchanged.
    """
    raw = header_text.strip()
    norm = raw.lower()

    for key, spec in CANONICAL_HEADER_MAP.items():
        for pat in spec["patterns"]:
            if re.fullmatch(pat, norm) or re.search(pat, norm):
                return spec["canonical"]

    return raw


def align_row_to_master(
    row: List[str],
    source_headers: List[str],
    master_headers: List[str],
) -> List[str]:
    """Align a data row from a source schema to the master column layout."""
    if not source_headers or not master_headers or source_headers == master_headers:
        return row

    source_norm = [resolve_canonical_header(h) for h in source_headers]
    master_norm = [resolve_canonical_header(h) for h in master_headers]

    aligned_row: List[str] = [""] * len(master_headers)
    for src_idx, cell_val in enumerate(row):
        if src_idx < len(source_norm):
            src_col = source_norm[src_idx]
            if src_col in master_norm:
                target_idx = master_norm.index(src_col)
                aligned_row[target_idx] = cell_val

    return aligned_row
