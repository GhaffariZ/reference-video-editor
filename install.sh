#!/usr/bin/env bash
set -euo pipefail

TARGET="${1:-all}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_NAME="reference-video-editor"
LEGACY_NAME="editing-ceremony-teasers"
SRC="${SCRIPT_DIR}/skills/${SKILL_NAME}"

if [[ ! -f "${SRC}/SKILL.md" ]]; then
  echo "Error: SKILL.md not found at ${SRC}" >&2
  exit 1
fi

install_to() {
  local label="$1"
  local root="$2"
  local dest="${root}/${SKILL_NAME}"
  local legacy="${root}/${LEGACY_NAME}"
  mkdir -p "${root}"
  if [[ -d "${legacy}" ]]; then
    rm -rf "${legacy}"
    echo "Removed legacy [${label}] -> ${legacy}"
  fi
  rm -rf "${dest}"
  cp -R "${SRC}" "${dest}"
  echo "Installed [${label}] -> ${dest}"
}

case "${TARGET}" in
  all)
    install_to "antigravity/.agents" "${HOME}/.agents/skills"
    install_to "claude"              "${HOME}/.claude/skills"
    install_to "codex"               "${HOME}/.codex/skills"
    install_to "gemini"              "${HOME}/.gemini/skills"
    install_to "cursor"              "${HOME}/.cursor/skills"
    install_to "windsurf"            "${HOME}/.codeium/windsurf/skills"
    ;;
  antigravity) install_to "antigravity" "${HOME}/.agents/skills" ;;
  claude)      install_to "claude"      "${HOME}/.claude/skills" ;;
  codex)       install_to "codex"       "${HOME}/.codex/skills" ;;
  gemini)      install_to "gemini"      "${HOME}/.gemini/skills" ;;
  cursor)      install_to "cursor"      "${HOME}/.cursor/skills" ;;
  windsurf)    install_to "windsurf"    "${HOME}/.codeium/windsurf/skills" ;;
  project)     install_to "project"     "$(pwd)/.agents/skills" ;;
  *)
    echo "Usage: $0 [all|antigravity|claude|codex|gemini|cursor|windsurf|project]" >&2
    exit 1
    ;;
esac
