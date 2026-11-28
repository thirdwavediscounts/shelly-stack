#!/bin/sh
# usage: find-transcript.sh <workspace-path> <opening-prompt-substring>
set -eu
slug=$(printf '%s' "$1" | sed 's/[^A-Za-z0-9-]/-/g')
claude_dir="$HOME/.claude/projects/$slug"
agy_dir="$HOME/.gemini/antigravity/brain"
codex_dir="$HOME/.codex/sessions"

candidates() {
  if [ -d "$claude_dir" ]; then
    ls -t "$claude_dir"/*.jsonl 2>/dev/null | head -10 || true
    ls -t "$claude_dir"/*/subagents/*.jsonl 2>/dev/null | head -10 || true
  fi
  if [ -d "$agy_dir" ]; then
    ls -t "$agy_dir"/*/.system_generated/logs/transcript.jsonl 2>/dev/null | head -20 || true
  fi
  if [ -d "$codex_dir" ]; then
    find "$codex_dir" -type f -name '*.jsonl' 2>/dev/null | head -20 || true
  fi
}

find_match() {
  needle="$1"
  candidates | while IFS= read -r f; do
    [ -f "$f" ] || continue
    case "$f" in
      *"/.system_generated/logs/transcript.jsonl")
        head -n 20 "$f" | grep -qF -- "$needle" && { printf '%s\n' "$f"; break; }
        ;;
      *)
        grep -m1 '"type":"user"' "$f" | grep -qF -- "$needle" && { printf '%s\n' "$f"; break; }
        ;;
    esac
  done
}

match=$(find_match "$2")
[ -n "$match" ] || { printf 'no transcript matched the opening prompt\n' >&2; exit 1; }
printf '%s\n' "$match"
