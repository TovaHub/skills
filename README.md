# TovaHub Skills

Two small tools for running a Linux VPS. You can inspect every file here or [download the ZIPs from TovaHub](https://tovahub.com/skills/index.html). Neither skill requires a TovaHub account, API key or wallet connection.

## Did my files survive a restore?

[Restore Check](skills/restore-check/SKILL.md) compares a frozen reference folder with a separate restore of the same snapshot. It compares relative paths and SHA-256 hashes. It works with any host.

Try the demo from the repository root on Linux or macOS with Python 3.9 or later.

```sh
python3 -I -B skills/restore-check/scripts/compare.py --demo
```

The demo restores two temporary files. Both match. It then changes one file without changing its size. Look for `"changed": 1` in the second result.

For real samples, use two separate, stable local folders. Run without sudo. See the [limits and exit codes](skills/restore-check/SKILL.md) before you start. The script works offline and reports counts. An AI client may see commands and output. Keep the original backup and test the application separately.

Moving scheduled jobs too? [Check which machine sent each report](guides/scheduled-reports.md). Ten deliveries can hide a duplicate and a missing report.

## Can I prepay the full term?

[VPS Budget](skills/tovahub-vps-budget/SKILL.md) reads two public TovaHub endpoints. Ask a network-enabled agent with the skill installed:

> I can spend $20 upfront. Compare one month and one year of TovaHub EU Core 4. Can I deposit USDT on Base?

Compare the full-term catalog price with your budget, even when the monthly average looks affordable. Check the exact token and network separately. Confirm the final total at checkout, including any extras. The skill cannot reserve a server, transfer funds or place an order.

## Install just one skill

Read its instructions and any scripts first. Copy the chosen folder under `skills/` into your project's `.agents/skills/` directory for Codex or `.claude/skills/` for Claude Code. Keep the folder name and contents together. Stop if a folder with that name already exists. Start a new session.

You can also [try the file comparison in your browser](https://tovahub.com/skills/index.html#restore) with the built-in sample.
