#!/usr/bin/env bash
# One-time install of the Mermaid renderer (Mermaid CLI) into ~/.cache/idea-to-diagram/renderer/
# (%LOCALAPPDATA%\idea-to-diagram\renderer on Windows; set IDEA_TO_DIAGRAM_HOME to choose another place).
# It lives outside the skill folder so updating the skill or plugin doesn't delete it.
# Downloads Mermaid CLI (about 450 MB on disk), plus a headless browser (about 200 MB) only if
# Chrome, Chromium or Edge isn't installed. render.py finds it there
# automatically. To remove everything later, delete that folder.
#
#   bash setup_renderer.sh               install the renderer (needs Node.js 18+)
#   bash setup_renderer.sh --with-node   also download Node.js LTS (about 50 MB download, 160 MB on disk) into the renderer folder
#                                        if it's missing. No admin rights needed.
# Everything (Node.js, Mermaid CLI, headless browser) goes inside that folder; nothing else is changed.
#   bash setup_renderer.sh --check       only report what's installed, change nothing
#   bash setup_renderer.sh --force       install the tested renderer version even if mmdc is on PATH
#
# Exit codes: 0 ok · 3 Node.js missing (re-run with --with-node, or install it yourself) · 1 other failure.
set -euo pipefail

MMDC_VERSION="12.2.0"   # bundles Mermaid 12.4.0, the version render.py loads in the HTML page
NODE_LINE="latest-v26.x" # Node.js LTS line

SKILL_DIR="$(cd "$(dirname "$0")/.." && pwd)"
if [ -n "${IDEA_TO_DIAGRAM_HOME:-}" ]; then HOME_DIR="$IDEA_TO_DIAGRAM_HOME"
elif [ -n "${LOCALAPPDATA:-}" ]; then HOME_DIR="$LOCALAPPDATA/idea-to-diagram"
else HOME_DIR="${XDG_CACHE_HOME:-$HOME/.cache}/idea-to-diagram"; fi
DEST="$HOME_DIR/renderer"
LEGACY="$SKILL_DIR/.renderer"   # where versions before 0.2 installed it
WITH_NODE=0; FORCE=0; CHECK=0
for a in "$@"; do
  case "$a" in
    --with-node) WITH_NODE=1 ;;
    --force) FORCE=1 ;;
    --check) CHECK=1 ;;
    *) echo "Unknown option: $a" >&2; exit 2 ;;
  esac
done

# A Node.js installed earlier by this script comes first.
[ -x "$DEST/node/bin/node" ] && export PATH="$DEST/node/bin:$PATH"

node_hint() {
  case "$(uname -s)" in
    Darwin) echo "  macOS:   brew install node   (or the installer from https://nodejs.org)" ;;
    Linux)  echo "  Linux:   your package manager (e.g. sudo apt install nodejs npm), or https://nodejs.org" ;;
    MINGW*|MSYS*|CYGWIN*) echo "  Windows: winget install OpenJS.NodeJS.LTS   (or the installer from https://nodejs.org)" ;;
    *)      echo "  See https://nodejs.org" ;;
  esac
  echo "  Or let this script put a private copy in the skill folder: bash $0 --with-node"
}

if [ "$CHECK" = 1 ]; then
  if command -v node >/dev/null 2>&1; then echo "Node.js: $(node --version) ($(command -v node))"; else echo "Node.js: missing"; fi
  if [ -x "$DEST/node_modules/.bin/mmdc" ]; then echo "Renderer: installed in $DEST"
  elif [ -x "$LEGACY/node_modules/.bin/mmdc" ]; then echo "Renderer: installed in $LEGACY (older location)"
  elif command -v mmdc >/dev/null 2>&1; then echo "Renderer: on PATH ($(command -v mmdc))"
  else echo "Renderer: missing"; fi
  exit 0
fi

if [ "$FORCE" = 0 ] && [ -x "$LEGACY/node_modules/.bin/mmdc" ]; then
  echo "Renderer already installed (older location): $LEGACY"; exit 0
fi
if [ "$FORCE" = 0 ] && [ -x "$DEST/node_modules/.bin/mmdc" ]; then
  echo "Renderer already installed: $DEST/node_modules/.bin/mmdc"; exit 0
