# EZ Term — Linux setup guide

Connect an iPhone terminal to your Linux computer over SSH, optionally Mosh, and keep work running in named tmux sessions. These guides are also designed for use with a local AI coding assistant.

This repository contains the public **setup documentation and Linux helper scripts**, not the iOS application, private configuration, authentication data, or application source history. The current app is privately distributed; this repository does not grant access to its TestFlight builds.

## Choose your setup method

- [Install manually on Linux](docs/LINUX-SETUP.md)
- [Let your local AI configure the computer](docs/AI-SETUP.md)
- [Configure AI accounts and launch profiles](docs/AI-ACCOUNTS.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
- [Agent instructions](AGENTS.md)

Read-only readiness check:

    bash scripts/doctor.sh

For Debian or Ubuntu, inspect the installation plan:

    bash scripts/setup-linux.sh --check

To explicitly install missing Linux packages after reviewing the plan:

    bash scripts/setup-linux.sh --install

No helper script copies credentials, changes SSH authentication settings, opens firewall ports, or terminates terminal sessions. Package installation may start the SSH service according to your distribution's package policy. Review changes before using sudo.

## Ask your local AI

Open this repository in your preferred coding agent, then give it this instruction:

> Set up EZ Term on this computer. Read AGENTS.md and docs/AI-SETUP.md. Inspect my existing SSH, networking, tmux and AI launcher configuration first. Preserve existing settings, accounts and sessions. Explain privileged changes before making them, authorize only the iPhone public key I provide, and verify connectivity and session persistence. Report anything that still requires my action.

The computer setup is useful with SSH and Mosh-compatible clients even without EZ Term installed.

Optional [account usage monitoring](docs/USAGE.md) refreshes provider limits every five minutes without sending prompts to working sessions.

[AI configuration MCP and developer setup](docs/MCP.md) (requires a compatible app build).
