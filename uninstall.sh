#!/usr/bin/env bash
set -euo pipefail

SOURCE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)/skills/daily-git-coach"
for target in "$HOME/.agents/skills/daily-git-coach" "$HOME/.claude/skills/daily-git-coach"; do
  if [[ -L "$target" && "$(realpath "$target")" == "$SOURCE" ]]; then
    rm "$target"
    echo "Removed: $target"
  elif [[ -e "$target" || -L "$target" ]]; then
    echo "Left unrelated path untouched: $target"
  fi
done