fi
if [ "$FORCE" = 0 ] && command -v mmdc >/dev/null 2>&1; then
  echo "Mermaid CLI is already on PATH: $(command -v mmdc)."
  echo "This skill is tested with $MMDC_VERSION. To install that version just for this skill, run: bash $0 --force"
  exit 0
fi

install_node() {
  local os arch file base tmp
  case "$(uname -s)" in
    Darwin) os=darwin ;;
    Linux) os=linux ;;
    *) echo "Automatic Node.js download supports macOS and Linux only. Install it yourself:" >&2; node_hint >&2; exit 3 ;;
  esac
  case "$(uname -m)" in
    arm64|aarch64) arch=arm64 ;;
    x86_64|amd64) arch=x64 ;;
    *) echo "Unsupported CPU $(uname -m). Install Node.js yourself:" >&2; node_hint >&2; exit 3 ;;
  esac
  base="https://nodejs.org/dist/$NODE_LINE"
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' RETURN
  echo "Downloading Node.js LTS for $os-$arch (about 50 MB) into $DEST/node ..."
  curl -fsSL "$base/SHASUMS256.txt" -o "$tmp/SHASUMS256.txt"
  file="$(grep -oE "node-v[0-9.]+-$os-$arch\.tar\.gz" "$tmp/SHASUMS256.txt" | head -1)"
  [ -n "$file" ] || { echo "Could not find a Node.js download for $os-$arch." >&2; exit 1; }
  curl -fSL --progress-bar "$base/$file" -o "$tmp/$file"
  # Verify the download against the official checksum before unpacking it.
  (cd "$tmp" && grep " $file\$" SHASUMS256.txt | shasum -a 256 -c - >/dev/null) \
    || { echo "Checksum mismatch for $file; not installing." >&2; exit 1; }
  mkdir -p "$DEST/node"
  tar -xzf "$tmp/$file" -C "$DEST/node" --strip-components=1
  rm -rf "$DEST/node/include" "$DEST/node/share"
  export PATH="$DEST/node/bin:$PATH"
  echo "Node.js $(node --version) installed in $DEST/node"
}

if ! command -v npm >/dev/null 2>&1; then
  if [ "$WITH_NODE" = 1 ]; then
    install_node
  else
    echo "Node.js (npm) is not installed. The renderer needs it. Options:" >&2
    node_hint >&2
    exit 3
  fi
fi

mkdir -p "$DEST"
cd "$DEST"
# Keep the headless browser inside the skill folder too (render.py points Mermaid CLI at it).
export PUPPETEER_CACHE_DIR="$DEST/browsers"
[ -f package.json ] || echo '{"name": "idea-to-diagram-renderer", "private": true}' > package.json
# Skip puppeteer's automatic download (full Chrome plus headless shell, about 580 MB); the step
# below fetches only what is needed.
PUPPETEER_SKIP_DOWNLOAD=true npm install --no-fund --no-audit --save-exact "@mermaid-js/mermaid-cli@$MMDC_VERSION"
# Mermaid CLI draws with a headless browser. If Chrome, Chromium or Edge is installed, render.py uses
# it and nothing more is downloaded. Otherwise fetch chrome-headless-shell (about 200 MB). This is done
# explicitly because newer npm versions may skip puppeteer's own download step.
has_browser=0
for b in "/Applications/Google Chrome.app" "/Applications/Chromium.app" "/Applications/Microsoft Edge.app" \
         /usr/bin/google-chrome /usr/bin/google-chrome-stable /usr/bin/chromium /usr/bin/chromium-browser \
         "/c/Program Files/Google/Chrome/Application/chrome.exe" "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"; do
  [ -e "$b" ] && { has_browser=1; echo "Using installed browser: $b"; break; }
done
if [ "$has_browser" = 0 ]; then
  echo "No Chrome/Chromium/Edge found; downloading a headless browser (about 200 MB) into $DEST/browsers ..."
  ./node_modules/.bin/puppeteer browsers install chrome-headless-shell \
    || echo "note: headless browser download failed; install Google Chrome and render.py will use it." >&2
fi
echo "Installed: $DEST/node_modules/.bin/mmdc"
