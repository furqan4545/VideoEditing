#!/bin/bash
# Build three.js (r180) + the addons the film engine uses into one classic script, once per Mac: ~/.cache/film3d/three.film.js
# (Chrome blocks ES modules under file://, which is how the renderer opens a film.)
set -euo pipefail
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; C="$HOME/.cache/film3d"; export PATH="$HOME/.local/bin:/opt/homebrew/bin:$PATH"
[ -s "$C/three.film.js" ] && [ "${1:-}" != "--force" ] && { echo "three bundle ready: $C/three.film.js"; exit 0; }
mkdir -p "$C" && cd "$C" && cp "$SKILL/kit/three-entry.js" entry.js && echo '{ "name": "film3d-vendor", "private": true, "version": "1.0.0" }' > package.json
npm install --silent three@0.180.0 esbuild@0.25.10
./node_modules/.bin/esbuild entry.js --bundle --format=iife --minify --outfile=three.film.js >/dev/null 2>&1
echo "built $C/three.film.js ($(wc -c < three.film.js) bytes)"
