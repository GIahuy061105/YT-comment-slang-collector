# Báo cáo nghiệm thu NV18b V2 — Thu thập bình luận YouTube có từ viết tắt

**Ngày nghiệm thu:** 15/12/2026, giờ Việt Nam (UTC+7)  
**Repository:** [YT-comment-slang-collector](https://github.com/GIahuy061105/YT-comment-slang-collector)  
**Nhánh mã nguồn nghiệm thu:** `feat/collector`, commit `5594ec3e8c42b35b0a5ea1b9d15d4ebaf188355a`

## 1. Mục tiêu và kết luận

NV18b V2 xây dựng một chương trình dòng lệnh thu thập bình luận YouTube theo chủ đề và thời gian, nhận diện các mục viết tắt, teencode và từ lóng theo từ điển tiếng Việt, rồi xuất dữ liệu phục vụ phân tích. Một lần chạy lưu được bình luận cấp đầu, phản hồi, đặc trưng ngôn ngữ và metadata video/kênh.

**PASS về chức năng collector và đầu ra nghiệm thu.** Lần chạy thủ công tìm 5 video, có 1.264 bình luận duy nhất trước bộ lọc và xuất đúng 500 bình luận khớp từ điển (39,56%). Ba định dạng khớp cả 500 dòng và 53 trường. Bảy kiểm thử offline đều đạt.

**Chất lượng dữ liệu nguồn còn ngoại lệ.** Tập nghiệm thu có 12 bình luận với thời điểm cập nhật sớm hơn thời điểm đăng. Dataset chính có thêm các bất thường thời gian và hai lỗi định dạng lịch sử. Các tệp được giữ nguyên để bảo toàn bằng chứng; bản xuất của lần nghiệm thu đã dùng JSON hợp lệ và XLSX có kiểu ô an toàn.

## 2. Bằng chứng nghiệm thu và cách kiểm tra

| Hạng mục | Kết quả | Căn cứ |
|---|---|---|
| Dry-run ngày 15/12/2026 | **PASS** | Người thực hiện báo PASS. Log có bản ghi dry-run lúc 19:16:22,806 trước lần live. |
| Live với `--max-videos 5 --max-comment-pages 2` | **PASS** | Tham số theo thông tin chạy thủ công. Log thể hiện tìm và xử lý đủ 5 video. |
| Thời lượng live | **10,191 giây** | Từ bắt đầu tìm lúc 19:16:30,569 đến khi log ghi xuất xong lúc 19:16:40,760. Mốc này phù hợp số đo thủ công khoảng 10,2 giây. |
| Khử trùng lặp và lọc từ điển | **PASS** | Checkpoint có 1.265 dòng thô. Sau khi gộp 1 dòng trùng ID còn 1.264 ID. Chạy lại bộ phân tích trên chúng cho đúng 500 ID đã xuất. |
| Xuất CSV, JSONL, XLSX | **PASS** | Kiểm tra trực tiếp các tệp nghiệm thu. Mỗi định dạng có 500 dòng, 53 trường theo cùng thứ tự. |
| Mở workbook bằng Google Sheets | **PASS theo kiểm tra thủ công** | Người thực hiện đã mở và kiểm tra cả 4 sheet. Audit offline kiểm tra độc lập cấu trúc và số liệu workbook bằng openpyxl. |
| Kiểm thử offline | **PASS** | Demo từ điển, 7/7 test tự động và dry-run cô lập với HTTP bị chặn. |

Phép đối chiếu đọc CSV bằng trình phân tích có hỗ trợ trường nhiều dòng, đọc JSONL theo từng bản ghi và đọc XLSX ở chế độ quan sát kiểu ô, không tính công thức. So sánh toàn bộ bản ghi theo đúng thứ tự, quy đổi biểu diễn ô trống và cho phép sai số biểu diễn số thực của XLSX. Thống kê từ điển, số bình luận theo năm, số video theo năm, trung bình lượt thích và mật độ slang được tính lại từ dữ liệu. Mọi bước kiểm chứng sau lần nghiệm thu chạy offline.

## 3. Hai bộ dữ liệu và phạm vi sử dụng

**Dataset chính** là snapshot 19.443 bình luận tại `../output/` tính từ thư mục `integration/`. **Dataset nghiệm thu** là ba tệp trong `integration/output/` của lần chạy 5 video ngày 15/12/2026. Hai bộ có cùng tên tệp và cùng cấu trúc 53 trường. Báo cáo dùng thư mục, số dòng và checksum để nhận diện từng bộ.

| Chỉ tiêu | Dataset chính | Dataset nghiệm thu |
|---|---:|---:|
| Dòng trong mỗi tệp CSV, JSONL và sheet `comments` | 19.443 | 500 |
| ID bình luận duy nhất sau lọc | 19.443 | 500 |
| Dòng trùng `comment_id` trong đầu ra | 0 | 0 |
| Bình luận cấp đầu | 13.730 | 279 |
| Phản hồi | 5.713 | 221 |
| Video xuất hiện trong đầu ra | 243 | 5 |
| Kênh đăng video riêng biệt | 86 | 4 |
| Kênh tác giả bình luận riêng biệt | 15.934 | 457 |
| Văn bản nguyên gốc riêng biệt | 19.164 | 500 |
| Dòng lặp văn bản sau lần xuất hiện đầu tiên | 279, thuộc 110 nhóm | 0 |
| Trường dữ liệu | 53 | 53 |
| Truy vấn có mặt trong đầu ra | 2 | 1 |
| Lượt khớp từ điển, kể cả lặp trong cùng bình luận | 32.655 | 851 |
| Mục từ điển phân biệt xuất hiện | 109 | 59 |
| Cặp bình luận–mục từ điển phân biệt | 29.226 | 767 |
| Đơn vị văn bản tách bằng khoảng trắng | 306.344 | 9.066 |
| Bình luận có ít nhất một mục đa nghĩa | 9.506 | 299 |
| Bình luận còn ít nhất một khớp nếu áp dụng strict trên tập đã xuất | 13.483 | 314 |
| Bình luận có cờ URL / mention | 25 / 2.216 | 0 / 67 |
| ID bình luận cha không có dòng tương ứng trong tập sau lọc | 1.602 | 56 |

Tất cả dòng đầu ra của mỗi bộ đều có khớp từ điển vì đó là điều kiện xuất. **39,56%** dùng mẫu số 1.264 bình luận duy nhất trước lọc của lần nghiệm thu. Workbook dataset chính ghi 250 video từng được phát hiện và 63.700 bình luận trước bước lọc từ điển theo cách ghi lịch sử của collector. Ba tệp chính chỉ chứa kết quả sau lọc, nên 63.700 là số ghi trong workbook, chưa được tái đếm từ dữ liệu thô. Cả hai workbook ghi chế độ strict tắt. Trong hai tập đã xuất, có 0 ID bình luận và 0 ID video trùng nhau, cùng có 1 kênh đăng video.

### 3.1. Top 20 theo lượt xuất hiện

Sắp theo số lượt giảm dần, rồi theo tên mục khi bằng lượt. Cột bình luận đếm mỗi mục một lần trong từng bình luận và dùng để đối chiếu sheet `abbreviation_stats`.

| Hạng | Mục chính | Lượt | Bình luận | Mục nghiệm thu | Lượt | Bình luận |
|---:|---|---:|---:|---|---:|---:|
| 1 | ko | 6.151 | 5.313 | ko | 147 | 131 |
| 2 | đc | 2.825 | 2.538 | r | 122 | 102 |
| 3 | r | 2.161 | 2.042 | k | 102 | 86 |
| 4 | t | 1.868 | 1.428 | đc | 49 | 47 |
| 5 | k | 1.746 | 1.543 | m | 42 | 33 |
| 6 | tui | 1.351 | 1.191 | vl | 29 | 28 |
| 7 | v | 1.351 | 1.301 | vs | 28 | 26 |
| 8 | j | 1.192 | 1.148 | dc | 27 | 24 |
| 9 | vs | 1.018 | 946 | t | 24 | 23 |
| 10 | ad | 976 | 886 | v | 23 | 20 |
| 11 | m | 879 | 635 | ad | 22 | 21 |
| 12 | bt | 814 | 757 | j | 21 | 21 |
| 13 | cx | 795 | 710 | ng | 19 | 19 |
| 14 | dc | 710 | 648 | ae | 18 | 18 |
| 15 | ng | 678 | 462 | h | 14 | 14 |
| 16 | ae | 647 | 607 | mn | 10 | 10 |
| 17 | bn | 604 | 540 | tui | 10 | 10 |
| 18 | h | 497 | 484 | cx | 9 | 7 |
| 19 | sp | 455 | 402 | vcl | 9 | 9 |
| 20 | vl | 378 | 368 | b | 8 | 8 |

## 4. Phạm vi thời gian và bất thường

Biên lọc bình luận theo mã là từ **15/12/2021 00:00:00** đến trước **16/12/2026 00:00:00**, UTC+7. Lát cắt tìm kiếm dựa trên lúc đăng **video**. Năm trong sheet tổng hợp dựa trên lúc đăng **bình luận**. Một video thuộc lát cắt 2021–2022 có thể nhận bình luận ở các năm sau.

| Mốc thực tế, UTC+7 | Đầu khoảng | Cuối khoảng |
|---|---|---|
| Giờ đăng bình luận dataset chính | 17/12/2021 13:15:51 | 15/12/2026 15:35:05 |
| Giờ đăng bình luận nghiệm thu sau lọc | 02/04/2022 20:19:56 | 17/11/2026 19:26:38 |
| Giờ đăng bình luận nghiệm thu trước lọc, 1.264 ID | 02/04/2022 20:10:01 | 17/11/2026 19:26:38 |
| Giờ đăng video trong dataset chính | 17/12/2021 13:03:43 | 10/12/2026 00:42:30 |
| Giờ đăng video trong dataset nghiệm thu | 02/04/2022 20:08:17 | 06/12/2022 00:03:19 |

| Năm đăng bình luận theo UTC+7 | Dataset chính | Dataset nghiệm thu |
|---|---:|---:|
| 2021 | 22 | 0 |
| 2022 | 2.773 | 149 |
| 2023 | 3.125 | 184 |
| 2024 | 3.298 | 93 |
| 2025 | 6.298 | 8 |
| 2026 | 3.927 | 66 |

| Kiểm tra | Dataset chính | Dataset nghiệm thu |
|---|---:|---:|
| Bình luận xuất nằm ngoài cửa sổ lọc | 0 | 0 |
| Sai quy đổi UTC/UTC+7 hoặc sai năm/tháng lưu | 0 | 0 |
| Video ngoài lát cắt ghi trong dòng | 0 | 0 |
| Giờ cập nhật sớm hơn giờ đăng bình luận | 91 | 12 |
| Giờ đăng bình luận sớm hơn mốc đăng video trong metadata | 110 bình luận trên 24 video | 0 |
| Số bình luận có ít nhất một bất thường thứ tự thời gian | 201 | 12 |

Các bất thường được xác định bằng cách so sánh thời điểm sau quy đổi múi giờ. Dữ liệu hiện có chưa xác nhận nguyên nhân của các mốc lệch. Giữ nguyên timestamp nguồn để có thể kiểm tra lại; khi báo cáo về thứ tự sự kiện, đánh dấu nhóm ngoại lệ riêng.

## 5. Cấu trúc đầu ra và chất lượng dữ liệu

| Sheet XLSX | Nội dung | Số dòng dataset chính / nghiệm thu, chưa tính tiêu đề |
|---|---|---:|
| `comments` | Bản ghi chi tiết, cùng schema với CSV và JSONL | 19.443 / 500 |
| `abbreviation_stats` | Từ điển, nghĩa, nhóm, cờ đa nghĩa và số bình luận khớp từng mục | 121 / 121 |
| `yearly_summary` | Số bình luận, số video khác nhau, trung bình lượt thích và mật độ slang theo năm | 6 / 5 |
| `collection_notes` | Tham số và số liệu tổng hợp lần thu thập, theo phiên bản đầu ra | 12 / 10 |

Đối chiếu nội dung theo dòng cho kết quả **0 dòng lệch** giữa JSONL và CSV, **0 dòng lệch** giữa JSONL và XLSX ở mỗi bộ sau khi quy đổi kiểu. Không phát hiện chênh lệch số liệu với `abbreviation_stats` và `yearly_summary`. Kiểm tra kiểu dữ liệu cho thấy các khác biệt sau:

- Dataset chính có 309 giá trị `NaN` ngoài chuẩn JSON trong `video_like_count`. CSV và XLSX để trống ở các dòng đó. XLSX chính lưu 48 ô ở dạng công thức, thuộc 16 bình luận và nằm trong ba cột văn bản. Giá trị công thức lưu trong tệp bằng chuỗi tương ứng trong CSV/JSONL, còn kiểu ô không phù hợp để mở như văn bản thuần.
- JSONL nghiệm thu đọc được bằng cú pháp JSON chuẩn. Workbook nghiệm thu có 0 ô công thức và 0 ô kiểu lỗi. Đầu ra live không có dòng kích hoạt trường hợp giá trị số thiếu hay nội dung bắt đầu bằng dấu công thức. Hai nhánh xử lý này được kiểm bằng fixture offline: giá trị số thiếu thành `null` và chuỗi giống công thức được lưu dạng văn bản.
- Ở dataset chính, các trường còn trống gồm `parent_comment_id` (13.730 dòng cấp đầu), `moderation_status` (19.443), `video_tags` (6.112), `channel_country` (5.186) và `video_description_snippet` (4.009). Ở tập nghiệm thu, chỉ `parent_comment_id` (279 dòng cấp đầu) và `moderation_status` (500) để trống. Phản hồi đứng riêng trong tập xuất khi dòng cha không khớp từ điển hoặc vắng khỏi phạm vi thu thập.
- Dataset chính có 80 lượt khớp nằm trong URL hoặc mention ở 65 bình luận và 5 dòng có mật độ lớn hơn 1. Mật độ đo lượt khớp regex trên số đơn vị tách bằng khoảng trắng, nên nhiều khớp có thể thuộc cùng một đơn vị. Tập nghiệm thu có 0 lượt khớp trong URL hoặc mention và 0 dòng mật độ lớn hơn 1.

### 5.1. Danh mục 53 trường

| Nhóm | Trường |
|---|---|
| Bình luận và đặc trưng văn bản (20) | `comment_id`, `parent_comment_id`, `is_reply`, `thread_total_reply_count`, `text_original`, `text_display`, `text_normalized_preview`, `char_length`, `word_count`, `has_emoji`, `emoji_count`, `has_url`, `has_mention`, `like_count`, `comment_published_at_utc`, `comment_published_at_vn`, `comment_updated_at_utc`, `comment_year`, `comment_month`, `moderation_status` |
| Tác giả (4) | `author_name`, `author_channel_id`, `author_channel_url`, `author_is_channel_owner` |
| Phân tích từ viết tắt (8) | `abbreviations_found`, `abbreviation_occurrences`, `abbreviation_unique_count`, `abbreviation_categories`, `abbreviation_meanings`, `has_ambiguous_abbreviation`, `unambiguous_abbreviation_count`, `slang_density` |
| Video (14) | `video_id`, `video_url`, `video_title`, `video_description_snippet`, `video_published_at_utc`, `video_published_at_vn`, `video_duration_iso`, `video_duration_seconds`, `video_category_id`, `video_tags`, `video_default_language`, `video_view_count`, `video_like_count`, `video_comment_count` |
| Kênh đăng video (5) | `channel_id`, `channel_title`, `channel_country`, `channel_subscriber_count`, `channel_video_count` |
| Nguồn khám phá (2) | `search_query`, `search_year_bucket` |

## 6. Kiến trúc, công nghệ và thuật toán

```mermaid
flowchart TD
    A["CLI: cấu hình và giới hạn lấy mẫu"] --> B["Tìm video theo truy vấn và lát cắt năm"]
    B --> C["Tải thread và phản hồi theo trang"]
    C --> D["Lọc giờ đăng và khử ID trùng"]
    B --> G["Checkpoint: tiến độ tìm video"]
    C --> G
    G -. "resume" .-> B
    G -. "resume" .-> C
    D --> E["Regex từ điển và đặc trưng văn bản"]
    E --> F["Bổ sung metadata video và kênh"]
    F --> H["Xuất CSV, JSONL và XLSX"]
```

1. **Tìm video.** CLI dùng 24 truy vấn cấu hình, 5 lát cắt thời gian đăng video và giới hạn trang/video. `search.list` được phân trang bằng `nextPageToken`. Collector kiểm lại mốc đăng theo biên nửa mở và giữ lần phát hiện đầu tiên cho mỗi `video_id`. Lần nghiệm thu đạt trần 5 video ở truy vấn và lát cắt đầu tiên.
2. **Thu thập comment.** `commentThreads.list` lấy bình luận cấp đầu theo thời gian cùng phản hồi nhúng. Khi còn phản hồi chưa được nhúng, `comments.list` truy xuất theo `parentId` và tiếp tục qua các trang. Collector loại phản hồi nhúng trùng, lọc giờ đăng của từng dòng, sau đó khử trùng theo `comment_id` trước khi phân tích.
3. **Nhận diện viết tắt.** `abbreviations_vi.py` có 129 mục khai báo, loại 8 mục dễ nhiễu và sử dụng 121 mục thuộc 7 nhóm: `pronoun`, `negation`, `verb_adj`, `connector_particle`, `question`, `internet_slang`, `time_quantity`. Regex ưu tiên cụm dài, khớp tại ranh giới từ Unicode và không phân biệt hoa thường. Analyzer đếm tổng lượt và số mục phân biệt, trả nhóm/nghĩa và chuẩn hóa các mục rõ nghĩa trong preview. Chế độ strict loại khớp đa nghĩa ở cấp token.
4. **Làm giàu và xuất.** Truy xuất `videos.list` và `channels.list` theo lô tối đa 50 ID, kết hợp metadata với kết quả phân tích và sắp theo giờ đăng comment. CSV dùng UTF-8-SIG, JSONL dùng UTF-8 và XLSX có bốn sheet. Collector ghi ba tệp ra thư mục tạm trước khi thay từng tệp đích.
5. **Retry và checkpoint.** `requests.Session` dùng lại kết nối. Collector thử lại lỗi kết nối, giới hạn tốc độ và lỗi máy chủ phù hợp với chờ lũy thừa. Khi hết quota hoặc tải chưa hoàn tất, checkpoint giữ tiến độ đã xong; `--resume` tiếp tục theo cấu hình đã lưu và tải lại phần dang dở. Thông báo lỗi dùng mã HTTP và lý do đã giới hạn, tránh lộ key hoặc URL yêu cầu.

**Công nghệ:** Python, YouTube Data API v3, requests, python-dotenv, pandas, openpyxl, regex Unicode, `unittest` và `unittest.mock`, Git/GitHub. Google Sheets dùng để kiểm tra thủ công workbook sau xuất. Collector chạy bằng tệp cục bộ, checkpoint và bộ nhớ tiến trình; phạm vi nghiệm thu là CLI.

## 7. Kiểm thử và xử lý khó khăn

Kiểm thử trên Windows với Python 3.12.14, pandas 3.1.2, requests 2.34.2, python-dotenv 1.2.4 và openpyxl 3.1.5. Trình khởi chạy `.venv` trỏ tới bản Python đã vắng trên máy; lần kiểm thử này dùng runtime Python 3.12.14 có sẵn cùng các gói của môi trường dự án. Không thay đổi môi trường ảo, log live hoặc dữ liệu.

| Kiểm thử offline | Kết quả |
|---|---|
| `test_abbreviations.py` | PASS, ba mẫu có sẵn chạy hết. |
| `test_collector.py` qua `unittest discover -v` | PASS 7/7. Bao gồm biên ngày, token Unicode và strict, phân trang tìm kiếm/thread/reply, lỗi tạm thời và ẩn bí mật, quota/resume và khử trùng, xuất JSONL/Excel. |
| Dry-run cô lập | PASS, nhận 24 truy vấn và 5 lát cắt. HTTP bị chặn bằng mock; tệp `.env` và log live không được dùng. |

| Khó khăn | Cách khắc phục hoặc giới hạn còn lại |
|---|---|
| Phản hồi API nhúng chưa đầy đủ và lặp ID giữa các trang | Truy vấn bổ sung khi tổng phản hồi vượt số nhúng, theo token từng trang và khử trùng trước khi phân tích. Checkpoint nghiệm thu ghi nhận một dòng trùng đã được loại trước khi xuất. |
| Mất kết nối, hết quota hoặc lỗi khi tải dở một video | Retry có thời gian chờ, lưu checkpoint qua tệp tạm và chỉ đánh dấu xong khi hoàn tất phạm vi video. |
| Regex Unicode khớp một số ký tự hoa/thường không ánh xạ được | Kiểm tra khóa tồn tại trong từ điển trước khi phân loại. Kiểm thử riêng biến thể Unicode và token hợp lệ. |
| `NaN` ngoài chuẩn JSON và nội dung bị hiểu thành công thức XLSX | Xuất giá trị số thiếu bằng `null`; kiểm soát kiểu ô chuỗi trong XLSX. Bản xuất mới qua thử nghiệm fixture và kiểm tra tệp live. |
| Từ viết tắt đa nghĩa và khớp bên trong văn bản có cấu trúc | Cung cấp cờ đa nghĩa, chế độ strict và thống kê. Đánh giá chất lượng ngôn ngữ theo ngữ cảnh cần tập gán nhãn thủ công. |
| Mẫu không đồng đều giữa truy vấn và lát cắt, metadata có thể lệch thứ tự thời gian | Công bố giới hạn lấy mẫu, đếm riêng số truy vấn đã xuất hiện và ghi chú các mốc bất thường. Giữ nguyên tệp đầu vào để kiểm chứng. |

## 8. Phân công và bằng chứng đóng góp

| Thành viên theo Git | Công việc có dấu vết xác minh | Bằng chứng |
|---|---|---|
| Nguyễn Phạm Gia Huy | Xây dựng từ điển 7 nhóm, cờ đa nghĩa, bộ phân tích Unicode, chức năng chuẩn hóa preview và xuất bảng từ điển. Cung cấp ví dụ kiểm thử và README Phần 1. | Commit `90a3c91ea6350eb270698cfeae6562a6022cb414`, gồm `abbreviations_vi.py`, `test_abbreviations.py` và README nền. |
| `UTH_TranMinhNhut` | Đưa collector vào repository chung, tích hợp từ điển, bổ sung kiểm thử hồi quy, hoàn thiện lưu checkpoint, sửa xuất JSONL/XLSX, cập nhật hướng dẫn và quy tắc ignore. | Commit `5594ec3e8c42b35b0a5ea1b9d15d4ebaf188355a`, gồm collector, `test_collector.py`, `requirements.txt`, README, `.gitignore` và chỉnh sửa phòng lỗi Unicode trong từ điển. |

Git xác nhận tác giả hai commit và phạm vi diff. Tác giả của collector trước lần tích hợp và người thao tác lần chạy thủ công chưa có bằng chứng định danh trong các commit, nên báo cáo giữ hai mục này ở mức công việc và bằng chứng hiện có.

## 9. Git, bảo mật và bàn giao

- GitHub xác nhận `refs/heads/feat/collector` trỏ tới `5594ec3e8c42b35b0a5ea1b9d15d4ebaf188355a` và `refs/heads/feat/dictionary` trỏ tới `90a3c91ea6350eb270698cfeae6562a6022cb414`. Nhánh tích hợp theo dõi `origin/feat/collector`. Các thay đổi tài liệu đợt này nằm ở working tree: sửa `README.md` và thêm báo cáo này. Không commit, push hay merge trong đợt nghiệm thu tài liệu.
- Kiểm tra cây commit và lịch sử của hai nhánh cho thấy dataset, log, checkpoint, `.env` và credentials đứng ngoài Git. `.gitignore` áp dụng cho `output/`, `.env*`, các tên tệp credentials/token, khóa, `.venv/` và bytecode. Mẫu khóa/token phổ biến không xuất hiện trong tệp nguồn đã theo dõi hoặc giá trị chuỗi của bản ghi đã rà.
- Cả hai bộ chứa định danh tác giả và văn bản nguyên gốc có thể tìm lại trên nền tảng. Trong dataset chính, ba bình luận có chuỗi giống số điện thoại theo mẫu rà; tập nghiệm thu có 0. Đây là đếm ứng viên theo mẫu, chưa phân loại thủ công. Bàn giao dữ liệu qua thư mục riêng có giới hạn người được phép truy cập, kèm checksum; dùng tài liệu tổng hợp hoặc dữ liệu giả lập khi trình bày công khai. Giữ nguyên tệp chính và tệp nghiệm thu trong quá trình xác minh.

### SHA-256 của tệp dữ liệu

| Định dạng | Dataset chính (`../output/`) | Dataset nghiệm thu (`output/`) |
|---|---|---|
| CSV | `848f80f8a1b23df8c81f375364333fa88990c05c655cb85978003c67aa7fb68f` | `3278a6838fa9d5385a49d433efc6ec8f928580bb9e3a3da79efe56ec09d38211` |
| JSONL | `052ca2f1c92e011d4e257a90df411ee8bb052c98856cba03d389dcc2cfa44400` | `88531d0e9fba1651a962223d6b1ea37e18d408e4894e6ec38a18917599a974ee` |
| XLSX | `99de94f23b9549f3333caf6960d9fae607fd65a0b05103a2b264ed6db212dae8` | `6b04d969db34825f8ca902da87ad7e30ec463bc52329b3f717a6b9475067cd31` |

## 10. Nội dung đưa vào báo cáo Word và HKDN

- **Đặt vấn đề và mục tiêu:** xây CLI thu thập bình luận YouTube theo chủ đề, gắn nhãn viết tắt/teencode bằng từ điển tiếng Việt, chuẩn hóa và xuất dữ liệu có thể phân tích.
- **Thiết kế và triển khai:** dùng sơ đồ ở Mục 6, mô tả phân trang phản hồi, biên thời gian, khóa khử trùng và chính sách retry/checkpoint. Đặt bảng 53 trường ở phụ lục.
- **Kết quả thực nghiệm:** báo cáo riêng quy mô snapshot chính và phép thử live 5 video. Dùng mẫu số 1.264 cho tỷ lệ 39,56%, công bố thời gian đo từ log và kiểm chứng ba định dạng đầu ra.
- **Đóng góp và bài học HKDN:** trình bày bằng chứng commit ở Mục 8, quá trình ghép module, kiểm thử hồi quy, lỗi kiểu dữ liệu khi xuất bảng tính, cùng phương án bảo vệ dữ liệu tác giả.
- **Giới hạn và hướng tiếp theo:** kiểm tra thủ công ngữ cảnh các mục đa nghĩa, đánh giá tính đại diện của mẫu theo chủ đề/năm và xác minh thêm các mốc thời gian nguồn bất thường.
