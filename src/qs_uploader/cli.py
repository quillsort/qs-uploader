"""qs-upload: push collections and load files into a Quillsort matter."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

from . import __version__
from .api import Api, UploadError
from .config import ConfigError, load
from .loadfile import LoadFileError, check_load_file


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="qs-upload", description=__doc__)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("collect", help="collect from a shared link into a matter")
    c.add_argument("matter", type=int)
    c.add_argument("url")
    c.add_argument("--custodian")
    c.add_argument("--wait", action="store_true", help="wait for the collection job to finish")

    i = sub.add_parser("import", help="import an EDRM XML load file into a matter")
    i.add_argument("matter", type=int)
    i.add_argument("file", type=Path)
    i.add_argument("--wait", action="store_true", help="wait for the import job to finish")

    s = sub.add_parser("status", help="show a job")
    s.add_argument("job_id")

    args = p.parse_args(argv)
    try:
        api = Api(*_settings(load()))
        if args.command == "collect":
            job = api.collect(args.matter, args.url, args.custodian)
        elif args.command == "import":
            xml = args.file.read_bytes()
            check_load_file(xml)
            job = api.import_load_file(args.matter, xml)
        else:
            job = api.job(args.job_id)
        _print(job)
        if getattr(args, "wait", False):
            _print(_wait(api, job["job_id"]))
    except (ConfigError, UploadError, LoadFileError, OSError) as e:
        print(f"qs-upload: {e}", file=sys.stderr)
        return 1
    return 0


def _settings(s):
    return s.base, s.key, s.timeout


def _print(job: dict) -> None:
    jid = job.get("job_id") or job.get("id")
    line = f"{jid}  {job.get('type', '')}  {job.get('status', '')}"
    if job.get("progress") is not None:
        line += f"  {job['progress']}%"
    print(line)


def _wait(api: Api, job_id: str) -> dict:
    while True:
        time.sleep(15)
        job = api.job(job_id)
        if job["status"] in ("completed", "failed"):
            return job
        _print(job)


if __name__ == "__main__":
    sys.exit(main())
