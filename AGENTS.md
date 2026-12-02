# Agent instructions — EZ Term Linux setup

Follow [docs/AI-SETUP.md](docs/AI-SETUP.md) and [docs/LINUX-SETUP.md](docs/LINUX-SETUP.md).

Work as the intended unprivileged Linux login user. Inspect before modifying. Start with scripts/doctor.sh and scripts/setup-linux.sh --check; neither changes the system. Ask before installing packages, enabling services, changing firewall/SSH configuration, or authorizing a new key. Use existing services and authenticated AI launchers where possible.

Never extract or transfer private SSH keys, provider credentials, API tokens, browser state, or authentication files. Do not commit any host-specific configuration or command output to this public repository. A phone-generated public key may be authorized only after the owner confirms the exact key/fingerprint. Verify the server's host fingerprint over an independently trusted channel. Do not disable host-key checking.

Do not kill tmux sessions, restart a live agent, change shell defaults globally, or overwrite existing configuration. Back up any file before an approved edit. Prefer private network connectivity; do not expose SSH or Mosh publicly by default.

Use an isolated tmux socket for testing, clean up only test resources, and report fresh results. Do not claim the iPhone can connect until a real device connects. Distinguish installed, configured, authorized, and end-to-end verified states.
