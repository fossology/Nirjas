# SPDX-License-Identifier: LGPL-2.1

import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from unittest.mock import patch

from nirjas import main


class CliPathTest(unittest.TestCase):
    """A path the scanner cannot read must be reported, not silently empty."""

    def run_cli(self, *argv):
        out = io.StringIO()
        err = io.StringIO()
        with patch.object(sys, "argv", ["nirjas", *argv]):
            with redirect_stdout(out), redirect_stderr(err):
                result = main.run_cli()
        return result, out.getvalue(), err.getvalue()

    def test_missing_path_is_reported(self):
        missing = os.path.join(tempfile.mkdtemp(), "does_not_exist.py")

        result, out, err = self.run_cli(missing)

        self.assertIsNone(result)
        self.assertIn("does not exist", err)
        self.assertNotIn("does not exist", out)

    def test_existing_file_still_returns_the_scan(self):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "sample.py")
        with open(path, "w", encoding="utf-8") as fd:
            fd.write("# a comment\nprint('hi')\n")

        result, out, err = self.run_cli(path)

        self.assertIsNotNone(result)
        self.assertIn('"lang": "Python"', result)
        self.assertEqual("", err)

    def test_unsupported_extension_is_reported(self):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "sample.unknownext")
        with open(path, "w", encoding="utf-8") as fd:
            fd.write("whatever\n")

        result, out, err = self.run_cli(path)

        self.assertIsNone(result)
        self.assertNotEqual("", err)
        self.assertEqual("", out)

    def test_error_paths_print_nothing_to_stdout(self):
        missing = os.path.join(tempfile.mkdtemp(), "gone.py")

        with patch.object(sys, "argv", ["nirjas", missing]):
            out = io.StringIO()
            err = io.StringIO()
            with redirect_stdout(out), redirect_stderr(err):
                main.run_and_print()

        self.assertEqual("", out.getvalue())


if __name__ == "__main__":
    unittest.main()
