# qs-uploader

`qs-upload` pushes a shared link or an EDRM XML load file into a Quillsort matter. It needs Python 3.11
or later and nothing else, so it runs on litigation-support workstations where installing packages is
hard.

> Collections and imports are in development and only available on staging.

```bash
pip install "git+https://github.com/quillsort/qs-uploader"

qs-upload collect 10482 "https://files.example.com/s/q3c9" --custodian "J. Doe"
qs-upload import 10482 VOL001.xml
qs-upload import 10482 VOL001.xml --wait
qs-upload status job_...
```

## Environments

Settings live in `config/<env>.toml` and `--env` picks one (default `staging`). A config can hold the
key in `api_key` or name an environment variable in `api_key_env`.

Rate-limited requests (`429`) are retried after the time in `Retry-After`. Jobs are polled every 15 s.

## License

MIT
