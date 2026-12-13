import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from app import main, summarize


class SummaryTests(unittest.TestCase):
    def test_empty_text(self):
        self.assertEqual(
            summarize(""), {"lines": 0, "words": 0, "characters": 0}
        )

    def test_blank_lines_and_unterminated_last_line(self):
        self.assertEqual(
            summarize("one two\n\nthree"),
            {"lines": 3, "words": 3, "characters": 14},
        )

    def test_unicode_and_whitespace(self):
        self.assertEqual(
            summarize("café\t茶\n"),
            {"lines": 1, "words": 2, "characters": 7},
        )

    def test_direct_calls_preserve_bom(self):
        self.assertEqual(
            summarize("\ufeffhello"),
            {"lines": 1, "words": 1, "characters": 6},
        )


class CliTests(unittest.TestCase):
    def test_reads_file_and_prints_json(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "notes.txt"
            path.write_bytes(b"hello world\r\n")
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                status = main([str(path)])
        self.assertEqual(status, 0)
        self.assertEqual(
            output.getvalue(),
            '{"characters": 12, "lines": 1, "words": 2}\n',
        )

    def test_optional_leading_bom(self):
        cases = [
            ("\ufeffcafé 茶\r\n", {"lines": 1, "words": 2, "characters": 7}),
            ("\ufeff", {"lines": 0, "words": 0, "characters": 0}),
            ("\ufeffa\ufeffb", {"lines": 1, "words": 1, "characters": 3}),
            ("a\ufeffb", {"lines": 1, "words": 1, "characters": 3}),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "notes.txt"
            for text, expected in cases:
                with self.subTest(text=text):
                    path.write_bytes(text.encode("utf-8"))
                    output = io.StringIO()
                    with contextlib.redirect_stdout(output):
                        status = main([str(path)])
                    self.assertEqual(status, 0)
                    self.assertEqual(json.loads(output.getvalue()), expected)

    def test_missing_file_is_usage_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "missing.txt"
            error = io.StringIO()
            with contextlib.redirect_stderr(error):
                with self.assertRaises(SystemExit) as caught:
                    main([str(path)])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("cannot read", error.getvalue())

    def test_invalid_utf8_is_usage_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.txt"
            path.write_bytes(b"\xff")
            error = io.StringIO()
            output = io.StringIO()
            with contextlib.redirect_stderr(error), contextlib.redirect_stdout(output):
                with self.assertRaises(SystemExit) as caught:
                    main([str(path)])
        self.assertEqual(caught.exception.code, 2)
        self.assertIn("cannot read", error.getvalue())
        self.assertEqual(output.getvalue(), "")


if __name__ == "__main__":
    unittest.main()
