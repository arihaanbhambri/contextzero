# Using ContextZero on a team

## A five-minute evaluation

Start with the synthetic sample. Check the output against lines 3–5 before trying a sanitized build log. Test cases should include a clean run, a repeated error, and a failure that contains no standard diagnostic keyword. Compare against the build system's actual status.

### Comparing builds in CI

Use logs from the same job, toolchain and verbosity level. Keep the build exit status separate. To get a short list of changed groups for a pull request, run

```sh
czero compare previous.log sample.log --format json
```

Each entry in `changes` has a severity, code, before and after counts, signed delta and first line in the current log (null for a removed group). By default, completed comparisons exit 0. Add `--fail-on-increase` to exit 1 when any group grows, even if the total falls. Invalid input or overflow exits 2.

A clean comparison means only that the grouped counts match. Unrecognized codes share the OTHER bucket. Changing a logger can change counts even when source code is identical. MSBuild summary rows such as `0 Error(s)` are ignored.

### PowerShell and .NET

From a repository containing a project or solution, with czero installed, save the build status before running any other command.

```powershell
dotnet build --nologo *> build.log
$buildStatus = $LASTEXITCODE
czero report build.log
czero triage build.log --find CS0246 --context 2
Write-Host "Build exit code $buildStatus"
```

Keep build.log out of source control. In a pipeline, return the original build status. A diagnostic count cannot establish whether the build succeeded.

## Azure Pipelines

This example assumes a checked-in, reviewed copy of contextzero.py and Python 3.10+ on the agent. An earlier build step must write build.log in the working directory. Run on a trusted branch. Avoid executing code from untrusted pull requests with privileged tokens.

```yaml
- pwsh: |
    if (Test-Path -LiteralPath build.log -PathType Leaf) {
      python contextzero.py report build.log
      exit $LASTEXITCODE
    }
    Write-Host "No build log available."
  displayName: Summarize build diagnostics
  condition: succeededOrFailed()
```

## GitHub Actions

Add this step after checkout, Python setup and a build that saves build.log. It appends only the report to the job summary.

```yaml
- name: Summarize build diagnostics
  if: always()
  shell: bash
  run: |
    if [[ -f build.log ]]; then
      echo '~~~text' >> "$GITHUB_STEP_SUMMARY"
      python contextzero.py report build.log >> "$GITHUB_STEP_SUMMARY"
      echo '~~~' >> "$GITHUB_STEP_SUMMARY"
    fi
```

Both runners interpret special strings as commands. Keep raw logs and excerpts out of runner stdout. See [Azure logging commands](https://learn.microsoft.com/en-us/azure/devops/pipelines/scripts/logging-commands) and [GitHub workflow commands](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands).

## Report contract

`czero report build.log --format json` emits schema version 1. Each group contains severity, code, count, first and last (one-based log lines). Error groups sort first, then by descending frequency and first appearance. A line contributes at most once. The first recognized code wins. OTHER groups unrecognized codes, and OVERFLOW collects new groups after 500 distinct pairs.

Recognizes common English diagnostic words, Azure task.logissue severity, GitHub error and warning markers, and codes including CS, MSB, NETSDK, NU, TS and AADSTS. It does not query Azure, GitHub or a model. Quoted errors, summary lines and localized messages can produce false positives or omissions.

Default exit status is 0 for a completed report. With `--fail-on error`, any error match returns 1. With `--fail-on warning`, either severity returns 1. Input and argument errors return 2. Use these policies only after checking false positives.

## Development

Python 3.10+ and the standard library are sufficient for tests. Install into a dedicated environment for command-line testing. Report, triage and demo do not persist logs. Packing can record counts locally unless disabled. Notes and checkpoints are stored under ~/.contextzero by default in an unencrypted SQLite database. Use only approved data.

The CLI has no official Microsoft affiliation or certification. The pipeline snippets are examples for local evaluation. Review code, pin a revision and follow your organization's software approval process before adoption.
