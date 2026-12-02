# Linux setup

## 1. Prepare the computer

Use a supported Linux distribution and your ordinary login account. Keep the computer awake when you need access. You need an SSH server, tmux, a network route from the iPhone, and optionally Mosh.

Run the read-only checks:

    bash scripts/doctor.sh
    bash scripts/setup-linux.sh --check

The optional installer supports Debian/Ubuntu with APT:

    bash scripts/setup-linux.sh --install

On other distributions use their supported package manager and official packages for OpenSSH server, tmux and Mosh. Review the SSH service status without restarting a working service:

    systemctl status ssh --no-pager

Some distributions use sshd instead of ssh. If systemd is not present, use the distribution's service manager. Start/enable the service only if needed and authorized. Keep any existing working remote connection open while checking a new one.

## 2. Connect privately

Use your existing private LAN or a private VPN such as Tailscale. Install Tailscale on both devices using its official instructions, sign in interactively and confirm that the devices can reach one another. Use the computer's own private address or DNS name and its Linux username. SSH normally uses TCP 22; Mosh normally negotiates UDP ports in the 60000–61000 range. Allow only the required traffic on the intended private interface if your network policy requires it. Do not publish ports on your internet router.

On a trusted local console, verify the SSH server fingerprint:

    ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub

The server may offer a different host-key algorithm; compare the fingerprint for the actual algorithm shown in the phone client. Never accept an unexpected changed key without investigating.

## 3. Pair your iPhone

In the app, add the host using your own address, username and SSH port (or use your preconfigured host if provided). Generate an Ed25519 key on the iPhone and copy its public-key authorization command. The private key stays on the phone.

From a trusted computer console or existing SSH connection, inspect the command before running it as the intended Linux user. It should authorize only the supplied public key in ~/.ssh/authorized_keys, preserving prior entries. Before modifying an existing file, back it up locally with restrictive permissions. Check directory and file ownership and permissions (normally 700 and 600). Never share a private key or password in a public issue. Compare the public key's fingerprint with the phone's key before authorizing it. Test a new login before closing an existing connection.

## 4. Persistent sessions and scrollback

Use tmux for persistence. Start a session, detach with Ctrl-b then d, and reattach by name:

    tmux new-session -s research
    tmux ls
    tmux attach-session -t '=research'

Detaching leaves the process running. Killing a session ends its processes. Do not kill a session merely to disconnect the phone.

Check the live default:

    tmux show-options -g history-limit

For a larger history, review your existing tmux config before editing. The standard config may live at ~/.tmux.conf or ~/.config/tmux/tmux.conf. Back up the file and preserve existing settings. To set a 50,000-line default for new panes, add or update this setting after reviewing it:

    set-option -g history-limit 50000

On an already running tmux server, the owner can apply that setting for future panes without restarting:

    tmux set-option -g history-limit 50000

Existing panes keep their original capacity; previously discarded output cannot be restored. Full-screen applications may own their own transcript rather than use tmux scrollback. For Codex versions that advertise --no-alt-screen in codex --help, use that option for new sessions when you want normal scrollback.

## 5. Verify

Use a separate test socket:

    tmux -L ezterm-check new-session -d -s sample
    tmux -L ezterm-check has-session -t '=sample'
    tmux -L ezterm-check kill-server

Choose a unique test socket if ezterm-check is already in use; only remove the socket you created. Connect from the actual phone, launch a new test session, detach, and reattach. Confirm output is still present. Verify Mosh separately if selected and supported. See [Troubleshooting](TROUBLESHOOTING.md) for failures.
