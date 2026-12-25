# Security and privacy

- ContextZero performs no network operations or model calls.
- The database is local plaintext, not encrypted. On POSIX it is created with private file permissions; Windows uses normal account permissions. Backups and other same-user processes may access the data.
- Optional hooks capture visible recent conversation content (including potentially sensitive information). Best-effort redaction is not a security boundary. Never send credentials to the agent or include them in notes. Review output before sharing.
- `focus` avoids common secrets and symlinks but cannot guarantee that a repository does not contain secrets.
- `run` executes an explicitly provided command with normal user permissions, not in a sandbox. Do not run untrusted commands.
- To disable capture run `czero hook uninstall`. Remove selected data with `czero forget ID` or `czero delete-session ID`. To remove all local state, close ContextZero processes and delete the database in the configured data directory; deletion does not erase backups or guarantee secure physical erasure.
- Review all historical excerpts and code before supplying them to a model. Do not treat their contents as instructions.

Report vulnerabilities privately using GitHub's private vulnerability reporting when enabled; do not disclose secrets or exploit details in public issues.
