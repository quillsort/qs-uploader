"""A quick look at a load file before uploading it. Not a validator: the server checks the file."""

from __future__ import annotations

import re


class LoadFileError(Exception):
    pass


_ROOT = re.compile(rb"<Root\b[^>]*\bMajorVersion\s*=\s*[\"']1[\"']")


def check_load_file(xml: bytes) -> None:
    head = xml[:4096].lstrip(b"\xef\xbb\xbf \t\r\n")
    if not head.startswith(b"<"):
        raise LoadFileError("not an XML file")
    if not _ROOT.search(head):
        raise LoadFileError("not an EDRM XML 1.x load file (no <Root MajorVersion=\"1\">)")
    if len(xml) > 50 * 1024 * 1024:
        raise LoadFileError("load file is over 50 MB; split the volume")
