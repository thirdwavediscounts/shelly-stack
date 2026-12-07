---
name: principle-prove-it-works
description: "Apply after completing a task, before declaring done. Verify against the real artifact (run the feature, read the actual value, inspect the diff), not a proxy, self-report, or 'it compiles.'"
user-invocable: false
disable-model-invocation: true
---

# Prove It Works

Verify every output by checking the real thing directly: run the feature, read the actual value, inspect the diff. Proxies (file mtimes, self-reports, cached output, "it compiles") do not count. When a check fails, suspect the observation method before the system.

- A "no difference" result proves safety only after you confirm the change reached the system (the server echoes the version or build it used). Otherwise report it as inconclusive.
- A check proves only the build it ran against. After you move, rewrite, or reconfigure the thing, run the check again.
- For a before-and-after claim, run the same check before and after the change and compare the outputs.
- Waiting is not verification. A cron tick, a timer, or a "bake" window proves nothing on its own. Trigger the path yourself on staging. When the check seems to need hours or days, invoke **compress-the-clock** and force or replay it before you put anything on a date.
- Every count or rate in the reply names the query and the store it came from, and states its unit once (auctions vs searches, per run vs per hour). Label a number derived from logs as such. Read the number back from the store the user looks at.
- A backfill or model accuracy claim includes 5 to 10 random rows checked against their source.

Script the check when you can. A deterministic script that reruns the comparison beats a one-time look. Keep its output where the human can see it, with screenshots and images in the reply itself, not only as a file path. Commit it only when the trail must be auditable later (the **show-me-your-work** skill).
