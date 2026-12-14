"""Standalone table sanitizer and Vietnamese text normalizer (zero external AI deps)."""

from __future__ import annotations

import re
from typing import Dict, List, Optional


VIETNAMESE_DICTIONARY: Dict[str, str] = {
    "ha noi": "Hà Nội",
    "hanoi": "Hà Nội",
    "ho chi minh": "Hồ Chí Minh",
    "tphcm": "TP.HCM",
    "tp hcm": "TP.HCM",
    "da nang": "Đà Nẵng",
    "danang": "Đà Nẵng",
    "hai phong": "Hải Phòng",
    "haiphong": "Hải Phòng",
    "can tho": "Cần Thơ",
    "cantho": "Cần Thơ",
    "nha trang": "Nha Trang",
    "nhatrang": "Nha Trang",
    "da lat": "Đà Lạt",
    "dalat": "Đà Lạt",
    "vung tau": "Vũng Tàu",
    "ba ria - vung tau": "Bà Rịa - Vũng Tàu",
    "dong nai": "Đồng Nai",
    "binh duong": "Bình Dương",
    "tien giang": "Tiền Giang",
    "kien giang": "Kiên Giang",
    "an giang": "An Giang",
    "tay ninh": "Tây Ninh",
    "vinh long": "Vĩnh Long",
    "long an": "Long An",
    "dong thap": "Đồng Tháp",
    "ben tre": "Bến Tre",
    "so luong": "Số lượng",
    "don gia": "Đơn giá",
    "thanh tien": "Thành tiền",
    "tong cong": "Tổng cộng",
    "ngay lap": "Ngày lập",
    "so hoa don": "Số hóa đơn",
    "ma so thue": "Mã số thuế",
    "ghi chu": "Ghi chú",
}


def clean_artifacts(text: str) -> str:
    """Clean common noise, bullet artifacts, and distorted separators."""
    t = text.strip().replace("\ufffd", "")
    t = re.sub(r"(\d{2})(\d{2})\*", r"\g<1>:\g<2>", t)
    t = re.sub(r"(\d{1,2}:\d{2})\s*[-—•]+\s*", r"\g<1> - ", t)
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"[\*•_~]+$", "", t).strip()
    return t


def disambiguate_glyphs(text: str, target_type: str = "text") -> str:
    """Disambiguate visually confusing characters based on column data type."""
    t = text.strip()
    if not t:
        return t

    if target_type in ("number", "currency", "time", "date", "phone", "tax_id"):
        res = []
        for ch in t:
            if ch in ("O", "o"):
                res.append("0")
            elif ch in ("I", "l", "|"):
                res.append("1")
            elif ch == "B" and len(t) > 1 and any(c.isdigit() for c in t):
                res.append("8")
            elif ch in ("Z", "z") and len(t) > 1 and any(c.isdigit() for c in t):
                res.append("2")
            else:
                res.append(ch)
        t = "".join(res)
    elif target_type in ("text", "name", "city"):
        t = re.sub(r"(?<=[a-zA-Z])rn(?=[a-zA-Z])", "m", t)
        t = re.sub(r"\bcl", "d", t, flags=re.IGNORECASE)
        t = re.sub(r"(?<=[a-zA-Z])cl(?=[a-zA-Z])", "d", t)
        t = re.sub(r"\bvv", "w", t, flags=re.IGNORECASE)
        t = re.sub(r"(?<=[a-zA-Z])vv(?=[a-zA-Z])", "w", t)

    return t


def normalize_vietnamese_text(text: str) -> str:
    """Restore missing Vietnamese diacritics for common administrative/business terms."""
    cleaned = text.strip()
    lower_norm = re.sub(r"\s+", " ", cleaned.lower())
    if lower_norm in VIETNAMESE_DICTIONARY:
        return VIETNAMESE_DICTIONARY[lower_norm]

    for unaccented, accented in VIETNAMESE_DICTIONARY.items():
        if unaccented in lower_norm and len(unaccented) > 4:
            pattern = re.compile(re.escape(unaccented), re.IGNORECASE)
            cleaned = pattern.sub(accented, cleaned)
            break

    return cleaned


def sanitize_table_matrix(
    rows: List[List[str]],
    headers: Optional[List[str]] = None,
    audit_log: Optional[List[Dict[str, str]]] = None,
) -> List[List[str]]:
    """Sanitize a 2D table matrix and optionally record changes into audit_log."""
    if not rows:
        return rows

    col_types: List[str] = []
    if headers:
        for h in headers:
            h_low = h.lower()
            if any(k in h_low for k in ("time", "dep", "arr", "departure", "arrival", "giờ")):
                col_types.append("time")
            elif any(k in h_low for k in ("fare", "price", "amount", "cost", "giá", "tiền")):
                col_types.append("currency")
            elif any(k in h_low for k in ("city", "tỉnh", "thành", "điểm đến", "name", "tên")):
                col_types.append("city")
            elif any(k in h_low for k in ("date", "ngày")):
                col_types.append("date")
            elif any(k in h_low for k in ("mst", "tax", "mã số thuế")):
                col_types.append("tax_id")
            elif any(k in h_low for k in ("phone", "sđt")):
                col_types.append("phone")
            else:
                col_types.append("text")

    sanitized: List[List[str]] = []
    for r_idx, r in enumerate(rows):
        cleaned_row: List[str] = []
        for c_idx, cell in enumerate(r):
            c_type = col_types[c_idx] if c_idx < len(col_types) else "text"
            val = disambiguate_glyphs(cell, c_type)
            val = clean_artifacts(val)
            if c_type in ("city", "text"):
                val = normalize_vietnamese_text(val)
            cleaned_row.append(val)

            if audit_log is not None and val != cell:
                col_letter = chr(ord("A") + c_idx) if c_idx < 26 else f"C{c_idx + 1}"
                coord = f"{col_letter}{r_idx + 1}"
                reasons = []
                if cell.strip() != val.strip():
                    if any(ch in cell for ch in ("O", "l", "I", "B", "Z")) and c_type in ("number", "currency", "time"):
                        reasons.append("Sửa ký tự chữ thành số (Glyph)")
                    if any(ch in cell for ch in ("*", "•", "—", "\ufffd")):
                        reasons.append("Làm sạch ký tự rác/dấu bullet")
                    if c_type in ("city", "text") and val != cell:
                        reasons.append("Bù dấu tiếng Việt chuẩn")
                reason_str = " & ".join(reasons) or "Chuẩn hóa định dạng"
                audit_log.append({
                    "cell": coord,
                    "original": cell,
                    "repaired": val,
                    "reason": reason_str,
                    "rule_case": f"Type: {c_type.upper()}",
                })

        sanitized.append(cleaned_row)

    return sanitized
