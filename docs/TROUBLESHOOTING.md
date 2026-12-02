# Troubleshooting

Start with bash scripts/doctor.sh on the computer. Do not publish diagnostic output containing private host details.

| Symptom | Check |
|---|---|
| Cannot connect | Phone and computer are on the same private network/VPN; computer is awake; SSH server is listening on the configured port. |
| Authentication failed | Correct Linux username, the phone's exact public key is authorized, correct ownership and permissions. |
| Changed host key | Stop and verify the new fingerprint independently. Never bypass host-key verification. |
| Mosh cannot start | Check mosh-server, SSH bootstrap, and negotiated UDP traffic on the intended private network. Try SSH transport to isolate the problem. |
| No sessions | Check tmux ls as the same Linux user. A different user or tmux socket has different sessions. |
| Short or missing history | Check tmux history-limit and whether the application uses alternate-screen mode. Older panes retain their original limit; lost output cannot be recovered. |
| AI account incorrect | Inspect the selected launcher and provider's own account status at its prompt. Do not copy authentication files or auto-switch accounts. |
| App update unavailable | Check the private TestFlight invitation or distribution channel with the app owner. This documentation repository does not distribute the app. |

A disconnected phone should not require killing the tmux server. Do not restart running agents as a first troubleshooting step. When changing SSH access, keep a trusted working connection open and test a second login.
