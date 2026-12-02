# Account usage
EZ Term reads a private Linux cache over the existing authenticated SSH connection. No new network service is exposed. The optional monitor uses a user systemd timer every five minutes, without injecting commands into working terminals.

Create ~/.config/ez-term/accounts.json (mode 600), with one entry per actual authenticated account. The label should match the app's profile name. Example:
```json
{"enabled":true,"accounts":[{"id":"codex-personal","label":"Codex Personal","provider":"codex","home":"~/.codex","executable":"codex"},{"id":"agy-personal","label":"Antigravity","provider":"antigravity","executable":"agy","accountKey":"personal"}]}
```
Use the actual CODEX_HOME for each account, not a copied auth file. For Antigravity, use an executable that selects the intended existing account and supports noninteractive /usage and models. Give aliases of that account the same accountKey. Codex profiles sharing a home are deduplicated. Account homes and config stay local, not in Git. Do not enter tokens. Unsupported providers show unavailable; no inference from conversation count. Model labels come from the CLI catalog; model-family mapping to a quota pool is inferred from reported pool names and model identifiers, not independently metered. Unmapped models have unknown quota. A reset timestamp of 1970 is unavailable. Old observations are not freshened after failed polls.

With the owner's permission run:
    bash scripts/install-usage-monitor.sh --enable
To stop future checks:
    bash scripts/install-usage-monitor.sh --disable
Check:
    bash scripts/install-usage-monitor.sh --check
    systemctl --user status ez-term-usage.service
Cache: ~/.local/share/ez-term/usage.json (private). The server must be awake, network reachable, and the user systemd manager running. On systems without user systemd, arrange a separately approved equivalent schedule; never claim background monitoring without verifying it. Do not enable lingering or alter system login policy without authorization.
