# TovaHub Skills

Two small tools for developers and their AI assistants. Both work with the information you provide and need no external service.

## Did my files survive a restore?

[Restore Check](skills/restore-check/SKILL.md) compares a frozen reference folder with a separate restore of the same snapshot. It compares relative paths and SHA-256 hashes. It works with any host.

Try the demo from the repository root on Linux or macOS with Python 3.9 or later.

```sh
python3 -I -B skills/restore-check/scripts/compare.py --demo
```

The demo restores two temporary files. Both match. It then changes one file without changing its size. Look for `"changed": 1` in the second result.

For real samples, use two separate, stable local folders. Run without sudo. See the [limits and exit codes](skills/restore-check/SKILL.md) before you start. The script works offline and reports counts. An AI client may see commands and output. Keep the original backup and test the application separately.

## Can I prepay the full term?

[VPS Budget](skills/tovahub-vps-budget/SKILL.md) compares quotes you supply. Try asking an assistant with the skill installed the following question.

> I have $25 available today. The monthly option costs $12 per month. The annual option costs $96 upfront. Neither has extra fees. Which fits my budget?

The annual option averages $8 per month, but it exceeds today's budget by $71. The monthly option leaves $13. The skill does not look up live prices or place orders.

## Install just one skill

Read its instructions and any scripts first. Copy the chosen folder under `skills/` into your project's `.agents/skills/` directory for Codex or `.claude/skills/` for Claude Code. Keep the folder name and contents together. Stop if a folder with that name already exists. Start a new session.
