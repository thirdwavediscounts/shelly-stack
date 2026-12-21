### Autopilot

**You own the verdicts, never the PRs.** One owner carries each PR from build to merge-ready, and nothing merges until an independent verification swarm has proven the code that lands.

Modes:
- **Full (`autopilot-full`):** independent PRs off trunk; owners merge after swarm verification and green CI.
- **Stack / no-merge (`autopilot-stack`):** same flow without merging. PRs may stack only when one genuinely builds on another; stop at merge-ready so the operator lands them.

Every owner brief includes verbatim: `Run Opening a PR steps 1 to 5 before your first push. Steps 2 and 3 load the unslop and no-comments skills.`

1. **Operator gates come first.** The grant covers only the queue's items. Items outside the queue stop at merge-ready.
2. **Spawn one owner per PR in its own worktree** (per `<SHELLY_ROOT>/references/runtime.md`). Each owner builds, opens its PR ready (`../playbooks/opening-a-pr.md`) via the client's PR tools or `gh`, proves the change on the real artifact (`../../principle-prove-it-works/SKILL.md`), triages reviews (`../references/bugbot-triage.md`), and babysits to green (`../playbooks/babysit.md`). Owners may rebase their own branch and force-push with `--force-with-lease`. Assume any owner can die: push early, keep a `decisions.tsv` (`show-me-your-work`) in a program folder outside the repo, and record spawned subagent IDs.
3. **Swarm-verify once at the code-ready head.** Fan out independent verifiers (`shelly-swarm`) to re-run gates, prove behavior live via the project's verification skill (`create-verification-skill`), and check regressions against trunk. Re-verify with a full swarm only on major behavior changes; rebases/minor fixes get a single verifier. Block only for real user bugs, failed gates, or wrong docs introduced by the PR.
4. **Merge (full mode only).** Once verified, the owner rebases onto trunk if trunk touched conflicting/affected files, waits for green CI, and squash-merges via the client's PR tool or `gh pr merge --squash`. Any gate relaxation requires verifier proof and your countersign.
5. **Monitor and stand down.** Check active owners periodically with the client's scheduling tool; replace any stuck owner immediately. Stand down at once on the operator's stop.

**Reply:** catch the operator up per `ketchup` (each PR's state/verdict, what merged, countersigns, open gates, and PR/trail links).
