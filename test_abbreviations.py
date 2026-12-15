#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm thử nhanh module từ điển và phân tích từ viết tắt tiếng Việt (Phần 1)."""

from abbreviations_vi import analyze_abbreviations, get_dictionary_rows


def main():
    samples = [
        "ngta cx ko bik m lm j lun",
        "mn ơi hnay đi học k, tui đg bận r",
        "ad rep ib giúp mik vs, tks ad nhìu",
    ]
    print(f"Tổng số từ trong từ điển: {len(get_dictionary_rows())}\n")
    for text in samples:
        res = analyze_abbreviations(text)
        print("Gốc:      ", text)
        print("Tìm thấy: ", res.get("abbreviations_found"))
        print("Nhóm:     ", res.get("abbreviation_categories"))
        print("Chuẩn hóa:", res.get("text_normalized_preview"))
        print("-" * 50)


if __name__ == "__main__":
    main()
