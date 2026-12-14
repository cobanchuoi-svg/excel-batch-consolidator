"""Command-line entry point for excel-batch-consolidator."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from excel_consolidator.batch_scanner import BatchConsolidator


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="excel-consolidator",
        description="Gộp và chuẩn hóa hàng loạt file Excel/CSV vào 1 workbook.",
    )
    parser.add_argument("folder", nargs="?", help="Thư mục chứa các file .xlsx/.xls/.csv")
    parser.add_argument("-o", "--output", help="Đường dẫn file Excel đầu ra (.xlsx)")
    parser.add_argument("-r", "--recursive", action="store_true", help="Quét cả thư mục con")
    parser.add_argument("--gui", action="store_true", help="Mở giao diện chọn thư mục")
    args = parser.parse_args(argv)

    if args.gui or not args.folder:
        from excel_consolidator.gui import launch_gui
        launch_gui()
        return 0

    consolidator = BatchConsolidator()
    res = consolidator.consolidate_folder(
        folder_path=args.folder,
        output_excel_path=args.output,
        recursive=args.recursive,
    )
    print(res.message)
    if res.output_path:
        print(f"Output: {Path(res.output_path)}")
    if res.errors:
        print(f"Lỗi ({len(res.errors)} file):")
        for err in res.errors:
            print(f"  - {err['file']}: {err['error']}")
    return 0 if res.success else 1


if __name__ == "__main__":
    sys.exit(main())
