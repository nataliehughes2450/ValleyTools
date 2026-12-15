import contextlib
import io
from pathlib import Path
import tempfile
import unittest

from app import main


class CliErrorTests(unittest.TestCase):
    def assert_read_error(self, path):
        output = io.StringIO()
        errors = io.StringIO()
        with contextlib.redirect_stdout(output), contextlib.redirect_stderr(errors):
            with self.assertRaises(SystemExit) as raised:
                main([str(path)])
        self.assertEqual(raised.exception.code, 2)
        self.assertEqual(output.getvalue(), "")
        self.assertIn(f"cannot read {path}:", errors.getvalue())
        self.assertNotIn("Traceback", errors.getvalue())

    def test_embedded_nul_path_reports_cli_error(self):
        with tempfile.TemporaryDirectory() as directory:
            path = str(Path(directory) / "notes.txt") + "\0"
            self.assert_read_error(path)

    def test_other_read_failures_still_report_cli_errors(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            invalid = root / "invalid.txt"
            invalid.write_bytes(b"\xff")
            cases = {
                "missing": root / "missing.txt",
                "directory": root,
                "invalid UTF-8": invalid,
            }
            for name, path in cases.items():
                with self.subTest(case=name):
                    self.assert_read_error(path)


if __name__ == "__main__":
    unittest.main()
