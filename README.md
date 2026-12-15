# Phần 1 — Từ điển & Phân tích Từ viết tắt Tiếng Việt

Thư mục này chứa thành phần **xử lý ngôn ngữ & từ điển viết tắt/teencode** cho Nhiệm vụ 18 (v2).

## Thành phần
- `abbreviations_vi.py`:
  - Hơn 100 từ viết tắt/teencode chia thành 7 nhóm: `pronoun`, `negation`, `verb_adj`, `connector_particle`, `question`, `internet_slang`, `time_quantity`.
  - Đánh dấu từ đa nghĩa (`ambiguous=True/False`) để hỗ trợ lọc chặt (`strict_unambiguous`).
  - Hàm `analyze_abbreviations()`: phát hiện từ viết tắt theo ranh giới từ Unicode, đếm số lần xuất hiện, phân loại nhóm và tạo bản xem trước chuẩn hóa (`text_normalized_preview`).
  - Hàm `get_dictionary_rows()`: xuất bảng từ điển phục vụ ghi sheet Excel.
- `test_abbreviations.py`: Script kiểm thử độc lập cho module từ điển.

## Cách chạy kiểm thử
```powershell
python test_abbreviations.py
```
