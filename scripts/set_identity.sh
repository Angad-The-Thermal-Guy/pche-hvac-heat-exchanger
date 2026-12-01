#!/usr/bin/env bash
# Usage: scripts/set_identity.sh YOUR-GITHUB-USERNAME "Your Surname"
# Replaces the placeholders in badges, links, the Colab bootstrap and CITATION.cff.
set -euo pipefail
user="${1:?github username}"; surname="${2:?surname}"
files=$(grep -rl "REPLACE-" --exclude-dir=.git --exclude=set_identity.sh . || true)
for f in $files; do
  sed -i "s/REPLACE-USER/${user}/g; s/REPLACE-WITH-SURNAME/${surname}/g" "$f"
done
echo "Updated: $files"
