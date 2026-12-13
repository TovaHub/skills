# Did the VPS send all ten reports?

*By TovaHub*

Each of your ten AI workflows should send one report an hour. After you move them off your laptop, your phone shows ten new reports. Open the inbox and you might find two copies of report 3 and no report 7.

## Check the receipts

Save this as `reports.py` and run `python3 reports.py` with Python 3.9 or later. It uses simulated inbox records for three scheduled times on the same day and makes no network calls.

```python
from collections import defaultdict

expected = range(1, 11)
receipts = {
    "08:00Z": [(job, "VPS") for job in range(1, 11) if job != 7] + [(3, "VPS")],
    "09:00Z": [(job, "laptop" if job == 6 else "VPS") for job in range(1, 11)],
    "10:00Z": [(job, "VPS") for job in range(1, 11)],
}

for slot, rows in receipts.items():
    senders = defaultdict(list)
    for job, host in rows:
        senders[job].append(host)

    issues = []
    for job in sorted(set(expected) | set(senders)):
        hosts = senders[job]
        if job not in expected:
            issues.append(f"unexpected {job}")
        if not hosts:
            issues.append(f"missing {job}")
        if len(hosts) > 1:
            issues.append(f"duplicate {job} ({len(hosts)} copies)")
        for host in sorted(set(hosts) - {"VPS"}):
            issues.append(f"{job} from {host}")

    result = ", ".join(issues) or "one per workflow, all from VPS"
    print(f"{slot} | {len(rows)} received | {result}")
```

```text
08:00Z | 10 received | duplicate 3 (2 copies), missing 7
09:00Z | 10 received | 6 from laptop
10:00Z | 10 received | one per workflow, all from VPS
```

At **08:00 UTC**, the duplicate hides the gap. At **09:00**, every report arrives once, but the laptop still sends report 6. Turning it off could leave you one short. Only **10:00** passes both checks.

## Rehearse the switch

1. Use harmless test jobs on both machines. Send only to a test inbox. Tag each report with its workflow ID, scheduled UTC date and time, and sending host. Keep the scheduled time unchanged on retries so a late delivery counts toward the right run.
2. Disable the laptop test schedule and its automatic restart. Reboot the laptop and check a full cycle for stray sends. Then shut it down for another cycle.
3. On your phone, open the test inbox after each delivery deadline. For each scheduled time, check every expected ID, its copy count and its sender. Hold the switch if anything is missing, duplicated, unexpected or from the laptop.

Include every expected time in the check. If nothing arrived, enter an empty list for that time. Keep checking after the switch. If you also moved the disk, [compare the restored files](https://tovahub.com/skills/index.html#restore) separately. Matching files can't tell you which machine sent a report.
