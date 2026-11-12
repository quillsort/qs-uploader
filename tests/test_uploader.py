import io
import json
import unittest
import urllib.error
from unittest import mock

from qs_uploader import cli
from qs_uploader.api import Api, UploadError
from qs_uploader.loadfile import LoadFileError, check_load_file


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def ok(body):
    return FakeResponse(json.dumps(body).encode())


class ApiTest(unittest.TestCase):
    def test_collect_posts_json_with_bearer_key(self):
        with mock.patch("urllib.request.urlopen", return_value=ok({"job_id": "job_a", "status": "queued"})) as u:
            job = Api("https://api.example.test/v2", "k1").collect(7, "https://files.example.com/s/x", "A. Lee")
        req = u.call_args[0][0]
        self.assertEqual(job["job_id"], "job_a")
        self.assertEqual(req.full_url, "https://api.example.test/v2/matters/7/collections")
        self.assertEqual(req.get_header("Authorization"), "Bearer k1")
        self.assertEqual(json.loads(req.data), {"source_url": "https://files.example.com/s/x", "custodian": "A. Lee"})

    def test_api_errors_are_reported(self):
        err = urllib.error.HTTPError("u", 401, "Unauthorized", {}, io.BytesIO(b'{"error":{"code":"unauthorized","message":"Invalid API key."}}'))
        with mock.patch("urllib.request.urlopen", side_effect=err):
            with self.assertRaises(UploadError) as e:
                Api("https://api.example.test/v2", "bad").collect(1, "https://files.example.com/s/x")
        self.assertEqual(e.exception.code, "unauthorized")

    def test_429_is_retried(self):
        busy = urllib.error.HTTPError("u", 429, "Too Many Requests", {"Retry-After": "3"}, io.BytesIO(b"{}"))
        with mock.patch("urllib.request.urlopen", side_effect=[busy, ok({"id": "job_b", "status": "processing"})]), \
                mock.patch("time.sleep") as sleep:
            self.assertEqual(Api("https://api.example.test/v2", "k").job("job_b")["status"], "processing")
        sleep.assert_called_once_with(3.0)


class LoadFileTest(unittest.TestCase):
    def test_accepts_an_edrm_root(self):
        check_load_file(b'\xef\xbb\xbf<?xml version="1.0"?>\n<Root MajorVersion="1" MinorVersion="2"><Batch/></Root>')

    def test_rejects_other_files(self):
        for data in (b"PK\x03\x04", b"<html></html>", b"DOCID,BEGBATES\n"):
            with self.assertRaises(LoadFileError):
                check_load_file(data)


class CliTest(unittest.TestCase):
    def test_needs_a_key(self):
        with mock.patch.dict("os.environ", {}, clear=True):
            self.assertEqual(cli.main(["collect", "1", "https://files.example.com/s/x"]), 1)


if __name__ == "__main__":
    unittest.main()
