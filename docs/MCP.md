# AI configuration and developer MCP

EZ Term's optional configuration bridge uses the already authenticated SSH connection. There is no inbound iPhone listener or new public HTTP port. Install the local stdio MCP on the trusted computer:

    mkdir -p ~/.local/bin
    install -m 700 scripts/config-mcp.py ~/.local/bin/ez-term-config-mcp
    codex mcp add ez-term-config -- ~/.local/bin/ez-term-config-mcp

For other MCP-capable assistants, configure the absolute path of that executable as a stdio server. Chat-based assistants with authorized local shell access can also invoke its list, stage and status CLI commands.

On the iPhone, connect to the intended computer, open Settings → AI Configuration (MCP), select the computer and pair. The device generates a random identifier and places an opt-in marker in a private directory on that computer. Ask the AI to list devices and stage a proposal for the correct identifier. Return to the configuration screen, check for configuration, inspect the exact values and approve only changes you recognize.

The proposal supports selected display and terminal preferences, custom AI profiles for the paired host, and additional computer entries. It cannot import credentials, change SSH host trust, disable the app lock, delete computers, or execute commands in working sessions. Added computers still need ordinary SSH authentication and host-key verification. The receipt distinguishes staged from applied. The phone must be open and connected to review or apply changes. Revoking access clears the phone pairing; when online it also removes the server marker. The previous managed preferences and profiles can be restored locally; added hosts must be removed manually.

Example instruction to your AI:

> Use the ez-term-config MCP to list my paired devices. Propose font size 16 and an AI profile named Work Codex with the existing authenticated launcher codex-work (only if that launcher actually exists). Preserve all existing profiles. Show me the revision and check for an applied receipt after I approve it on my phone.

The developer MCP is separate. It is for a developer who owns the iOS source and has an already trusted Mac SSH route. The generic frontend is scripts/developer-mcp.py. Configure ~/.config/ez-term/developer.json (mode 600) with an sshHost alias, then supply a local Mac QA runner at ~/.local/bin/ez-term-qa-runner. The runner must enforce a fixed app bundle, project, dedicated simulator, and allowlisted test suites. It accepts status, launch, screenshot, or run_ui_tests followed by tour or bridge. Screenshot must return JPEG bytes; other commands return text. Do not expose arbitrary shell commands or make this runner accessible to untrusted users. A real iPhone needs separate Xcode pairing and development authorization. Simulator verification is not physical-device verification.
