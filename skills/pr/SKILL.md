---
name: pr
description: "Write a PR body. Opening a PR step 7 calls it for every new PR and every rewrite of a PR body."
metadata:
  credits:
    - skill: pr
      author: Matt Pocock
      url: "https://github.com/mattpocock/skills/blob/main/skills/engineering/pr/SKILL.md"
      license: MIT
    - skill: show-me
      author: Dex Horthy
      organisation: Humanlayer
      url: "https://github.com/humanlayer/skills/blob/main/plugins/show-me/skills/show-me/SKILL.md"
---

# PR body

Use this template. Skip preambles and keep prose short. Use the repository's `GLOSSARY.md` terms when it has one.

```markdown
## Summary

<one or two sentences, then the smallest view that makes the change clear>

## Evidence

- **Before:** <screenshot, output, or failing run>
- **After:** <screenshot, output, or passing run>

## Merge danger

**Door:** <one-way or two-way>

**Blast radius:** <what this can break, and every app or job that redeploys on merge>
```

End the body with the attribution line your instructions give, if any.

## Summary

Pick the smallest view that makes the point clear (pseudocode, call tree, component tree, shallow file tree, `diff` sketch, or Mermaid sequence diagram). Use two only when one cannot. Show only the calls, files, props, states, and boundaries a reviewer needs.

## Evidence

Show a before and an after from the real app or job.

- Best: screenshots, for a visual change.
- Next: output from an end-to-end run, a script, or a SQL query on staging. Name the exact command you ran.
- For a fixed bug, show the run that failed before the fix and passes after it.

If you could not run something, say what and why.

## Merge danger

- **Two-way door:** a revert undoes it. Most code changes are two-way.
- **One-way door:** a revert does not undo it. Examples are a production migration, deleted data, a renamed env var or route, and a sent message.

For the blast radius, name what can break: layout shifts, broken callers, mobile layouts, jobs that read a changed table. Then list every app or job that redeploys on merge.

In the apps monorepo, ask the Vercel ignore script which apps the branch rebuilds. Each app it prints redeploys on merge:

```bash
files=$(git diff --name-only origin/main...HEAD)
grep -ho 'vercel-ignore-build.sh [^"]*' apps/*/vercel.json | cut -d' ' -f2 | while read -r app; do
  VERCEL_IGNORE_FILES="$files" bash tools/vercel-ignore-build.sh "$app" >/dev/null 2>&1 || echo "$app"
done
```

In `twd-argus-engine`, a merge to main deploys the changed jobs through the WebNX runner. Name those jobs.
