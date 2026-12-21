---
name: ketchup
description: "Catch the user up on what changed in this chat since their last message, in plain words and small visuals. List every item waiting on them with what they need to decide it from the reply alone. Use when the user asks to be caught up on this chat since their last message."
---

# Ketchup

Catch the user up on what changed since their last typed message (ignoring notifications and helper results) in plain, everyday words. Keep this turn read-only.

## Gather

Collect work done since the user's last message, helper reports, and current state of any PR, CI run, or agent touched. Identify every action item waiting on the user (product choice, approval, irreversible action, or missing access). Work you can still do yourself is not an action item.

## Reply

1. **Opening line:** name what waits on the user, or state that nothing does.
2. **What happened:** embed any screenshots/videos inline first, plus a small Mermaid diagram (at most 6 boxes) only when a picture explains a connection faster than text. Then one short plain-English bullet per thing the user asked for (what changed and whether it is done, running, failed, or unchecked). Omit hashes, paths, and counts unless needed to act.
3. **Action items:** for each decision waiting on the user, include the link/PR number, your recommended pick, what changes for users, the evidence, and the risk (riskiest first). For choices between options, list each option's gain and cost. Give enough detail to decide from the reply alone.
4. **Remaining agent work:** one line for anything left you can finish yourself.
