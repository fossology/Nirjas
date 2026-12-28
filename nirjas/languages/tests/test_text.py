#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Contract tests for plain text support.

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

import os
import tempfile
import unittest

from nirjas import main
from nirjas.languages import text
from nirjas.languages.tests._contract import (
    assert_scan_output_contract,
    assert_source_extractor_contract,
)

LICENSE_TEXT = """MIT License

Copyright (c) 2026 Example

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction.
"""


class TextTest(unittest.TestCase):
    """Contract tests for plain text file support."""

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.testfile = os.path.join(self.temp_dir.name, "license.txt")
        with open(self.testfile, "w", encoding="utf-8") as test_file:
            test_file.write(LICENSE_TEXT)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_output_contract(self):
        """Verify extractor schema and metadata invariants."""

        scan_result = text.textExtractor(self.testfile).get_dict()
        assert_scan_output_contract(self, scan_result, self.testfile, "text")

    def test_source_contract(self):
        """Verify source extraction API contract."""

        assert_source_extractor_contract(self, text.textSource, self.testfile)

    def test_source_is_the_file_unchanged(self):
        """A plain text file has no comment syntax, so the source is the file."""

        output_file = os.path.join(self.temp_dir.name, "out.txt")
        text.textSource(self.testfile, output_file)

        with open(output_file, encoding="utf-8") as out_file:
            self.assertEqual(out_file.read(), LICENSE_TEXT)

    def test_text_is_registered_as_a_source(self):
        """A .txt input must not raise KeyError when the source is looked up."""

        self.assertIn("text", main.SOURCES)
        self.assertIs(main.SOURCES["text"], text.textSource)

    def test_inputfile_runner_handles_a_text_file(self):
        """The CLI path used for `nirjas -i license.txt out.txt` works."""

        output_file = os.path.join(self.temp_dir.name, "cli-out.txt")
        returned_path = main.inputfile_runner(self.testfile, output_file)

        self.assertEqual(returned_path, output_file)
        self.assertTrue(os.path.exists(output_file))


if __name__ == "__main__":
    unittest.main()
