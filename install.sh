#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-all}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="${SCRIPT_DIR}/skills/editing-ceremony-teasers"

if [[ ! -f "${SRC}/SKILL.md" ]]; then
  echo "Error: SKILL.md not found at ${SRC}" >&2
  exit 1
fi

install_to() {
  local label="$1"
  local dest="$2"
  mkdir -p "$(dirname "${dest}")"
  rm -rf "${dest}"
  cp -R "${SRC}" "${dest}"
  echo "Installed [${label}] -> ${dest}"
}

case "${TARGET}" in
  all)
    install_to "antigravity/.agents" "${HOME}/.agents/skills/editing-ceremony-teasers"
    install_to "claude"              "${HOME}/.claude/skills/editing-ceremony-teasers"
    install_to "codex"               "${HOME}/.codex/skills/editing-ceremony-teasers"
    install_to "gemini"              "${HOME}/.gemini/skills/editing-ceremony-teasers"
    install_to "cursor"              "${HOME}/.cursor/skills/editing-ceremony-teasers"
    install_to "windsurf"            "${HOME}/.codeium/windsurf/skills/editing-ceremony-teasers"
    ;;
  antigravity) install_to "antigravity" "${HOME}/.agents/skills/editing-ceremony-teasers" ;;
  claude)      install_to "claude"      "${HOME}/.claude/skills/editing-ceremony-teasers" ;;
  codex)       install_to "codex"       "${HOME}/.codex/skills/editing-ceremony-teasers" ;;
  gemini)      install_to "gemini"      "${HOME}/.gemini/skills/editing-ceremony-teasers" ;;
  cursor)      install_to "cursor"      "${HOME}/.cursor/skills/editing-ceremony-teasers" ;;
  windsurf)    install_to "windsurf"    "${HOME}/.codeium/windsurf/skills/editing-ceremony-teasers" ;;
  project)     install_to "project"     "$(pwd)/.agents/skills/editing-ceremony-teasers" ;;
  *)
    echo "Usage: $0 [all|antigravity|claude|codex|gemini|cursor|windsurf|project]" >&2
    exit 1
    ;;
esac
