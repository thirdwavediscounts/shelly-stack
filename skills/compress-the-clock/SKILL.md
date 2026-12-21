---
name: compress-the-clock
description: "Get a result now that would otherwise take hours or days of waiting. Force the expiry on a copy of the state, replay past instances of the event, fit the boundary inside a short run, or force time at the scheduler. Use when about to schedule or defer a check that waits on an expiry, batch, or scheduler."
---

# Compress the clock

A check that needs hours or days of wall-clock time usually has a version that runs in minutes. Try these techniques first and put on a date only what they cannot reach.

| The wait is for | Technique |
|---|---|
| Credential, session, or cache expiry | List all lifetimes (never print values), copy the state, back-date/corrupt the credential on the copy, and run the real entry point through a real follow-up call. |
| Future event (closings, deliveries, batch) | Replay past instances (account history, closed records, sequential IDs below open ones) and verify against a second source or internal invariant. |
| Boundary partway through a long run | Start already past the boundary (e.g., expired token) and save results per item so failures keep partial work. |
| Scheduler / due-time selection | Use a fake clock or replay stored sweeps through the real due rule. A pass that processed zero items is not proof. |
| Next scheduled job run | Start the job now (`systemctl start`, manual run) when safe; otherwise state why not in one line. |

## Forcing against live state

A copy of client state still holds live credentials:

1. Classify each server call as read-only or state-changing (refresh-token rotation and single-use tokens are state-changing).
2. Check the live credential before and after the forced run.
3. Write forced-run output to a separate directory so the live loop never treats it as done.
4. Pace requests so the live loop keeps working.

## Reply

- Each wait replaced and which technique replaced it.
- What the forced or replayed run showed, with real output.
- Any remainder left on a date, with its alert/log field and reader (or state nothing remains).
