# qs-uploader

`qs-upload` pushes a shared link or an EDRM XML load file into a Quillsort matter. It needs Python 3.11
or later and nothing else, so it runs on litigation-support workstations where installing packages is
hard.

> Collections and imports are in development and only available on staging.

```bash
pip install "git+https://github.com/quillsort/qs-uploader"
export QS_API_KEY=...        # Settings → API keys

qs-upload collect 10482 "https://files.example.com/s/q3c9" --custodian "J. Doe"
qs-upload import 10482 VOL001.xml
qs-upload import 10482 VOL001.xml --wait
qs-upload status job_...
```

## Settings

| Variable | |
|---|---|
| `QS_API_KEY` | API key (required) |
| `QS_API_BASE` | API address, default `https://api.quillsort.com/v2` |
| `QS_TIMEOUT` | Request timeout in seconds, default 30 |

Keys never go in the repository. `config/*.toml` and `.env` are ignored.

Before an import, `qs-upload` checks that the file looks like an EDRM XML 1.x load file. The server does
the real validation.

Rate-limited requests (`429`) are retried after the time in `Retry-After`. Jobs are polled every 15 s.

## License

MIT
