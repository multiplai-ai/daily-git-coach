#!/usr/bin/env bash
set -euo pipefail

MODE="both"
case "${1:-}" in
  ""|--both) MODE="both" ;;
  --codex) MODE="codex" ;;
  --claude) MODE="claude" ;;
  *) echo "Usage: $0 [--both|--codex|--claude]" >&2; exit 2 ;;
esac

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
SOURCE="$REPO_DIR/skills/daily-git-coach"

install_link() {
  local parent="$1"
  local target="$parent/daily-git-coach"
  mkdir -p "$parent"
  if [[ -L "$target" && "$(realpath "$target")" == "$SOURCE" ]]; then
    echo "Already installed: $target"
    return
  fi
  if [[ -e "$target" || -L "$target" ]]; then
    echo "Refusing to replace existing path: $target" >&2
    echo "Move or remove it intentionally, then run the installer again." >&2
    exit 1
  fi
  ln -s "$SOURCE" "$target"
  echo "Installed: $target -> $SOURCE"
}

[[ "$MODE" == "both" || "$MODE" == "codex" ]] && install_link "$HOME/.agents/skills"
[[ "$MODE" == "both" || "$MODE" == "claude" ]] && install_link "$HOME/.claude/skills"
echo "Done. Restart your coding assistant if the skill does not appear immediately."
