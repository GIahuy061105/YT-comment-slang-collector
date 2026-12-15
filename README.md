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

## Phần 2 — Collector YouTube NV18 V2

Nguyễn Phạm Gia Huy xây dựng từ điển, bộ phân tích và ví dụ kiểm thử ở Phần 1. Collector dùng trực tiếp bộ phân tích này.

`collect_youtube_slang_v2.py` dùng YouTube Data API v3 để tìm video, lấy bình luận cấp đầu và phản hồi, rồi gọi `analyze_abbreviations()` trên nội dung gốc. CSV, JSONL và sheet `comments` có 53 trường về bình luận, tác giả, từ viết tắt, video, kênh và truy vấn. Workbook còn có `abbreviation_stats` (số bình luận theo từ), `yearly_summary` (theo năm bình luận) và `collection_notes`.

Collector có 24 truy vấn về game, Gen Z, vlog, nhạc và các chủ đề Việt Nam. Nó tìm theo năm đăng video và lọc riêng giờ đăng bình luận. Kỳ cố định bắt đầu lúc 00:00 ngày 15/12/2021 và kết thúc trước 00:00 ngày 16/12/2026, giờ Việt Nam. `--max-pages-per-slice` và `--max-comment-pages` giới hạn số trang. `--max-videos` có thể kết thúc tìm kiếm trước khi đi hết truy vấn. Mẫu thu được phụ thuộc thứ tự truy vấn, tiêu chí xếp hạng và giới hạn trang. Bộ lọc từ điển có thể khớp từ đa nghĩa hoặc chuỗi bên trong URL và tên tài khoản. Độ phủ tiếng Việt và độ chính xác ngữ cảnh cần được đánh giá riêng.

### Cài đặt và kiểm thử offline

```powershell
python -m pip install -r requirements.txt
python -B test_abbreviations.py
python -B -m unittest discover -v
python -B collect_youtube_slang_v2.py --dry-run
```

### Thu thập

Thiết lập `YOUTUBE_API_KEY` trong môi trường hoặc tệp `.env` cùng thư mục với collector. Ví dụ PowerShell:

```powershell
$env:YOUTUBE_API_KEY = "YOUR_API_KEY_HERE"
python collect_youtube_slang_v2.py --max-videos 250 --max-comment-pages 5
```

- Collector khử trùng lặp theo `video_id` và `comment_id` trong chính lần thu thập V2.
- `--strict-unambiguous` lọc ở cấp token theo cờ của từ điển. Một bình luận được giữ khi còn ít nhất một token không đa nghĩa.
- `--order` nhận `viewCount`, `relevance`, `date` hoặc `rating`.
- `--resume` đọc checkpoint trong `output/` với cùng thiết lập tìm kiếm và giới hạn. Collector tiếp tục từ truy vấn và lát cắt chưa hoàn tất, tải lại video chưa hoàn tất và ghi checkpoint trước khi làm giàu metadata. Checkpoint cũ giữ lại các dòng đã có và thu thập lại các video được tìm thấy. Dùng một tiến trình cho mỗi thư mục `output/`.
- Kết quả, checkpoint và log lưu cục bộ trong `output/`. Khi dùng Excel, mở XLSX hoặc nhập CSV với các cột văn bản được đặt kiểu Text để tránh diễn giải tiền tố thành công thức. CSV và JSONL giữ nguyên văn bản nguồn.
- Dataset có thể chứa định danh tác giả và văn bản nguyên gốc. Khi được phép bàn giao, dùng kênh riêng có giới hạn người nhận và gửi kèm SHA-256 để đối chiếu. Repository dùng dữ liệu giả lập cho kiểm thử.

### Nghiệm thu NV18b V2

Lần chạy ngày 15/12/2026 với `--max-videos 5 --max-comment-pages 2` thu được 1.264 bình luận duy nhất trước bộ lọc và xuất 500 bình luận khớp từ điển (39,56%). CSV, JSONL và sheet `comments` của lần chạy có 53 trường. Kết quả này và số liệu của dataset chính 19.443 bình luận được trình bày riêng trong [báo cáo nghiệm thu](NV18-V2-FINAL-REPORT.md).
