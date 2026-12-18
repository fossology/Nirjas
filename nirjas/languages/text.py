#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Copyright (C) 2020  Ayush Bhardwaj (classicayush@gmail.com),
Kaushlendra Pratap (kaushlendrapratap.9837@gmail.com)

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

from nirjas.output import MultiLine, ScanOutput


def textExtractor(file: str) -> ScanOutput:
    """
    Extract comments from txt file.
    :param file: File to scan
    :type file: string
    :return: Scan output
    :rtype: ScanOutput
    """
    lines: list[str] = []
    total_lines = 0
    blank_lines = 0
    first_content_line: int | None = None
    last_content_line = 0

    with open(file, encoding="utf-8", errors="replace") as f:
        for line in f:
            total_lines += 1
            if total_lines == 1:
                line = line.lstrip("\ufeff")
            stripped = line.strip()
            if stripped == "":
                blank_lines += 1
            else:
                if first_content_line is None:
                    first_content_line = total_lines
                last_content_line = total_lines
                lines.append(stripped)

    content = " ".join(lines)

    output = ScanOutput()
    output.filename = os.path.basename(file)
    output.lang = "text"
    output.total_lines = total_lines
    output.total_lines_of_comments = total_lines - blank_lines
    output.blank_lines = blank_lines

    if first_content_line is not None:
        output.multi_line_comment.append(
            MultiLine(first_content_line, last_content_line, content)
        )

    return output
