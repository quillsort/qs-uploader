"""qs-upload: push collections and load files into a Quillsort matter."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .api import Api, UploadError
from .config import ConfigError, load


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="qs-upload", description=__doc__)
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("collect", help="collect from a shared link into a matter")
    c.add_argument("matter", type=int)
    c.add_argument("url")
    c.add_argument("--custodian")

    i = sub.add_parser("import", help="import an EDRM XML load file into a matter")
    i.add_argument("matter", type=int)
    i.add_argument("file", type=Path)

    args = p.parse_args(argv)
    try:
        api = Api(*_settings(load()))
        if args.command == "collect":
            job = api.collect(args.matter, args.url, args.custodian)
        elif args.command == "import":
            job = api.import_load_file(args.matter, args.file.read_bytes())
        _print(job)
    except (ConfigError, UploadError, OSError) as e:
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


if __name__ == "__main__":
    sys.exit(main())
