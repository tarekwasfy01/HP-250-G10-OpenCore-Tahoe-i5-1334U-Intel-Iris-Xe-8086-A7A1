#!/bin/bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$ROOT/.." && pwd)"
OUT="${1:-$REPO/packages/HP250-Graphics-Installer-Tools-20261203.pkg}"
WORK="$(mktemp -d /private/tmp/HP250-TOOLS-PKG.XXXXXX)"
trap 'rm -rf "$WORK"' EXIT
INSTALL_ROOT="$WORK/root/Library/Application Support/HP250Graphics/Tools"
SCRIPTS="$WORK/scripts"
mkdir -p "$INSTALL_ROOT" "$SCRIPTS"
for name in build_local.py README.md modules.json preinstall postinstall stack_runtime.py; do
  cp "$ROOT/$name" "$INSTALL_ROOT/$name"
done
cp -R "$ROOT/Licenses" "$INSTALL_ROOT/Licenses"
cp "$ROOT/preinstall" "$ROOT/postinstall" "$SCRIPTS/"
chmod 755 "$SCRIPTS/preinstall" "$SCRIPTS/postinstall"
mkdir -p "$(dirname "$OUT")"
/usr/bin/pkgbuild --root "$WORK/root" --scripts "$SCRIPTS" \
  --identifier local.hp250.graphics.installertools --version 2026.12.03 \
  --install-location / "$OUT"
echo "Built version-independent installer tools package: $OUT"
echo "No macOS build-number gate; the full stack payload still requires exact source hashes and valid code signatures."
