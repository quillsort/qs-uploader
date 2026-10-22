"""Minimal API v2 client (standard library only, so it runs on locked-down workstations)."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any, Optional

from . import __version__


class UploadError(Exception):
    def __init__(self, status: int, code: str, message: str, request_id: Optional[str] = None) -> None:
        super().__init__(f"{status} {code}: {message}" + (f" (request {request_id})" if request_id else ""))
        self.status = status
        self.code = code


class Api:
    def __init__(self, base: str, key: str, timeout: float = 30.0) -> None:
        self.base = base.rstrip("/")
        self.key = key
        self.timeout = timeout

    def _call(self, method: str, path: str, body: Optional[bytes] = None, content_type: str = "application/json") -> Any:
        req = urllib.request.Request(self.base + path, data=body, method=method)
        req.add_header("Authorization", f"Bearer {self.key}")
        req.add_header("User-Agent", f"qs-uploader/{__version__}")
        req.add_header("Accept", "application/json")
        if body is not None:
            req.add_header("Content-Type", content_type)
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as res:
                    return json.load(res)
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt < 3:
                    time.sleep(_retry_after(e.headers.get("Retry-After"), attempt))
                    continue
                raise _error(e) from None

    def collect(self, matter: int, source_url: str, custodian: Optional[str] = None) -> dict:
        body = {"source_url": source_url}
        if custodian:
            body["custodian"] = custodian
        return self._call("POST", f"/matters/{matter}/collections", json.dumps(body).encode())

    def import_load_file(self, matter: int, xml: bytes) -> dict:
        return self._call("POST", f"/matters/{matter}/imports", xml, "application/xml")

    def job(self, job_id: str) -> dict:
        return self._call("GET", f"/jobs/{job_id}")


def _error(e: urllib.error.HTTPError) -> UploadError:
    try:
        err = json.load(e).get("error", {})
    except ValueError:
        err = {}
    return UploadError(e.code, err.get("code", "http_error"), err.get("message", e.reason), err.get("request_id"))


def _retry_after(value: Optional[str], attempt: int) -> float:
    try:
        return min(max(float(value or ""), 0.0), 120.0)
    except ValueError:
        return float(2 ** attempt)
