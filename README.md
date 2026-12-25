# ContextZero

**[Open the interactive log workbench ↗](https://contextzero.platinumhimani.chatgpt.site)** · [Download the offline workbench](https://github.com/arihaanbhambri/contextzero/raw/refs/heads/main/workbench.html) · [Report an issue](https://github.com/arihaanbhambri/contextzero/issues)

Find a buried error before you trim your build log for a coding assistant. No API keys. No external AI calls.

## Install in one command

With Python 3.10+ in a virtual environment, install the CLI directly from GitHub. No API keys or runtime packages.

```sh
python -m pip install https://github.com/arihaanbhambri/contextzero/archive/refs/heads/main.zip
```

```sh
czero demo
czero triage build.log --find "missing config.ini" --context 2
```

**New in 0.2.1** · Match a literal phrase without regex, ignore case, and choose 0–20 surrounding lines. Matching lines get priority within the character budget. Leave out `--find` for automatic diagnostic keywords.

[Watch the 12-second walkthrough](https://github.com/arihaanbhambri/contextzero/raw/refs/heads/main/log-demo.mp4) · [Star ContextZero](https://github.com/arihaanbhambri/contextzero) to find it again when your next build fails.

| Sample input | Diagnostic excerpt |
| --- | --- |
| 1,000 build lines, one missing file | `720 ｜ Building module 720` <br> **`721 ｜ ERROR: missing config.ini`** <br> `722 ｜ Building module 722` |

Choose **Find errors** to see keyword matches with nearby context. Choose **Collapse repeats** to condense noisy output. Browser processing stays in the page. Both modes are lossy.

**What's new in 0.2.0** — The browser workbench, best-effort credential masking in the Python pack command, and preserved line numbers after multiline private key masking. Review excerpts before sharing. The run command can still print raw output.

**Reproducible packing example** — 1,000 identical compile lines and one summary shrink from 37,035 to 125 characters. This deliberately repetitive sample is not typical or a token billing measurement. Run `python examples/benchmark.py` from the extracted kit.

**[Download the 0.2.0 modular source kit](https://github.com/arihaanbhambri/contextzero/raw/refs/heads/main/ContextZero.zip)** · [Single Python file](https://github.com/arihaanbhambri/contextzero/raw/refs/heads/main/contextzero.py)

## Quick start

Save contextzero.py and run these commands from the same folder with Python 3.10+. Use python3 on macOS or py on Windows. No package installation or API keys needed.

```sh
python contextzero.py demo
python contextzero.py triage build.log
python contextzero.py pack build.log --max-chars 4000
python contextzero.py --help
```

The demo uses sample data. Supply your own UTF-8 build log for the next two commands. Triage scans for diagnostic keywords and includes original line numbers. Packing can omit the middle of long logs.

## Modular edition (0.2.0)

For the earlier modular edition, extract ContextZero.zip and open the inner ContextZero directory. It includes modular source, tests, documentation and workflow templates. Install from that directory to enable Claude Code hooks. The standalone script and portable archive are for manual use.





Requires Python 3.10+ and Git (for file search). From the extracted or cloned repository:

```sh
python -m pip install .
contextzero --version
contextzero --help
```

Use a dedicated virtual environment if your Python installation disallows global pip installs. On macOS/Linux, create it with `python3 -m venv .venv`, then `source .venv/bin/activate`. On Windows PowerShell use `py -m venv .venv` and `.venv\Scripts\Activate.ps1`.

## Command reference

| Command | Purpose |
|---|---|
| `czero pack build.log` | Collapse adjacent repeated log lines and bound large outputs explicitly. |
| `czero run -- python -m unittest` | Execute a noninteractive command, pack successful UTF-8 log output, preserve failures and exit codes. |
| `czero focus "authentication token"` | Find ranked, line-numbered excerpts in tracked and nonignored files. |
| `czero remember "Use Python 3.10+"` | Save a project decision. |
| `czero recall` | Read recorded project notes. |
| `czero checkpoint work "Tests passed; review API next"` | Save a manual handoff. |
| `czero sessions` / `czero resume work` | List and review checkpoints. |
| `czero stats --watch` | Live terminal metrics for packed log output. |
| `czero hook install` | Opt in to Claude Code checkpoint capture in the current Git project. |

Full command help: `czero <command> --help`.

## Claude Code

Run `czero hook install` from the project root in the same environment in which ContextZero is installed. This modifies only `.claude/settings.local.json` and preserves existing unrelated hooks. Restart Claude Code. The Stop, PreCompact and SessionEnd hooks capture bounded recent visible user and assistant text; they exclude thinking and tool results. No transcript is rewritten. Run `czero hook uninstall` to remove these hooks; retained checkpoints must be deleted separately.

Read the Claude Code integration guide included in the source kit and [privacy and security](SECURITY.md) before enabling it. The local integration can also be used manually with Codex, Cursor and other assistants through the CLI. Native hooks for those tools are not included.

## Honest measurements

The dashboard reports character counts and a rough characters/4 token estimate, **not actual billed tokens, total usage or guaranteed savings**. Only explicitly packed logs are counted. Run `python examples/benchmark.py` for a reproducible synthetic sample.

## Design and limits

- No API keys, runtime dependencies, network requests or telemetry.
- SQLite persists notes and checkpoints by project under `~/.contextzero/` (override with `CONTEXTZERO_HOME`).
- Log packing is lossy, with marked repetitions and omitted spans. Never use it for executable code, structured output or forensic logs; keep the original.
- Failed commands and oversized/binary command output pass through unchanged. The wrapper combines stdout/stderr, runs without stdin and cannot replace interactive commands. Successful output is buffered on disk until the child exits.
- File search is lexical, bounded and best-effort, not semantic; it skips likely secret files, symlinks and binaries. Relevance and redaction are imperfect.
- Session recovery is a reviewed excerpt, not model state restoration or a complete transcript. No automatic injection.
- Local tests ran on Linux; the CI matrix is prepared for Windows, macOS and Linux, but has not run remotely.

## Development

Run `python -m unittest test_cli` in this repository. For the 0.2.0 modular kit, run the following from the extracted folder.

```sh
python -m unittest discover -s tests -v
python examples/benchmark.py
```


