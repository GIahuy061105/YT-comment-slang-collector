#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Từ điển viết tắt / teencode / slang tiếng Việt (Phiên bản 2 - Mở rộng & Phân loại).
Hỗ trợ phát hiện theo ranh giới từ Unicode, phân loại nhóm từ, đánh dấu từ đa nghĩa
và tạo bản xem trước văn bản đã chuẩn hóa.
"""

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple


@dataclass(frozen=True)
class AbbrEntry:
    term: str
    meaning: str
    category: str
    ambiguous: bool = False


# Danh sách có cấu trúc, phân nhóm rõ ràng để phục vụ phân tích ngôn ngữ học.
ABBREVIATION_ENTRIES: List[AbbrEntry] = [
    # --- Đại từ / Xưng hô (pronoun) ---
    AbbrEntry("ngta", "người ta", "pronoun", False),
    AbbrEntry("nta", "người ta", "pronoun", False),
    AbbrEntry("ng", "người / ngày (tùy ngữ cảnh)", "pronoun", True),
    AbbrEntry("mng", "mọi người", "pronoun", False),
    AbbrEntry("mn", "mọi người", "pronoun", False),
    AbbrEntry("ae", "anh em", "pronoun", False),
    AbbrEntry("ace", "anh chị em", "pronoun", False),
    AbbrEntry("mik", "mình", "pronoun", False),
    AbbrEntry("mk", "mình", "pronoun", False),
    AbbrEntry("mh", "mình", "pronoun", False),
    AbbrEntry("m", "mày / mình / mà (tùy ngữ cảnh)", "pronoun", True),
    AbbrEntry("t", "tao / tôi (tùy ngữ cảnh)", "pronoun", True),
    AbbrEntry("tui", "tôi", "pronoun", False),
    AbbrEntry("b", "bạn / biết (tùy ngữ cảnh)", "pronoun", True),
    AbbrEntry("bn", "bạn / bao nhiêu (tùy ngữ cảnh)", "pronoun", True),
    AbbrEntry("ny", "người yêu", "pronoun", False),
    AbbrEntry("nyc", "người yêu cũ", "pronoun", False),
    AbbrEntry("cr", "crush", "pronoun", False),
    AbbrEntry("ck", "chồng", "pronoun", False),
    AbbrEntry("vk", "vợ", "pronoun", False),
    AbbrEntry("ad", "admin / quản trị viên", "pronoun", False),
    AbbrEntry("gv", "giáo viên", "pronoun", False),
    AbbrEntry("hs", "học sinh", "pronoun", False),
    AbbrEntry("sv", "sinh viên", "pronoun", False),
    AbbrEntry("nv", "nhân viên / nhân vật", "pronoun", True),

    # --- Phủ định (negation) ---
    AbbrEntry("ko", "không", "negation", False),
    AbbrEntry("kh", "không", "negation", False),
    AbbrEntry("khum", "không", "negation", False),
    AbbrEntry("khg", "không", "negation", False),
    AbbrEntry("k", "không / nghìn (tùy ngữ cảnh)", "negation", True),
    AbbrEntry("hong", "không", "negation", False),
    AbbrEntry("hông", "không", "negation", False),
    AbbrEntry("hok", "không", "negation", False),
    AbbrEntry("hem", "không", "negation", False),
    AbbrEntry("hẻm", "không (biến thể)", "negation", True),
    AbbrEntry("chx", "chưa", "negation", False),
    AbbrEntry("ch", "chưa / chứ (tùy ngữ cảnh)", "negation", True),

    # --- Động từ / Tính từ / Trạng từ phổ biến (verb_adj) ---
    AbbrEntry("cx", "cũng", "verb_adj", False),
    AbbrEntry("cux", "cũng", "verb_adj", False),
    AbbrEntry("đc", "được", "verb_adj", False),
    AbbrEntry("dc", "được", "verb_adj", False),
    AbbrEntry("đk", "được / đúng không / đăng ký (tùy ngữ cảnh)", "verb_adj", True),
    AbbrEntry("dk", "được / đúng không / đăng ký (tùy ngữ cảnh)", "verb_adj", True),
    AbbrEntry("lm", "làm", "verb_adj", False),
    AbbrEntry("bik", "biết", "verb_adj", False),
    AbbrEntry("bt", "biết / bình thường (tùy ngữ cảnh)", "verb_adj", True),
    AbbrEntry("bth", "bình thường", "verb_adj", False),
    AbbrEntry("bthg", "bình thường", "verb_adj", False),
    AbbrEntry("đg", "đang / đường (tùy ngữ cảnh)", "verb_adj", True),
    AbbrEntry("dg", "đang / đường (tùy ngữ cảnh)", "verb_adj", True),
    AbbrEntry("qtr", "quan trọng", "verb_adj", False),
    AbbrEntry("qt", "quan tâm / quan trọng", "verb_adj", True),
    AbbrEntry("qtrg", "quan trọng", "verb_adj", False),
    AbbrEntry("iu", "yêu", "verb_adj", False),
    AbbrEntry("thik", "thích", "verb_adj", False),
    AbbrEntry("thjk", "thích", "verb_adj", False),
    AbbrEntry("nc", "nói chuyện / nước (tùy ngữ cảnh)", "verb_adj", True),
    AbbrEntry("nch", "nói chuyện", "verb_adj", False),
    AbbrEntry("đag", "đang", "verb_adj", False),
    AbbrEntry("tl", "trả lời / tương lai", "verb_adj", True),
    AbbrEntry("xl", "xin lỗi", "verb_adj", False),
    AbbrEntry("cm", "chúc mừng / chứng minh", "verb_adj", True),
    AbbrEntry("kb", "kết bạn / không biết", "verb_adj", True),
    AbbrEntry("kbt", "không biết", "verb_adj", False),
    AbbrEntry("hỉu", "hiểu", "verb_adj", False),
    AbbrEntry("chỉu", "chịu", "verb_adj", False),
    AbbrEntry("dth", "dễ thương", "verb_adj", False),
    AbbrEntry("dthg", "dễ thương", "verb_adj", False),

    # --- Từ nối / Trợ từ / Cảm thán (connector_particle) ---
    AbbrEntry("vs", "với", "connector_particle", False),
    AbbrEntry("z", "vậy / thế (tùy ngữ cảnh)", "connector_particle", True),
    AbbrEntry("zậy", "vậy", "connector_particle", False),
    AbbrEntry("dzậy", "vậy", "connector_particle", False),
    AbbrEntry("v", "vậy / với (tùy ngữ cảnh)", "connector_particle", True),
    AbbrEntry("r", "rồi", "connector_particle", True),
    AbbrEntry("ròi", "rồi", "connector_particle", False),
    AbbrEntry("òi", "rồi", "connector_particle", False),
    AbbrEntry("th", "thôi / trường hợp (tùy ngữ cảnh)", "connector_particle", True),
    AbbrEntry("thui", "thôi", "connector_particle", False),
    AbbrEntry("nhg", "nhưng", "connector_particle", False),
    AbbrEntry("nhm", "nhưng mà", "connector_particle", False),
    AbbrEntry("nhma", "nhưng mà", "connector_particle", False),
    AbbrEntry("tại", "tại vì (nếu đứng riêng có thể là từ chuẩn)", "connector_particle", True),
    AbbrEntry("tvi", "tại vì", "connector_particle", False),
    AbbrEntry("nma", "nhưng mà", "connector_particle", False),
    AbbrEntry("cơ mà", "nhưng mà", "connector_particle", False),

    # --- Từ nghi vấn (question) ---
    AbbrEntry("ntn", "như thế nào", "question", False),
    AbbrEntry("saoz", "sao vậy", "question", False),
    AbbrEntry("jz", "gì vậy", "question", False),
    AbbrEntry("j", "gì", "question", True),
    AbbrEntry("g", "gì", "question", True),
    AbbrEntry("s", "sao (tùy ngữ cảnh)", "question", True),
    AbbrEntry("bnh", "bao nhiêu", "question", False),
    AbbrEntry("bnhiu", "bao nhiêu", "question", False),

    # --- Mạng xã hội / Internet slang (internet_slang) ---
    AbbrEntry("ib", "inbox / nhắn tin riêng", "internet_slang", False),
    AbbrEntry("rep", "reply / trả lời", "internet_slang", False),
    AbbrEntry("cmt", "comment / bình luận", "internet_slang", False),
    AbbrEntry("acc", "account / tài khoản", "internet_slang", False),
    AbbrEntry("avt", "avatar / ảnh đại diện", "internet_slang", False),
    AbbrEntry("stt", "status / dòng trạng thái", "internet_slang", False),
    AbbrEntry("fb", "Facebook", "internet_slang", False),
    AbbrEntry("ytb", "YouTube", "internet_slang", False),
    AbbrEntry("ins", "Instagram", "internet_slang", False),
    AbbrEntry("tks", "thanks / cảm ơn", "internet_slang", False),
    AbbrEntry("thx", "thanks / cảm ơn", "internet_slang", False),
    AbbrEntry("ty", "thank you / tình yêu (tùy ngữ cảnh)", "internet_slang", True),
    AbbrEntry("oke", "ok / đồng ý", "internet_slang", False),
    AbbrEntry("okela", "ok / đồng ý", "internet_slang", False),
    AbbrEntry("vl", "vãi (từ lóng)", "internet_slang", False),
    AbbrEntry("vcl", "vãi cả ... (từ lóng)", "internet_slang", False),
    AbbrEntry("vkl", "vãi ... (từ lóng)", "internet_slang", False),
    AbbrEntry("đỉnh", "xuất sắc (slang)", "internet_slang", True),
    AbbrEntry("gato", "ghen ăn tức ở", "internet_slang", False),
    AbbrEntry("chill", "thư giãn", "internet_slang", False),
    AbbrEntry("flex", "khoe khéo", "internet_slang", False),
    AbbrEntry("real", "thật / chuẩn", "internet_slang", True),
    AbbrEntry("fake", "giả", "internet_slang", False),
    AbbrEntry("drama", "ồn ào / thị phi", "internet_slang", False),
    AbbrEntry("toxic", "độc hại", "internet_slang", False),
    AbbrEntry("cty", "công ty", "internet_slang", False),
    AbbrEntry("sp", "sản phẩm / support", "internet_slang", False),
    AbbrEntry("sd", "sử dụng", "internet_slang", False),
    AbbrEntry("qc", "quảng cáo", "internet_slang", False),
    AbbrEntry("pr", "quảng bá", "internet_slang", False),

    # --- Thời gian / Số lượng (time_quantity) ---
    AbbrEntry("h", "giờ (tùy ngữ cảnh)", "time_quantity", True),
    AbbrEntry("hnay", "hôm nay", "time_quantity", False),
    AbbrEntry("hqua", "hôm qua", "time_quantity", False),
    AbbrEntry("t7", "thứ bảy", "time_quantity", False),
    AbbrEntry("cn", "chủ nhật / công nhân (tùy ngữ cảnh)", "time_quantity", True),
    AbbrEntry("trg", "trong / trường (tùy ngữ cảnh)", "time_quantity", True),
]

# Loại bỏ các từ chuẩn dễ gây nhiễu tuyệt đối nếu cần
EXCLUDED_TERMS = {"tại", "đỉnh", "real", "chill", "drama", "toxic", "fake", "flex"}

ABBR_MAP: Dict[str, AbbrEntry] = {
    entry.term.lower(): entry
    for entry in ABBREVIATION_ENTRIES
    if entry.term.lower() not in EXCLUDED_TERMS
}


def build_abbreviation_regex(strict_unambiguous: bool = False) -> re.Pattern:
    """Biên dịch regex phát hiện từ viết tắt theo ranh giới từ Unicode."""
    terms = [
        term
        for term, entry in ABBR_MAP.items()
        if not (strict_unambiguous and entry.ambiguous)
    ]
    terms.sort(key=len, reverse=True)
    pattern = r"(?<!\w)(?:" + "|".join(re.escape(t) for t in terms) + r")(?!\w)"
    return re.compile(pattern, flags=re.IGNORECASE)


ABBR_RE_ALL = build_abbreviation_regex(strict_unambiguous=False)
ABBR_RE_STRICT = build_abbreviation_regex(strict_unambiguous=True)


def analyze_abbreviations(text: str, strict_unambiguous: bool = False) -> dict:
    """
    Phân tích các từ viết tắt xuất hiện trong bình luận.
    Trả về dict chứa danh sách từ, số lượng, nhóm phân loại, nghĩa và bản chuẩn hóa.
    """
    regex = ABBR_RE_STRICT if strict_unambiguous else ABBR_RE_ALL
    # IGNORECASE can match Unicode variants that lower() does not map to a dictionary key.
    candidates = (match.group(0).lower() for match in regex.finditer(text or ""))
    matches = [term for term in candidates if term in ABBR_MAP]
    if not matches:
        return {}

    unique_terms = sorted(set(matches))
    categories = sorted({ABBR_MAP[t].category for t in unique_terms})
    meanings = " | ".join(f"{t}: {ABBR_MAP[t].meaning}" for t in unique_terms)
    has_ambiguous = any(ABBR_MAP[t].ambiguous for t in unique_terms)
    unambiguous_count = sum(1 for t in unique_terms if not ABBR_MAP[t].ambiguous)

    def _replace(match: re.Match) -> str:
        key = match.group(0).lower()
        entry = ABBR_MAP.get(key)
        if not entry or entry.ambiguous:
            return match.group(0)
        # Lấy nghĩa đầu tiên nếu có dấu '/'
        first_meaning = entry.meaning.split("/")[0].split("(")[0].strip()
        return first_meaning

    normalized_preview = regex.sub(_replace, text or "")

    return {
        "abbreviations_found": ", ".join(unique_terms),
        "abbreviation_occurrences": len(matches),
        "abbreviation_unique_count": len(unique_terms),
        "abbreviation_categories": ", ".join(categories),
        "abbreviation_meanings": meanings,
        "has_ambiguous_abbreviation": has_ambiguous,
        "unambiguous_abbreviation_count": unambiguous_count,
        "text_normalized_preview": normalized_preview,
    }


def get_dictionary_rows() -> List[dict]:
    """Xuất danh sách từ điển để lưu vào sheet Excel."""
    rows = []
    for term in sorted(ABBR_MAP.keys()):
        entry = ABBR_MAP[term]
        rows.append({
            "abbreviation": entry.term,
            "possible_meaning": entry.meaning,
            "category": entry.category,
            "ambiguous": entry.ambiguous,
            "note": "Từ đa nghĩa, cần kiểm tra ngữ cảnh." if entry.ambiguous else "Viết tắt rõ nghĩa.",
        })
    return rows
