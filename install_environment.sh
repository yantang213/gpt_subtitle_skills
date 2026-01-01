#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

detect_shell_rc() {
  local shell_name rc_file
  shell_name="$(basename "${SHELL:-}")"
  case "$shell_name" in
    bash)
      rc_file="$HOME/.bashrc"
      ;;
    zsh)
      rc_file="$HOME/.zshrc"
      ;;
    *)
      rc_file="$HOME/.profile"
      ;;
  esac
  printf "%s\n" "$rc_file"
}

RC_FILE="$(detect_shell_rc)"

ensure_line_in_bashrc() {
  local line="$1"
  local marker="$2"

  if [[ ! -f "$RC_FILE" ]]; then
    touch "$RC_FILE"
  fi

  if ! rg -q --fixed-strings "$marker" "$RC_FILE"; then
    {
      printf "\n"
      printf "%s\n" "$line"
    } >> "$RC_FILE"
  fi
}

alias_line="alias subtitle-codex='cd \"$PROJECT_DIR\" && codex \"What can I do with this project?\"'"
ensure_line_in_bashrc "$alias_line" "alias subtitle-codex"

printf "Enter TRANSLATION_OPEN_ROUNTER_API_KEY: "
read -r api_key
printf "\n"

if [[ -n "$api_key" ]]; then
  export_line="export TRANSLATION_OPEN_ROUNTER_API_KEY=\"$api_key\""
  ensure_line_in_bashrc "$export_line" "export TRANSLATION_OPEN_ROUNTER_API_KEY="
else
  echo "No key entered; skipping TRANSLATION_OPEN_ROUNTER_API_KEY export."
fi

# Load changes into the current environment when supported
shell_name="$(basename "${SHELL:-}")"
if [[ "$shell_name" == "bash" || "$shell_name" == "zsh" ]]; then
  # shellcheck disable=SC1090
  source "$RC_FILE"
  echo "Changes in $RC_FILE loaded."
fi

echo "Done. Alias and environment variable added to $RC_FILE."
echo "Please run:"
echo "    source $RC_FILE (or open a new terminal) to load the changes."
echo "Then you can now run this command to start the interface:"
echo "    subtitle-codex"
