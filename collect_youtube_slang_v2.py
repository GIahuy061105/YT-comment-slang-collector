#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Nhiệm vụ 18 - Phiên bản 2:
Thu thập bình luận YouTube có từ viết tắt/teencode theo từ điển trong kỳ cố định
(2021-12-15 đến 2026-12-15, giờ Việt Nam UTC+7), mở rộng tối đa trường thông tin
(comment, author, thread, video, channel, và đặc trưng ngôn ngữ/slang).

Quy trình:
1. Bộ từ khóa & chủ đề hoàn toàn mới (24 chủ đề Gen Z, Esports, vlog, review, indie, tâm sự...).
2. Tìm video theo lát cắt năm và lọc thời điểm đăng của từng bình luận.
3. Khử trùng lặp theo video_id và comment_id trong cùng bộ dữ liệu.
4. Bổ sung metadata kênh (subscribers, country, video_count), thời lượng video,
   đặc trưng văn bản (emoji, URL, mention, word_count, slang_density) và chuẩn hóa.
5. Xuất 3 định dạng: CSV (UTF-8-SIG), JSONL (UTF-8), và Excel 4 sheets phân tích.
"""

import argparse
import hashlib
import json
import logging
import os
import re
import sys
import tempfile
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pandas as pd
import requests
from dotenv import load_dotenv

from abbreviations_vi import analyze_abbreviations, get_dictionary_rows

API_BASE = "https://www.googleapis.com/youtube/v3"
VN_OFFSET = timezone(timedelta(hours=7))

# Kỳ báo cáo cố định đến hết ngày 2026-12-15 (giờ Việt Nam).
START_DATE_STR = "2021-12-15"
END_DATE_STR = "2026-12-15"

YEAR_SLICES: List[Tuple[str, datetime, datetime]] = [
    (
        "2021-2022",
        datetime(2021, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
        datetime(2022, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
    ),
    (
        "2022-2023",
        datetime(2022, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
        datetime(2023, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
    ),
    (
        "2023-2024",
        datetime(2023, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
        datetime(2024, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
    ),
    (
        "2024-2025",
        datetime(2024, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
        datetime(2025, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
    ),
    (
        "2025-2026",
        datetime(2025, 12, 15, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
        datetime(2026, 12, 16, 0, 0, 0, tzinfo=VN_OFFSET).astimezone(timezone.utc),
    ),
]

GLOBAL_START_UTC = YEAR_SLICES[0][1]
GLOBAL_END_EXCLUSIVE_UTC = YEAR_SLICES[-1][2]

# 24 chủ đề thường có bình luận viết tắt / teencode.
SEARCH_QUERIES_V2 = [
    "highlight Liên Minh Huyền Thoại Việt Nam",
    "drama streamer Việt Nam",
    "react game kinh dị Việt Nam",
    "tâm sự tuổi trẻ Gen Z",
    "storytime đi làm thêm",
    "bóc phốt review quán",
    "chuyện học đường cấp 3",
    "review xe máy Việt Nam",
    "phượt Tây Bắc vlog",
    "kiến thức tài chính cá nhân",
    "tâm sự nghề IT Việt Nam",
    "review phỏng vấn xin việc",
    "hướng dẫn tập gym tại nhà",
    "cầu lông phong trào Việt Nam",
    "nuôi mèo cưng vlog",
    "mukbang đồ ăn cay Việt Nam",
    "nấu ăn sinh viên giá rẻ",
    "rap Việt reaction",
    "nhạc indie Việt Nam",
    "cover acoustic Việt Nam",
    "tóm tắt anime hay",
    "review truyện ngôn tình",
    "fan Kpop Việt Nam",
    "unbox đồ công nghệ giá rẻ",
]

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"

CSV_PATH = OUTPUT_DIR / "yt_slang_comments_v2.csv"
XLSX_PATH = OUTPUT_DIR / "yt_slang_comments_v2.xlsx"
JSONL_PATH = OUTPUT_DIR / "yt_slang_comments_v2.jsonl"
LOG_PATH = OUTPUT_DIR / "collection_v2.log"
CHECKPOINT_PATH = OUTPUT_DIR / "checkpoint_v2.json"

URL_RE = re.compile(r"https?://\S+|www\.\S+", re.IGNORECASE)
MENTION_RE = re.compile(r"(?<!\w)@[\w.\-]+")
EMOJI_RE = re.compile(
    "[\U0001F300-\U0001F9FF\U0001FA00-\U0001FAFF\u2600-\u27BF]+",
    flags=re.UNICODE,
)
ISO_DURATION_RE = re.compile(
    r"^P(?:(?P<days>\d+)D)?(?:T(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?(?:(?P<seconds>\d+)S)?)?$"
)
ILLEGAL_EXCEL_CHARS_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "VietnameseYouTubeSlangCollectorV2/2.0"})


def setup_logging() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(LOG_PATH, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def parse_iso_duration_seconds(duration_str: str) -> Optional[int]:
    if not duration_str:
        return None
    m = ISO_DURATION_RE.match(duration_str)
    if not m or not any(m.groupdict().values()):
        return None
    days = int(m.group("days") or 0)
    hours = int(m.group("hours") or 0)
    minutes = int(m.group("minutes") or 0)
    seconds = int(m.group("seconds") or 0)
    return days * 86400 + hours * 3600 + minutes * 60 + seconds


def sanitize_excel_value(val):
    if isinstance(val, str):
        return ILLEGAL_EXCEL_CHARS_RE.sub("", val)
    return val


class YouTubeAPIError(RuntimeError):
    def __init__(self, status: int, reason: str = "") -> None:
        self.reason = reason
        super().__init__(f"YouTube API HTTP {status}" + (f" ({reason})" if reason else ""))


def api_get(endpoint: str, params: dict, api_key: str, retries: int = 4) -> dict:
    req_params = dict(params)
    req_params["key"] = api_key
    url = f"{API_BASE}/{endpoint}"

    for attempt in range(retries):
        try:
            resp = SESSION.get(url, params=req_params, timeout=30)
            if resp.status_code == 200:
                return resp.json()
        except (requests.RequestException, ValueError):
            if attempt == retries - 1:
                raise RuntimeError(f"Lỗi kết nối hoặc phản hồi không hợp lệ tại {endpoint}.") from None
            time.sleep(2 ** attempt)
            continue

        try:
            errors = resp.json().get("error", {}).get("errors", [])
            reason = errors[0].get("reason", "") if errors else ""
        except (ValueError, TypeError, AttributeError, KeyError):
            reason = ""
        known_reasons = {
            "quotaExceeded", "dailyLimitExceeded", "rateLimitExceeded", "userRateLimitExceeded",
            "commentsDisabled", "videoNotFound", "commentNotFound", "keyInvalid", "accessNotConfigured",
        }
        reason = reason if isinstance(reason, str) and reason in known_reasons else ""
        if reason not in {"quotaExceeded", "dailyLimitExceeded"} and (
            resp.status_code in (429, 500, 502, 503, 504)
            or reason in {"rateLimitExceeded", "userRateLimitExceeded"}
        ) and attempt < retries - 1:
            wait = 2 ** attempt
            logging.warning("API tạm lỗi %s; thử lại sau %ss", resp.status_code, wait)
            time.sleep(wait)
            continue
        raise YouTubeAPIError(resp.status_code, reason)

    raise ValueError("Số lần thử API phải lớn hơn 0.")


def search_videos_in_slice(
    query: str,
    slice_label: str,
    start_utc: datetime,
    end_utc: datetime,
    api_key: str,
    max_pages: int = 1,
    order: str = "viewCount",
) -> List[dict]:
    results = []
    token = None
    for _ in range(max_pages):
        params = {
            "part": "snippet",
            "type": "video",
            "q": query,
            "maxResults": 50,
            "order": order,
            "relevanceLanguage": "vi",
            "regionCode": "VN",
            "publishedAfter": start_utc.isoformat(timespec="seconds").replace("+00:00", "Z"),
            "publishedBefore": end_utc.isoformat(timespec="seconds").replace("+00:00", "Z"),
        }
        if token:
            params["pageToken"] = token
        data = api_get("search", params, api_key)
        for item in data.get("items", []):
            item["_search_query"] = query
            item["_search_year_bucket"] = slice_label
            results.append(item)
        token = data.get("nextPageToken")
        if not token:
            break
        time.sleep(0.1)
    return results


def parse_comment_item(
    item: dict,
    video: dict,
    parent_id: str = "",
    total_reply_count: int = 0,
) -> Optional[dict]:
    snippet = item.get("snippet", {})
    comment = snippet.get("topLevelComment", item)
    cs = comment.get("snippet", {})
    text_original = cs.get("textOriginal") or cs.get("textDisplay") or ""
    published = cs.get("publishedAt", "")
    if not published:
        return None

    try:
        published_dt = datetime.fromisoformat(published.replace("Z", "+00:00"))
    except ValueError:
        return None

    if published_dt.tzinfo is None or not (GLOBAL_START_UTC <= published_dt < GLOBAL_END_EXCLUSIVE_UTC):
        return None

    published_vn = published_dt.astimezone(VN_OFFSET)
    author_channel_id = cs.get("authorChannelId", {}).get("value", "")
    channel_id = video.get("channel_id", "")

    emojis = EMOJI_RE.findall(text_original)
    emoji_count = sum(len(e) for e in emojis)
    words = text_original.split()

    return {
        "comment_id": comment.get("id") or item.get("id", ""),
        "parent_comment_id": parent_id,
        "is_reply": bool(parent_id),
        "thread_total_reply_count": total_reply_count if not parent_id else 0,
        "text_original": text_original,
        "text_display": cs.get("textDisplay", ""),
        "char_length": len(text_original),
        "word_count": len(words),
        "has_emoji": emoji_count > 0,
        "emoji_count": emoji_count,
        "has_url": bool(URL_RE.search(text_original)),
        "has_mention": bool(MENTION_RE.search(text_original)),
        "like_count": int(cs.get("likeCount", 0) or 0),
        "comment_published_at_utc": published,
        "comment_published_at_vn": published_vn.isoformat(),
        "comment_updated_at_utc": cs.get("updatedAt", ""),
        "comment_year": published_vn.year,
        "comment_month": published_vn.strftime("%Y-%m"),
        "moderation_status": cs.get("moderationStatus", ""),
        "author_name": cs.get("authorDisplayName", ""),
        "author_channel_id": author_channel_id,
        "author_channel_url": cs.get("authorChannelUrl", ""),
        "author_is_channel_owner": bool(author_channel_id and channel_id and author_channel_id == channel_id),
        "video_id": video.get("video_id", ""),
        "video_title": video.get("video_title", ""),
        "channel_id": channel_id,
        "channel_title": video.get("channel_title", ""),
        "search_query": video.get("search_query", ""),
        "search_year_bucket": video.get("search_year_bucket", ""),
    }


def fetch_all_replies(parent_id: str, video: dict, api_key: str) -> List[dict]:
    rows = []
    token = None
    seen_tokens = set()
    while True:
        params = {
            "part": "snippet",
            "parentId": parent_id,
            "maxResults": 100,
            "textFormat": "plainText",
        }
        if token:
            params["pageToken"] = token
        try:
            data = api_get("comments", params, api_key)
        except YouTubeAPIError as exc:
            if exc.reason == "commentNotFound":
                logging.info("Bình luận cha không còn truy cập được.")
                return rows
            raise

        for item in data.get("items", []):
            row = parse_comment_item(item, video, parent_id=parent_id)
            if row:
                rows.append(row)
        token = data.get("nextPageToken")
        if not token:
            break
        if token in seen_tokens:
            raise RuntimeError("API trả lại token phân trang phản hồi đã dùng.")
        seen_tokens.add(token)
    return rows


def fetch_video_comments(
    video: dict,
    api_key: str,
    max_comment_pages: int = 5,
) -> List[dict]:
    rows = []
    token = None
    for _ in range(max_comment_pages):
        params = {
            "part": "snippet,replies",
            "videoId": video["video_id"],
            "maxResults": 100,
            "order": "time",
            "textFormat": "plainText",
        }
        if token:
            params["pageToken"] = token
        try:
            data = api_get("commentThreads", params, api_key)
        except YouTubeAPIError as exc:
            if exc.reason in {"commentsDisabled", "videoNotFound"}:
                logging.info("Video hoặc bình luận không còn truy cập được.")
                return rows
            raise

        for thread in data.get("items", []):
            thread_snippet = thread.get("snippet", {})
            top = thread_snippet.get("topLevelComment", {})
            top_id = top.get("id", "")
            total_replies = int(thread_snippet.get("totalReplyCount", 0) or 0)

            top_row = parse_comment_item(
                {"id": top_id, "snippet": {"topLevelComment": top}},
                video,
                total_reply_count=total_replies,
            )
            if top_row:
                rows.append(top_row)

            embedded = thread.get("replies", {}).get("comments", [])
            embedded_ids = set()
            for reply in embedded:
                rid = reply.get("id", "")
                embedded_ids.add(rid)
                rrow = parse_comment_item(reply, video, parent_id=top_id)
                if rrow:
                    rows.append(rrow)

            if total_replies > len(embedded) and top_id:
                for rrow in fetch_all_replies(top_id, video, api_key):
                    if rrow["comment_id"] not in embedded_ids:
                        rows.append(rrow)

        token = data.get("nextPageToken")
        if not token:
            break
    return rows


def fetch_video_details(video_ids: List[str], api_key: str) -> Dict[str, dict]:
    details: Dict[str, dict] = {}
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i : i + 50]
        data = api_get(
            "videos",
            {
                "part": "snippet,statistics,contentDetails",
                "id": ",".join(chunk),
            },
            api_key,
        )
        for item in data.get("items", []):
            sn = item.get("snippet", {})
            st = item.get("statistics", {})
            cd = item.get("contentDetails", {})
            pub_utc = sn.get("publishedAt", "")
            pub_vn = ""
            if pub_utc:
                try:
                    pub_vn = datetime.fromisoformat(pub_utc.replace("Z", "+00:00")).astimezone(VN_OFFSET).isoformat()
                except ValueError:
                    pub_vn = ""
            dur_iso = cd.get("duration", "")
            details[item["id"]] = {
                "video_url": f"https://www.youtube.com/watch?v={item['id']}",
                "video_title": sn.get("title", ""),
                "video_description_snippet": (sn.get("description", "") or "")[:300].replace("\n", " "),
                "video_published_at_utc": pub_utc,
                "video_published_at_vn": pub_vn,
                "video_duration_iso": dur_iso,
                "video_duration_seconds": parse_iso_duration_seconds(dur_iso),
                "video_category_id": sn.get("categoryId", ""),
                "video_tags": ", ".join(sn.get("tags", [])[:15]),
                "video_default_language": sn.get("defaultLanguage") or sn.get("defaultAudioLanguage") or "",
                "video_view_count": int(st["viewCount"]) if "viewCount" in st else None,
                "video_like_count": int(st["likeCount"]) if "likeCount" in st else None,
                "video_comment_count": int(st["commentCount"]) if "commentCount" in st else None,
            }
    return details


def fetch_channel_details(channel_ids: List[str], api_key: str) -> Dict[str, dict]:
    details: Dict[str, dict] = {}
    for i in range(0, len(channel_ids), 50):
        chunk = channel_ids[i : i + 50]
        data = api_get(
            "channels",
            {
                "part": "snippet,statistics",
                "id": ",".join(chunk),
                "maxResults": 50,
            },
            api_key,
        )
        for item in data.get("items", []):
            sn = item.get("snippet", {})
            st = item.get("statistics", {})
            details[item["id"]] = {
                "channel_country": sn.get("country", ""),
                "channel_subscriber_count": int(st["subscriberCount"]) if "subscriberCount" in st else None,
                "channel_video_count": int(st["videoCount"]) if "videoCount" in st else None,
            }
    return details


def save_checkpoint(state: dict) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUTPUT_DIR) as staging:
        staged_file = Path(staging) / CHECKPOINT_PATH.name
        with staged_file.open("w", encoding="utf-8") as stream:
            json.dump(state, stream, ensure_ascii=False, allow_nan=False)
        staged_file.replace(CHECKPOINT_PATH)


def load_checkpoint(resume: bool, signature: str) -> dict:
    state = {
        "signature": signature, "next_search": 0, "videos": {},
        "processed_video_ids": [], "raw_comments": [],
    }
    if not resume or not CHECKPOINT_PATH.exists():
        return state
    try:
        saved = json.loads(CHECKPOINT_PATH.read_text(encoding="utf-8"))
        if (
            not isinstance(saved, dict)
            or not isinstance(saved.get("processed_video_ids"), list)
            or not isinstance(saved.get("raw_comments"), list)
            or not all(isinstance(row, dict) for row in saved["raw_comments"])
        ):
            raise ValueError
        if "signature" not in saved:
            logging.warning("Checkpoint cũ: sẽ xử lý lại video tìm thấy vì chưa xác minh đủ trang.")
            state["raw_comments"] = saved["raw_comments"]
            return state
        if not isinstance(saved.get("videos"), dict) or not isinstance(saved.get("next_search"), int):
            raise ValueError
    except (OSError, ValueError) as exc:
        raise RuntimeError("Checkpoint hiện tại không đọc được hoặc sai định dạng.") from exc
    if saved["signature"] != signature:
        raise RuntimeError("Cấu hình thu thập đã thay đổi so với checkpoint.")
    return saved


def discover_videos(state: dict, args: argparse.Namespace, api_key: str) -> None:
    searches = [(query, *year_slice) for query in SEARCH_QUERIES_V2 for year_slice in YEAR_SLICES]
    video_map = state["videos"]
    for index in range(state["next_search"], len(searches)):
        if len(video_map) >= args.max_videos:
            break
        query, label, start, end = searches[index]
        logging.info("[%d/%d] Tìm '%s' (%s)...", index + 1, len(searches), query, label)
        items = search_videos_in_slice(query, label, start, end, api_key, args.max_pages_per_slice, args.order)
        for item in items:
            vid = item.get("id", {}).get("videoId")
            if not vid or vid in video_map:
                continue
            snippet = item.get("snippet", {})
            try:
                published = datetime.fromisoformat(snippet.get("publishedAt", "").replace("Z", "+00:00"))
            except ValueError:
                continue
            if published.tzinfo is None or not start <= published < end:
                continue
            video_map[vid] = {
                "video_id": vid,
                "video_title": snippet.get("title", ""),
                "channel_title": snippet.get("channelTitle", ""),
                "channel_id": snippet.get("channelId", ""),
                "search_query": query,
                "search_year_bucket": label,
            }
            if len(video_map) >= args.max_videos:
                break
        state["next_search"] = index + 1
        save_checkpoint(state)


def export_outputs(
    enriched: List[dict],
    total_videos_found: int,
    total_raw_comments: int,
    strict_unambiguous: bool,
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    columns = [
        # Comment core
        "comment_id", "parent_comment_id", "is_reply", "thread_total_reply_count",
        "text_original", "text_display", "text_normalized_preview",
        "char_length", "word_count", "has_emoji", "emoji_count", "has_url", "has_mention",
        "like_count", "comment_published_at_utc", "comment_published_at_vn",
        "comment_updated_at_utc", "comment_year", "comment_month", "moderation_status",
        # Author
        "author_name", "author_channel_id", "author_channel_url", "author_is_channel_owner",
        # Abbreviation / Slang analytics
        "abbreviations_found", "abbreviation_occurrences", "abbreviation_unique_count",
        "abbreviation_categories", "abbreviation_meanings", "has_ambiguous_abbreviation",
        "unambiguous_abbreviation_count", "slang_density",
        # Video
        "video_id", "video_url", "video_title", "video_description_snippet",
        "video_published_at_utc", "video_published_at_vn", "video_duration_iso",
        "video_duration_seconds", "video_category_id", "video_tags", "video_default_language",
        "video_view_count", "video_like_count", "video_comment_count",
        # Channel
        "channel_id", "channel_title", "channel_country",
        "channel_subscriber_count", "channel_video_count",
        # Discovery
        "search_query", "search_year_bucket",
    ]

    if len(enriched) > 1_048_575:
        raise RuntimeError("Số bình luận vượt giới hạn của sheet Excel.")
    ordered = sorted(
        enriched,
        key=lambda row: datetime.fromisoformat(row["comment_published_at_utc"].replace("Z", "+00:00")),
        reverse=True,
    )
    records = [{col: row.get(col) for col in columns} for row in ordered]
    df = pd.DataFrame(records, columns=columns, dtype=object)

    # 3. Excel (làm sạch ký tự điều khiển bất hợp pháp trước khi ghi)
    df_excel = df.copy()
    for col in df_excel.columns:
        df_excel[col] = df_excel[col].map(sanitize_excel_value)

    abbr_counter: Counter = Counter()
    if not df.empty:
        for val in df["abbreviations_found"].dropna():
            for term in str(val).split(","):
                t = term.strip()
                if t:
                    abbr_counter[t] += 1

    dict_rows = get_dictionary_rows()
    for row in dict_rows:
        row["matched_comment_count"] = abbr_counter.get(row["abbreviation"], 0)
    dict_df = pd.DataFrame(dict_rows).sort_values("matched_comment_count", ascending=False)

    if not df.empty:
        yearly_df = (
            df.groupby("comment_year", as_index=False)
            .agg(
                comment_count=("comment_id", "count"),
                unique_videos=("video_id", "nunique"),
                avg_like_count=("like_count", "mean"),
                avg_slang_density=("slang_density", "mean"),
            )
            .sort_values("comment_year")
        )
    else:
        yearly_df = pd.DataFrame(columns=["comment_year", "comment_count", "unique_videos", "avg_like_count", "avg_slang_density"])

    notes_df = pd.DataFrame(
        [
            ["Version", "v2"],
            ["Platform", "YouTube (YouTube Data API v3)"],
            ["Date range (VN UTC+7)", f"{START_DATE_STR} đến hết ngày {END_DATE_STR}"],
            ["Search queries count", len(SEARCH_QUERIES_V2)],
            ["Year slices", ", ".join(s[0] for s in YEAR_SLICES)],
            ["Strict unambiguous mode", strict_unambiguous],
            ["New unique videos discovered", total_videos_found],
            ["Unique comments before abbreviation filter", total_raw_comments],
            ["Comments matching abbreviations", len(df)],
            ["Total metadata columns", len(columns)],
        ],
        columns=["item", "value"],
    )

    with tempfile.TemporaryDirectory(dir=OUTPUT_DIR) as staging:
        staging_dir = Path(staging)
        df.to_csv(staging_dir / CSV_PATH.name, index=False, encoding="utf-8-sig")
        with (staging_dir / JSONL_PATH.name).open("w", encoding="utf-8") as stream:
            for record in records:
                stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + "\n")
        with pd.ExcelWriter(staging_dir / XLSX_PATH.name, engine="openpyxl") as writer:
            df_excel.to_excel(writer, sheet_name="comments", index=False)
            for row in writer.sheets["comments"].iter_rows(min_row=2):
                for cell in row:
                    if cell.data_type in {"f", "e"}:
                        cell.data_type = "s"
            dict_df.to_excel(writer, sheet_name="abbreviation_stats", index=False)
            yearly_df.to_excel(writer, sheet_name="yearly_summary", index=False)
            notes_df.to_excel(writer, sheet_name="collection_notes", index=False)
        for path in (CSV_PATH, JSONL_PATH, XLSX_PATH):
            (staging_dir / path.name).replace(path)

    logging.info("Hoàn tất xuất %d bình luận.", len(df))
    logging.info("CSV:   %s", CSV_PATH.resolve())
    logging.info("JSONL: %s", JSONL_PATH.resolve())
    logging.info("Excel: %s", XLSX_PATH.resolve())


def positive_int(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("Giá trị phải lớn hơn 0.")
    return number


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Thu thập bình luận YouTube tiếng Việt chứa viết tắt/slang (Phiên bản 2)."
    )
    parser.add_argument("--max-pages-per-slice", type=positive_int, default=1, help="Số trang tìm kiếm mỗi (query, year_slice).")
    parser.add_argument("--max-videos", type=positive_int, default=300, help="Giới hạn tổng số video thu thập bình luận.")
    parser.add_argument("--max-comment-pages", type=positive_int, default=5, help="Số trang commentThreads tối đa mỗi video.")
    parser.add_argument("--order", default="viewCount", choices=["viewCount", "relevance", "date", "rating"])
    parser.add_argument("--strict-unambiguous", action="store_true", help="Chỉ giữ từ viết tắt không đa nghĩa.")
    parser.add_argument("--resume", action="store_true", help="Tiếp tục từ checkpoint_v2.json nếu có.")
    parser.add_argument("--dry-run", action="store_true", help="Kiểm tra cấu hình cục bộ, không gọi API.")
    return parser.parse_args()


def main() -> None:
    load_dotenv(BASE_DIR / ".env")
    args = parse_args()
    setup_logging()

    api_key = os.getenv("YOUTUBE_API_KEY", "").strip()
    if args.dry_run:
        logging.info(
            "[DRY-RUN] Queries=%d | Slices=%d | API key=%s",
            len(SEARCH_QUERIES_V2), len(YEAR_SLICES),
            "ĐÃ CÓ" if api_key else "CHƯA CÓ",
        )
        return

    if not api_key:
        sys.exit("Thiết lập YOUTUBE_API_KEY qua biến môi trường hoặc .env trong thư mục collector.")

    signature_data = {
        "queries": SEARCH_QUERIES_V2,
        "slices": [(label, start.isoformat(), end.isoformat()) for label, start, end in YEAR_SLICES],
        "order": args.order,
        "max_pages_per_slice": args.max_pages_per_slice,
        "max_videos": args.max_videos,
        "max_comment_pages": args.max_comment_pages,
    }
    signature = hashlib.sha256(json.dumps(signature_data).encode("utf-8")).hexdigest()
    state = load_checkpoint(args.resume, signature)
    discover_videos(state, args, api_key)

    videos = list(state["videos"].values())
    processed_videos = set(state["processed_video_ids"])
    legacy_videos = {row.get("video_id") for row in state["raw_comments"]} - processed_videos
    logging.info("Tìm thấy %d video theo cấu hình.", len(videos))

    pending_since_save = 0
    try:
        for idx, video in enumerate(videos, start=1):
            vid = video["video_id"]
            if vid in processed_videos:
                continue
            logging.info("[%d/%d] Lấy bình luận video.", idx, len(videos))
            comments = fetch_video_comments(video, api_key, max_comment_pages=args.max_comment_pages)
            if vid in legacy_videos:
                state["raw_comments"] = [
                    row for row in state["raw_comments"] if row.get("video_id") != vid
                ] + comments
            else:
                state["raw_comments"].extend(comments)
            processed_videos.add(vid)
            pending_since_save += 1
            if pending_since_save == 20:
                state["processed_video_ids"] = sorted(processed_videos)
                save_checkpoint(state)
                pending_since_save = 0
            time.sleep(0.08)
    finally:
        state["processed_video_ids"] = sorted(processed_videos)
        save_checkpoint(state)

    raw_comments = state["raw_comments"]
    # Khử trùng lặp theo comment_id trong bộ dữ liệu V2.
    unique_map: Dict[str, dict] = {}
    for row in raw_comments:
        cid = row.get("comment_id", "")
        if not cid:
            continue
        unique_map[cid] = row
    deduped_comments = list(unique_map.values())

    # Lọc từ viết tắt & tính chỉ số ngôn ngữ
    enriched: List[dict] = []
    for row in deduped_comments:
        abbr_info = analyze_abbreviations(row.get("text_original", ""), strict_unambiguous=args.strict_unambiguous)
        if not abbr_info:
            continue
        row = {**row, **abbr_info}
        wc = max(int(row.get("word_count", 0) or 0), 1)
        row["slang_density"] = round(abbr_info["abbreviation_occurrences"] / wc, 4)
        enriched.append(row)

    # Bổ sung metadata video & channel
    if enriched:
        v_ids = sorted({r["video_id"] for r in enriched if r.get("video_id")})
        c_ids = sorted({r["channel_id"] for r in enriched if r.get("channel_id")})
        v_details = fetch_video_details(v_ids, api_key)
        c_details = fetch_channel_details(c_ids, api_key)
        for row in enriched:
            row.update(v_details.get(row["video_id"], {}))
            row.update(c_details.get(row["channel_id"], {}))

    export_outputs(
        enriched=enriched,
        total_videos_found=len(videos),
        total_raw_comments=len(deduped_comments),
        strict_unambiguous=args.strict_unambiguous,
    )


if __name__ == "__main__":
    try:
        main()
    except RuntimeError as exc:
        logging.error("%s", exc)
        sys.exit(1)
