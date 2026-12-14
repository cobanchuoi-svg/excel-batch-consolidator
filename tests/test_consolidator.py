"""Tests for standalone excel_consolidator package."""

import csv
from pathlib import Path

import openpyxl

from excel_consolidator import (
    BatchConsolidator,
    align_row_to_master,
    read_spreadsheet,
    resolve_canonical_header,
)


def _write_xlsx(path: Path, rows: list[list[object]]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    for r in rows:
        ws.append(r)
    wb.save(str(path))
    wb.close()


def test_resolve_canonical_header_synonyms():
    assert resolve_canonical_header("So HD") == resolve_canonical_header("Invoice No")
    assert resolve_canonical_header("SL") == resolve_canonical_header("Quantity")


def test_align_row_to_master_maps_reordered_columns():
    master = ["Invoice No", "Quantity", "Total"]
    file_hdr = ["Qty", "Invoice #", "Thành tiền"]
    row = ["5", "INV-001", "500000"]
    aligned = align_row_to_master(row, file_hdr, master)
    assert aligned == ["INV-001", "5", "500000"]


def test_read_spreadsheet_xlsx_and_csv(tmp_path: Path):
    xlsx_path = tmp_path / "sample.xlsx"
    _write_xlsx(xlsx_path, [["Khách hàng", "Số lượng", "Thành tiền"], ["ha noi", 2, 100000]])

    res_xlsx = read_spreadsheet(xlsx_path)
    assert res_xlsx["success"] is True
    assert res_xlsx["rows"][0] == ["Khách hàng", "Số lượng", "Thành tiền"]
    assert res_xlsx["rows"][1][0] == "Hà Nội"
    assert len(res_xlsx["audit_log"]) == 1

    csv_path = tmp_path / "sample.csv"
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["Item", "Qty"])
        writer.writerow(["Thép hộp", "10"])

    res_csv = read_spreadsheet(csv_path)
    assert res_csv["success"] is True
    assert res_csv["rows"] == [["Item", "Qty"], ["Thép hộp", "10"]]


def test_batch_consolidator_merges_folder(tmp_path: Path):
    _write_xlsx(
        tmp_path / "a.xlsx",
        [["Invoice No", "Qty", "Customer"], ["INV-1", "2", "ha noi"]],
    )
    _write_xlsx(
        tmp_path / "b.xlsx",
        [["Khách hàng", "So HD", "SL"], ["da nang", "INV-2", "4"]],
    )
    out_file = tmp_path / "out" / "merged.xlsx"

    consolidator = BatchConsolidator()
    result = consolidator.consolidate_folder(tmp_path, output_excel_path=out_file)

    assert result.success is True
    assert result.files_scanned == 2
    assert result.failed_files == 0
    assert result.total_rows == 3
    assert out_file.exists()

    wb = openpyxl.load_workbook(str(out_file), read_only=True)
    try:
        assert "Master_Data" in wb.sheetnames
        assert "Sheet2" in wb.sheetnames
        ws = wb["Master_Data"]
        values = [list(r) for r in ws.iter_rows(values_only=True)]
        # Header + 2 data rows
        assert len(values) >= 3
    finally:
        wb.close()
