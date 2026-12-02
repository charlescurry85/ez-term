# AI accounts and session launchers

Each AI session should use a specific, existing authenticated CLI profile on the computer. Linux remains the default shell. No provider credentials are stored in the iOS launch command.

Discover installed tools without reading their authentication files:

    command -v codex
    command -v claude
    command -v gemini
    command -v agy

Some computers have user-created wrappers for separate accounts. Their names and configuration differ. Confirm that each wrapper really selects the intended account, rather than guessing a profile name. Do not copy auth files between accounts. Use the CLI's documented account/login options and sign in interactively on the computer.

Examples of a named persistent session:

    tmux new-session -s codex-research 'codex --no-alt-screen'
    tmux new-session -s shell-research

Use --no-alt-screen only when your installed Codex version advertises it. The command is an example, not an instruction to install or authenticate any AI provider. Existing wrappers may support different arguments. Do not silently route to another account if an account has a quota or login problem.

Where your EZ Term build supports one-tap profiles for the connected host, add the profile name, AI type, existing launch command and optional working directory. Tap the profile to launch; rename the session later. Custom profile commands execute on your Linux computer. Keep passwords and tokens out of them.

Quick Send and All Commands depend on the AI type and installed CLI version. Use the native command picker/help for the authoritative supported commands. For example, Codex commonly has /status and /model; other CLIs use different commands. Only send a shortcut when the intended AI is at its input prompt. For a standard SSH host without the custom launcher feature, create a named tmux session manually and launch the intended AI inside it.
