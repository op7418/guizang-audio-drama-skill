#!/usr/bin/env bash
# Check (and optionally install) everything the guizang-audio-drama-skill workflow needs.
#
#   bash check_env.sh                      # report only, changes nothing
#   bash check_env.sh --install-dreamina   # also run the official Dreamina (即梦) CLI installer
#   bash check_env.sh --install-pillow     # also `pip install --user pillow`
#
# Only pass an --install-* flag after the user agreed to it: installing changes their machine.
set -uo pipefail

INSTALL_DREAMINA=false
INSTALL_PILLOW=false
for a in "$@"; do
  case "$a" in
    --install-dreamina) INSTALL_DREAMINA=true ;;
    --install-pillow) INSTALL_PILLOW=true ;;
    *) echo "unknown flag: $a" >&2; exit 2 ;;
  esac
done

ok() { printf '  [ok]   %s\n' "$*"; }
bad() { printf '  [MISS] %s\n' "$*"; MISSING=$((MISSING + 1)); }
MISSING=0

echo "== tools"
if command -v node >/dev/null; then
  v=$(node -v | sed 's/^v//; s/\..*//')
  [ "$v" -ge 22 ] && ok "node $(node -v)" || bad "node $(node -v) (HyperFrames needs 22+)"
else bad "node (install Node.js 22+)"; fi
command -v ffmpeg >/dev/null && ok "ffmpeg" || bad "ffmpeg (brew install ffmpeg)"
command -v ffprobe >/dev/null && ok "ffprobe" || bad "ffprobe"
if command -v python3 >/dev/null; then
  ok "python3 $(python3 -V 2>&1 | cut -d' ' -f2)"
  if python3 -c "import PIL" 2>/dev/null; then ok "Pillow"
  elif $INSTALL_PILLOW; then python3 -m pip install --user pillow && ok "Pillow (installed)" || bad "Pillow install failed"
  else bad "Pillow (python3 -m pip install --user pillow)"; fi
else bad "python3"; fi

echo "== transcription (char-level timestamps)"
if command -v whisper-cli >/dev/null; then ok "whisper-cli"; else bad "whisper-cli (brew install whisper-cpp)"; fi
MODEL="${WHISPER_MODEL:-}"
if [ -z "$MODEL" ]; then
  for c in "$HOME/Library/Application Support/Memo/models/ggml-large-v3.bin" \
           "$HOME/.cache/whisper/ggml-large-v3.bin" "$HOME/models/ggml-large-v3.bin" \
           /opt/homebrew/share/whisper-cpp/ggml-large-v3.bin; do
    [ -f "$c" ] && MODEL="$c" && break
  done
fi
if [ -n "$MODEL" ] && [ -f "$MODEL" ]; then ok "whisper model: $MODEL  (export WHISPER_MODEL to override)"
else bad "ggml-large-v3.bin not found: download it and export WHISPER_MODEL=/path/ggml-large-v3.bin"; fi

echo "== HyperFrames"
if command -v npx >/dev/null && npx --yes hyperframes --version >/dev/null 2>&1; then ok "hyperframes $(npx --yes hyperframes --version 2>/dev/null | tail -1)"
else bad "hyperframes CLI (npx hyperframes; needs network the first time)"; fi

echo "== Dreamina (即梦) canvas CLI"
if ! command -v dreamina-canvas >/dev/null; then
  if $INSTALL_DREAMINA; then
    case "$(uname -s)" in
      Darwin|Linux) curl -fsSL https://jimeng.jianying.com/canvas-cli/install.sh | bash ;;
      MINGW*|MSYS*|CYGWIN*) powershell -NoProfile -Command "irm https://jimeng.jianying.com/canvas-cli/install.ps1 | iex" ;;
      *) echo "unsupported OS for the installer" >&2 ;;
    esac
    export PATH="$HOME/.local/bin:$HOME/bin:$PATH"
  fi
fi
if command -v dreamina-canvas >/dev/null; then
  ok "dreamina-canvas $(dreamina-canvas version --format json 2>/dev/null | python3 -c 'import json,sys;print(json.load(sys.stdin)["data"]["version"])' 2>/dev/null)"
  st=$(dreamina-canvas auth status --format json 2>/dev/null)
  if echo "$st" | grep -q '"loggedIn":true'; then
    ok "logged in, expires $(echo "$st" | python3 -c 'import json,sys;print(json.load(sys.stdin)["data"].get("expiresAt"))')"
  else bad "not logged in: dreamina-canvas auth login (then auth wait); see the dreamina-canvas-cli skill"; fi
else
  bad "dreamina-canvas not installed. Official installer (China build):
           macOS/Linux:  curl -fsSL https://jimeng.jianying.com/canvas-cli/install.sh | bash
           Windows PS:   irm https://jimeng.jianying.com/canvas-cli/install.ps1 | iex
         It installs to ~/.local/bin and drops the dreamina-canvas-cli skill in ~/.agents/skills.
         International accounts: start from dreamina.capcut.com/ai-tool/install.
         Re-run this script with --install-dreamina once the user agrees."
fi

echo "== Chinese fonts (captions must not show tofu)"
if command -v fc-list >/dev/null; then
  FONTS="$(fc-list : family 2>/dev/null)"
  for f in "Songti SC" "PingFang SC" "Hiragino Sans GB" "Noto Sans CJK SC" "Source Han Sans SC"; do
    case "$FONTS" in *"$f"*) ok "font: $f" ;; esac
  done
else echo "  (fc-list missing: check fonts from a snapshot instead)"; fi

echo
[ "$MISSING" -eq 0 ] && echo "all good" || echo "$MISSING item(s) missing"
exit 0
