#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Copyright (C) 2026 FOSSology contributors

SPDX-License-Identifier: LGPL-2.1

This library is free software; you can redistribute it and/or
modify it under the terms of the GNU Lesser General Public
License as published by the Free Software Foundation; either
version 2.1 of the License, or (at your option) any later version.

This library is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the GNU
Lesser General Public License for more details.

You should have received a copy of the GNU Lesser General Public
License along with this library; if not, write to the Free Software
Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301  USA
"""

from __future__ import annotations

import os
import tempfile
import unittest

import nirjas
from nirjas.languages.text import textExtractor


class TextExtractorTest(unittest.TestCase):
    def test_preserves_word_boundaries_across_lines(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "LICENSE.txt")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(
                    "MIT License\n"
                    "\n"
                    "Permission is hereby granted,\n"
                    "free of charge\n"
                )

            result = textExtractor(path).get_dict()

        metadata = result["metadata"]
        assert isinstance(metadata, dict)
        self.assertEqual(metadata["filename"], "LICENSE.txt")
        self.assertEqual(metadata["lang"], "text")
        self.assertEqual(metadata["total_lines"], 4)
        self.assertEqual(metadata["blank_lines"], 1)
        self.assertEqual(metadata["total_lines_of_comments"], 3)
        self.assertEqual(metadata["sloc"], 0)
        self.assertEqual(
            result["multi_line_comment"],
            [
                {
                    "start_line": 1,
                    "end_line": 4,
                    "comment": "MIT License Permission is hereby granted, free of charge",
                }
            ],
        )

    def test_handles_utf8_bom_and_non_utf8_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            bom_path = os.path.join(tmp, "NOTICE.lic")
            with open(bom_path, "w", encoding="utf-8-sig") as handle:
                handle.write("Copyright © 2026 Example\nAll rights reserved\n")

            latin1_path = os.path.join(tmp, "LEGACY.txt")
            with open(latin1_path, "wb") as handle:
                handle.write(b"Copyright \xa9 2026 Legacy\nSecond line\n")

            bom_result = textExtractor(bom_path).get_dict()
            latin1_result = textExtractor(latin1_path).get_dict()

        bom_comments = bom_result["multi_line_comment"]
        latin1_comments = latin1_result["multi_line_comment"]
        assert isinstance(bom_comments, list)
        assert isinstance(latin1_comments, list)
        self.assertEqual(
            bom_comments[0]["comment"],
            "Copyright © 2026 Example All rights reserved",
        )
        self.assertIn("2026 Legacy Second line", latin1_comments[0]["comment"])

    def test_empty_and_blank_only_files_do_not_emit_invalid_multiline_span(self):
        with tempfile.TemporaryDirectory() as tmp:
            empty_path = os.path.join(tmp, "empty.txt")
            open(empty_path, "w", encoding="utf-8").close()

            blank_path = os.path.join(tmp, "blank.txt")
            with open(blank_path, "w", encoding="utf-8") as handle:
                handle.write("\ufeff\n   \n\t\n")

            empty_result = textExtractor(empty_path).get_dict()
            blank_result = textExtractor(blank_path).get_dict()

        self.assertEqual(empty_result["multi_line_comment"], [])
        self.assertEqual(blank_result["multi_line_comment"], [])
        blank_meta = blank_result["metadata"]
        assert isinstance(blank_meta, dict)
        self.assertEqual(blank_meta["total_lines"], 3)
        self.assertEqual(blank_meta["blank_lines"], 3)
        self.assertEqual(blank_meta["total_lines_of_comments"], 0)
        self.assertEqual(blank_meta["sloc"], 0)

    def test_leading_and_trailing_blank_lines_trim_span_bounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "README.OSS")
            with open(path, "w", encoding="utf-8") as handle:
                handle.write("\n\nSPDX-License-Identifier: MIT\n\n")

            result = nirjas.extract(path)

        assert isinstance(result, dict)
        self.assertEqual(
            result["multi_line_comment"],
            [
                {
                    "start_line": 3,
                    "end_line": 3,
                    "comment": "SPDX-License-Identifier: MIT",
                }
            ],
        )
        metadata = result["metadata"]
        assert isinstance(metadata, dict)
        self.assertEqual(metadata["filename"], "README.OSS")
        self.assertEqual(metadata["total_lines"], 4)
        self.assertEqual(metadata["blank_lines"], 3)
        self.assertEqual(metadata["total_lines_of_comments"], 1)
        self.assertEqual(metadata["sloc"], 0)


if __name__ == "__main__":
    unittest.main()
