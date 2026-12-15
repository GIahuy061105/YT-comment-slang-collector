import argparse
import contextlib
import csv
import json
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import Mock, patch

import requests
from openpyxl import load_workbook

import collect_youtube_slang_v2 as collector
from abbreviations_vi import analyze_abbreviations


def comment(comment_id, published=None):
    return {
        "id": comment_id,
        "snippet": {
            "publishedAt": published or collector.GLOBAL_START_UTC.isoformat(),
            "textOriginal": "ko ko",
        },
    }


class CollectorTests(unittest.TestCase):
    def setUp(self):
        self.stack = self.enterContext(contextlib.ExitStack())
        self.directory = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.stack.enter_context(patch.multiple(
            collector,
            OUTPUT_DIR=self.directory,
            CSV_PATH=self.directory / "data.csv",
            JSONL_PATH=self.directory / "data.jsonl",
            XLSX_PATH=self.directory / "data.xlsx",
            CHECKPOINT_PATH=self.directory / "checkpoint.json",
            LOG_PATH=self.directory / "test.log",
        ))
        self.http = self.stack.enter_context(patch.object(
            collector.SESSION, "get", side_effect=AssertionError("Unexpected HTTP request"),
        ))
        self.stack.enter_context(patch.object(collector.time, "sleep"))

    def test_comment_window_includes_start_and_excludes_end(self):
        for stamp, accepted in (
            (collector.GLOBAL_START_UTC - timedelta(microseconds=1), False),
            (collector.GLOBAL_START_UTC, True),
            (collector.GLOBAL_END_EXCLUSIVE_UTC - timedelta(microseconds=1), True),
            (collector.GLOBAL_END_EXCLUSIVE_UTC, False),
            (collector.GLOBAL_START_UTC.replace(tzinfo=None), False),
        ):
            with self.subTest(stamp=stamp):
                self.assertEqual(
                    collector.parse_comment_item(comment("a", stamp.isoformat()), {}) is not None, accepted,
                )

    def test_dictionary_counts_repeated_terms_and_ignores_confusable(self):
        self.assertEqual(analyze_abbreviations("ko KO k ſ")["abbreviation_occurrences"], 3)
        self.assertEqual(analyze_abbreviations("ko KO k ſ", True)["abbreviation_occurrences"], 2)
        self.assertEqual(analyze_abbreviations("ſ"), {})

    def test_temporary_http_failure_retries_and_errors_hide_request_url(self):
        self.http.side_effect = [Mock(status_code=503, json=lambda: {}), Mock(status_code=200, json=lambda: {"items": []})]
        self.assertEqual(collector.api_get("search", {}, "fixture-key"), {"items": []})
        self.assertEqual(self.http.call_count, 2)

        self.http.side_effect = requests.ConnectionError("URL contains fixture-key")
        with self.assertRaisesRegex(RuntimeError, "Lỗi kết nối") as error:
            collector.api_get("search", {}, "fixture-key", retries=1)
        self.assertNotIn("fixture-key", str(error.exception))
        self.assertTrue(error.exception.__suppress_context__)

        self.http.side_effect = None
        self.http.return_value = Mock(status_code=403, json=lambda: {
            "error": {"errors": [{"reason": "quotaExceeded"}], "message": "fixture-key"},
        })
        with self.assertRaises(collector.YouTubeAPIError) as error:
            collector.api_get("search", {}, "fixture-key")
        self.assertEqual(error.exception.reason, "quotaExceeded")
        self.assertNotIn("fixture-key", str(error.exception))

    def test_threads_and_replies_follow_page_tokens_without_embedded_duplicates(self):
        first = {
            "items": [{
                "snippet": {"topLevelComment": comment("root"), "totalReplyCount": 2},
                "replies": {"comments": [comment("root.one")]},
            }],
            "nextPageToken": "threads-2",
        }
        responses = [
            first,
            {"items": [comment("root.one")], "nextPageToken": "replies-2"},
            {"items": [comment("root.two")]},
            {"items": [{"snippet": {"topLevelComment": comment("second")}}]},
        ]
        with patch.object(collector, "api_get", side_effect=responses) as api:
            rows = collector.fetch_video_comments({"video_id": "video"}, "fixture-key", 2)
        self.assertEqual([row["comment_id"] for row in rows], ["root", "root.one", "root.two", "second"])
        self.assertEqual([call.args[1].get("pageToken") for call in api.call_args_list], [
            None, None, "replies-2", "threads-2",
        ])

    def test_search_pagination_and_slice_boundary(self):
        start = collector.GLOBAL_START_UTC
        end = collector.YEAR_SLICES[0][2]

        def item(vid, published):
            return {"id": {"videoId": vid}, "snippet": {"publishedAt": published.isoformat()}}

        args = argparse.Namespace(max_videos=5, max_pages_per_slice=2, order="date")
        state = collector.load_checkpoint(False, "fixture")
        pages = [
            {"items": [item("start", start)], "nextPageToken": "page-2"},
            {"items": [item("end", end), item("inside", end - timedelta(seconds=1)), item("start", start)]},
        ]
        with (
            patch.object(collector, "SEARCH_QUERIES_V2", ["query"]),
            patch.object(collector, "YEAR_SLICES", collector.YEAR_SLICES[:1]),
            patch.object(collector, "api_get", side_effect=pages) as api,
        ):
            collector.discover_videos(state, args, "fixture-key")
        self.assertEqual(list(state["videos"]), ["start", "inside"])
        self.assertEqual(api.call_args.args[1]["pageToken"], "page-2")
        self.assertEqual(collector.load_checkpoint(True, "fixture")["next_search"], 1)
        with self.assertRaisesRegex(RuntimeError, "đã thay đổi"):
            collector.load_checkpoint(True, "different")

    def test_export_matches_types_and_stores_formula_like_text_as_text(self):
        row = collector.parse_comment_item(comment("id"), {"video_id": "video"})
        row.update({"text_original": "=1+1", "author_name": "#N/A", "video_like_count": 1234, "slang_density": 1})
        second = {**row, "comment_id": "second", "video_like_count": None}
        collector.export_outputs([row, second], 1, 2, False)

        def reject_constant(value):
            self.fail(f"Non-standard JSON constant {value}")

        with collector.JSONL_PATH.open(encoding="utf-8") as stream:
            records = [json.loads(line, parse_constant=reject_constant) for line in stream]
        self.assertIs(type(records[0]["video_like_count"]), int)
        self.assertIsNone(records[1]["video_like_count"])
        with collector.CSV_PATH.open(encoding="utf-8-sig", newline="") as stream:
            csv_rows = list(csv.DictReader(stream))
        self.assertEqual([r["video_like_count"] for r in csv_rows], ["1234", ""])
        self.assertEqual(csv_rows[0]["text_original"], "=1+1")
        workbook = load_workbook(collector.XLSX_PATH)
        self.addCleanup(workbook.close)
        self.assertEqual(workbook.sheetnames, ["comments", "abbreviation_stats", "yearly_summary", "collection_notes"])
        cells = {heading.value: value for heading, value in zip(workbook["comments"][1], workbook["comments"][2])}
        self.assertEqual((cells["text_original"].value, cells["text_original"].data_type), ("=1+1", "s"))
        self.assertEqual((cells["author_name"].value, cells["author_name"].data_type), ("#N/A", "s"))

    def test_resume_retries_reply_failure_without_repeating_discovery(self):
        args = argparse.Namespace(
            dry_run=False, resume=False, order="date",
            max_comment_pages=2, max_pages_per_slice=1, max_videos=1, strict_unambiguous=False,
        )
        video = {"id": {"videoId": "video"}, "snippet": {"publishedAt": collector.GLOBAL_START_UTC.isoformat()}}
        thread = {"items": [{"snippet": {"topLevelComment": comment("root"), "totalReplyCount": 1}}]}
        with (
            patch.object(collector, "setup_logging"),
            patch.object(collector, "load_dotenv"),
            patch.dict(collector.os.environ, YOUTUBE_API_KEY="fixture-key"),
            patch.object(collector, "parse_args", return_value=args),
            patch.object(collector, "search_videos_in_slice", return_value=[video]) as search,
            patch.object(collector, "api_get", side_effect=[
                thread, collector.YouTubeAPIError(403, "quotaExceeded"),
                thread, {"items": [comment("root.reply"), comment("root.reply")]}, {"items": []},
            ]),
        ):
            with self.assertRaises(collector.YouTubeAPIError):
                collector.main()
            saved = json.loads(collector.CHECKPOINT_PATH.read_text(encoding="utf-8"))
            self.assertEqual(saved["processed_video_ids"], [])
            self.assertFalse(collector.JSONL_PATH.exists())
            args.resume = True
            collector.main()
        search.assert_called_once()
        saved = json.loads(collector.CHECKPOINT_PATH.read_text(encoding="utf-8"))
        self.assertEqual(saved["processed_video_ids"], ["video"])
        self.assertEqual([row["comment_id"] for row in saved["raw_comments"]], [
            "root", "root.reply", "root.reply",
        ])
        with collector.JSONL_PATH.open(encoding="utf-8") as stream:
            self.assertEqual({json.loads(line)["comment_id"] for line in stream}, {"root", "root.reply"})
            stream.seek(0)
            self.assertEqual(sum(1 for _ in stream), 2)


if __name__ == "__main__":
    unittest.main()
