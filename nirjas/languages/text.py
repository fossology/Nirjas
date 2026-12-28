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

from nirjas.output import ScanOutput, MultiLine


def textExtractor(file):
    """
    Extract comments from txt file.
    :param file: File to scan
    :type file: string
    :return: Scan output
    :rtype: ScanOutput
    """
    content = ""
    total_lines, blank_lines = 0, 0
    with open(file) as f:
        for line in f:
            total_lines += 1
            line = line.strip()
            content = content + line.replace("\n", " ")
            if line == "":
                blank_lines += 1

    file = file.split("/")

    output = ScanOutput()
    output.filename = file[-1]
    output.lang = "text"
    output.total_lines = total_lines
    output.total_lines_of_comments = total_lines - blank_lines
    output.blank_lines = blank_lines

    output.multi_line_comment.append(MultiLine(1, total_lines, content))

    return output

def textSource(file, new_file: str):
    """
    Copy a plain text file to the source output unchanged.

    A plain text file has no comment syntax, so there is nothing to strip and
    the source is the file itself. The extractor keeps treating the whole file
    as one comment block, which is what license and notice files are.

    :param file: File to process
    :type file: string
    :param new_file: File to write the source to
    :type new_file: string
    :return: Path of the written file
    :rtype: str
    """
    with open(file, encoding="utf-8", errors="replace") as source_file:
        content = source_file.read()

    with open(new_file, "w", encoding="utf-8") as out_file:
        out_file.write(content)

    return new_file
