#!/usr/bin/env bash
set -eu
KIT=$(cd "$(dirname "$0")" && pwd)
mkdir -p ~/.claude/hooks
cp "$KIT"/hooks/* ~/.claude/hooks/
rm -f ~/.claude/hooks/infisical-env.mjs
chmod +x ~/.claude/hooks/*.sh
node "$KIT/register-hooks.mjs"
echo "cloud-kit: hooks installed"
