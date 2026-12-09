#!/usr/bin/env bash
# Install this skill for every AI coding agent found on this computer (Agent Skills / SKILL.md standard).
# Usage:  bash install.sh            -> personal install (all your projects)
#         bash install.sh --project  -> install into the current project folder only
# The real copy goes to ~/.agents/skills (shared, vendor-neutral); each agent's own folder gets a symlink.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
NAME="whiteboard-lecture-video"

if [ "${1:-}" = "--project" ]; then
  BASE="$PWD"
  MAIN="$BASE/.agents/skills"
  TARGETS=(".claude/skills")   # Codex, Gemini CLI, Copilot, Cursor read .agents/skills; Claude Code reads .claude/skills
else
  BASE="$HOME"
  MAIN="$HOME/.agents/skills"
  TARGETS=(".claude/skills" ".cursor/skills")   # Codex, Gemini CLI and Copilot CLI already read ~/.agents/skills
                                                # (linking into their own folders too would show the skill twice)
fi

mkdir -p "$MAIN"
if [ "$SRC" != "$MAIN/$NAME" ]; then
  rm -rf "$MAIN/$NAME"
  cp -R "$SRC" "$MAIN/$NAME"
fi
echo "installed: $MAIN/$NAME   (shared folder read by Codex, Gemini CLI, GitHub Copilot, Cursor, Amp, Cline, ...)"

for t in "${TARGETS[@]}"; do
  parent="$BASE/${t%/skills}"
  # personal install: only link agents that exist here; project install: always add .claude + .github
  if [ -d "$parent" ] || [ "${1:-}" = "--project" ]; then
    mkdir -p "$BASE/$t"
    if [ ! -e "$BASE/$t/$NAME" ]; then
      ln -s "$MAIN/$NAME" "$BASE/$t/$NAME" 2>/dev/null || cp -R "$MAIN/$NAME" "$BASE/$t/$NAME"
      echo "linked:    $BASE/$t/$NAME"
    else
      echo "exists:    $BASE/$t/$NAME"
    fi
  fi
done
echo "Done. Restart your agent (or open a new session) so it picks up the skill."
