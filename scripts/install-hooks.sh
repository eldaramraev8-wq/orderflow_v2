#!/bin/sh
set -eu
ROOT=$(git rev-parse --show-toplevel)
mkdir -p "$ROOT/.git/hooks"
cp "$ROOT/scripts/pre-commit" "$ROOT/.git/hooks/pre-commit"
chmod +x "$ROOT/.git/hooks/pre-commit"
printf '%s\n' 'Pre-commit hook installed.'
