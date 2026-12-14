# Excel Batch Consolidator

Công cụ **siêu nhẹ, chạy offline 100%** để đọc, chuẩn hóa tên cột, làm sạch dữ liệu và gộp hàng loạt file `.xlsx`, `.xls`, `.csv` thành một file Excel tổng hợp kèm Audit Log.

Tách ra từ lõi `document_engine` của [autonomous-desktop-agent](https://github.com/cobanchuoi-svg/autonomous-desktop-agent) — không cần OCR, không cần LLM, không cần mở phần mềm Excel.

## Tính năng chính

- **Đọc trực tiếp nhị phân:** Hỗ trợ `.xlsx` (`openpyxl`), `.xls` (`xlrd`), `.csv` (`csv`).
- **Chuẩn hóa cột tự động (Canonical Header Mapping):** Tự khớp các cột đồng nghĩa (ví dụ `Số HĐ`, `Invoice No`, `inv #` hay `Số lượng`, `SL`, `Qty`) về cùng một cấu trúc bảng.
- **Làm sạch & Audit Log:** Chuẩn hóa dữ liệu tiếng Việt, sửa lỗi ký tự phổ biến và ghi nhận toàn bộ thay đổi ra sheet `Sheet2`.
- **Chạy qua CLI hoặc giao diện Tkinter có sẵn:** Không cần cài thêm thư viện UI nặng.

## Cài đặt

```bash
pip install -r requirements.txt
```

## Sử dụng

### 1. Mở giao diện chọn thư mục (GUI)
```bash
python -m excel_consolidator --gui
```

### 2. Chạy dòng lệnh (CLI)
```bash
python -m excel_consolidator "C:\duong\dan\thu_muc_excel" -o "output.xlsx"
```

Thêm `-r` nếu muốn quét cả thư mục con.

## Chạy test

```bash
pytest
```
