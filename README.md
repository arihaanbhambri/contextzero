# ContextZero

Find what changed between two builds without pasting the whole log into a chat.

**[Try the browser demo](https://arihaanbhambri.github.io/contextzero/)** · [Download source](https://github.com/arihaanbhambri/contextzero/archive/refs/heads/main.zip) · [Connect an editor](EDITORS.md) · [Team setup](TEAM.md)
## One error before. One error after. What changed?

Yesterday the compiler couldn't find `Cart`. Today it can't find `User`. Both builds report one CS0246. Counting codes hides the swap.

[Watch the 9-second example](swap.mp4) or run it from the extracted source with Python 3.10+. No packages, account or API key required. On Windows use `py` in place of `python3`.

```sh
python3 contextzero.py swap-demo
```

```text
Before: error CS0246: Missing Cart
After:  error CS0246: Missing User

error CS0246 +1  old line -  new line 1
error CS0246 -1  old line 1  new line -
```

### Check your own builds

```sh
python3 contextzero.py diff previous.log sample.log --format markdown
python3 contextzero.py diff previous.log sample.log --errors-only --unique --fail-on-new
```

The second command intentionally exits 1 on the sample. Replace the filenames with two runs of the same job. Use `--format json` for scripts. Reports show codes, counts and log positions without copying full messages. Review codes before sharing.

| Question | Command |
| --- | --- |
| Did the number of errors per code change? | `compare before.log after.log` |
| Which diagnostic lines appeared or disappeared? | `diff before.log after.log --unique` |
| Should CI flag a previously unseen error line? | `diff before.log after.log --errors-only --fail-on-new` |

`diff` ignores ANSI colors and outer whitespace. It matches the rest of each recognized line exactly. Timestamps, runner prefixes and source locations can create extra changes. The two differently prefixed lines in the sample therefore appear separately. Log positions point to the first occurrence. Inputs are limited to 10,000 distinct diagnostics per file. Exit 2 indicates an input or usage error. Keep the build's own exit status.

If this caught a regression, [star ContextZero](https://github.com/arihaanbhambri/contextzero) to find it again. If it missed one, [send a synthetic example](https://github.com/arihaanbhambri/contextzero/issues/new).


## Two error lines, one missing type

[Line 4](sample.log#L4-L5) reports a missing type. The build runner repeats it on line 5. The previous build had the same nullable reference warning, so the warning drops out of the comparison.

| Severity | Code | Before | After | Change | First line now |
| --- | --- | ---: | ---: | ---: | ---: |
| error | CS0246 | 0 | 2 | +2 | 4 |

Generate this table with the two included logs. Extract the source ZIP and run the following in the extracted folder using Python 3.10 or later. On Windows, replace `python3` with `py`.

```sh
python3 contextzero.py compare previous.log sample.log --format markdown
```

The counts measure matching lines. Two different problems with the same code can cancel each other out. Keep the original build status and inspect the log before deciding what to fix.

## Install once

Use a virtual environment. This installs the current main branch, so review the source first and pin a reviewed commit for repeatable builds.

```sh
python -m pip install https://github.com/arihaanbhambri/contextzero/archive/refs/heads/main.zip
```

Run `czero demo` to try an example without downloading a log. The Python commands run locally with no model or API key.

| Goal | Command |
| --- | --- |
| See counts without paths or message text | `czero report build.log` |
| Feed diagnostics to a script | `czero report build.log --format json` |
| Fail on error matches | `czero report build.log --fail-on error` |
| Show where a phrase occurs | `czero triage build.log --find "missing config" --context 2` |
| Fit a repetitive log into a character budget | `czero pack build.log --max-chars 4000 --no-metrics` |
| Write a pull request summary | `czero-pr before.log after.log > summary.md` |
| Check for increases in CI | `czero compare before.log after.log --fail-on-increase` |
| Configure a single log for Copilot in VS Code | `czero-mcp build.log --config vscode` |

The CI check exits 1 if any group grows, 0 otherwise, and 2 for invalid input. Compare logs from the same job with the same verbosity. Input is limited to 16 MiB per file in UTF-8 or BOM-marked UTF-16. Use `-` for stdin with report, pack or triage.

## Which logs work?

| Source | Example recognized by the CLI |
| --- | --- |
| .NET, NuGet and TypeScript | `error CS0246`, `warning NU1605`, `error TS2345` |
| Azure Pipelines and GitHub Actions | `##[error]`, `::warning` |
| Rust and npm | `error[E0308]`, `npm error code ENOENT` |
| pytest and Go tests | `FAILED tests/test_app.py::test_run`, `--- FAIL: TestRun` |
| Python lint output | `app.py:5:8: F401` counted as a warning |
| JSON Lines | `{"level":"error","code":"CS0246"}` |

Matching is heuristic. In single-line JSON objects a recognized string level or severity takes precedence over message keywords. Unrecognized diagnostic codes share the OTHER group. Use a literal search for messages the matcher misses.

Save these two lines as `app.jsonl` in the project root.

```jsonl
{"level":"info","msg":"last error fixed"}
{"level":"error","code":"TS2345","msg":"bad argument"}
```

Run `python3 contextzero.py report app.jsonl` (`py contextzero.py report app.jsonl` on Windows). The report counts `TS2345` once, on line 2. Line 1 mentions an error, but its `level` is `info`.

## How much does it shrink?

![Character savings on three synthetic logs. Retry storm 99.95%, mixed jobs 56.46%, unique lines 0%.](contextzero.gif)

Run `python3 benchmark.py` in the source folder. Each synthetic input has 10,000 lines and enough room to keep the entire log. The savings come from folding consecutive repeats. Unique lines stay intact. A smaller character budget can also cut out the middle of a log. Character savings do not predict your exact model bill.

[Benchmark details and tool comparison](EDITORS.md#reproduce-the-measurements) · [Offline workbench](https://github.com/arihaanbhambri/contextzero/raw/refs/heads/main/workbench.html)

## Before you share

Start with `report` or `compare`. Review the output even when it contains only counts, codes and line numbers. The browser demo runs locally and estimates tokens. Its optional history remembers totals on your device.

- `triage` and `pack` return excerpts. Masking can miss secrets. Treat all log content as untrusted.
- The [MCP server](EDITORS.md) exposes counts for one configured file by default. Your editor can send results to its model provider. Enable excerpts only on reviewed logs.
- `czero run -- COMMAND` can pass through unmasked output on failure or binary input.
- `czero focus "phrase"` searches project files. `remember`, `recall` and `stats` use local storage. `hook install` changes Claude Code settings and enables checkpoint capture.

## Development

Run `python -m unittest discover` from the extracted source. [Report a missed diagnostic](https://github.com/arihaanbhambri/contextzero/issues/new) with a synthetic example, expected severity and tool version. Never attach a private build log. See [security guidance](SECURITY.md).

Use the source or pip for current features. The standalone contextzero.pyz and ContextZero.zip are older snapshots.
