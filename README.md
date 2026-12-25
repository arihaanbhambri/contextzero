# ContextZero

Find the first useful line in a failed build. ContextZero reads a local log, counts repeated diagnostics by code and shows where to look in the original file. It runs on Python 3.10+ with no runtime dependencies.

[Try the browser demo](https://contextzero.platinumhimani.chatgpt.site) · [Team setup](TEAM.md) · [Sample log](sample.log) · [Report a bug](https://github.com/arihaanbhambri/contextzero/issues)

## Try it in a minute

[Download contextzero.py](https://github.com/arihaanbhambri/contextzero/raw/refs/heads/main/contextzero.py) and [sample.log](https://github.com/arihaanbhambri/contextzero/raw/refs/heads/main/sample.log) into the same folder. Open a terminal there. On Windows use `py` in place of `python3`.

```sh
python3 contextzero.py report sample.log
```

```text
6 lines | 2 error lines | 1 warning lines
Severity  Code           Count   First    Last
error     CS0246             2       4       5
warning   CS8602             1       3       3
```

The compiler reported a missing type on line 4. The build runner repeated it on line 5. Two error lines can describe the same problem. To see the original messages and one nearby line on either side, run

```sh
python3 contextzero.py triage sample.log --find CS0246 --context 1
```

## Install the short command

In a virtual environment, install the current source with pip. For repeatable builds, use a reviewed [release](https://github.com/arihaanbhambri/contextzero/releases) at version 0.3.0 or later.

```sh
python -m pip install https://github.com/arihaanbhambri/contextzero/archive/refs/heads/main.zip
czero demo
```

| What you need | Command |
| --- | --- |
| Counts without message text | `czero report build.log` |
| Machine-readable output | `czero report build.log --format json` |
| A nonzero status on error matches | `czero report build.log --fail-on error` |
| Warnings and failures with context | `czero triage build.log --max-chars 4000` |
| A custom phrase, ignoring case | `czero triage build.log --find "missing config" --context 3` |
| Shorter repetitive output | `czero pack build.log --no-metrics` |

File input and stdin accept up to 16 MiB of UTF-8 or BOM-marked UTF-16. Use `-` for stdin. The browser demo offers keyword search and compression. Code reports, JSON and custom search are CLI features.

## Before sharing a log

Start with `report`. Its output contains counts, severity, recognized codes and line numbers. It omits message bodies and file paths. Review even this summary before sharing externally.

`triage` and `pack` return excerpts. They mask common credential patterns on a best-effort basis and can discard useful information. Never assume an excerpt is safe to publish. Keep the original log private. Treat pasted text as untrusted input, especially when using coding agents.

## Other tools

- `czero focus "search phrase"` finds source excerpts in a Git project.
- `czero remember "decision"` and `czero recall` store and review local notes.
- `czero stats` reports local character counts. Token estimates are approximate.
- `czero run -- COMMAND` runs a noninteractive process. Failures and binary output may pass through unmasked.
- `czero hook install` modifies local Claude Code settings and enables checkpoint capture. Review your team's retention requirements first.

## Contributing

Run `python -m unittest -v test_cli` from the repository root. For new log formats, include a small synthetic example and expected output. Never attach a private build log. [Development and security notes](TEAM.md#development).

The root Python module is the current distribution. The older ContextZero.zip is the archived 0.2.0 modular edition.
