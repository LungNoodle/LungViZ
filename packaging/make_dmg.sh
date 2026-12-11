#!/bin/bash
# Wrap dist/LungViZ.app in a drag-to-Applications disk image.
#
# Usage: packaging/make_dmg.sh <path/to/LungViZ.app> <output.dmg>
#
# Uses create-dmg (brew install create-dmg) for the familiar window with an
# Applications shortcut. Without create-dmg, falls back to a plain hdiutil
# image that still contains the Applications shortcut.
set -euo pipefail

APP_PATH=$1
DMG_PATH=$2
HERE=$(cd "$(dirname "$0")" && pwd)
VOLUME_ICON="$HERE/icons/lungviz.icns"

STAGING=$(mktemp -d)
trap 'rm -rf "$STAGING"' EXIT
# ditto keeps the bundle's symlinks and code signature intact.
ditto "$APP_PATH" "$STAGING/LungViZ.app"
rm -f "$DMG_PATH"

if command -v create-dmg >/dev/null 2>&1; then
    create_dmg() {
        create-dmg \
            --volname "LungViZ" \
            --volicon "$VOLUME_ICON" \
            --window-pos 200 120 \
            --window-size 600 380 \
            --icon-size 110 \
            --icon "LungViZ.app" 160 180 \
            --hide-extension "LungViZ.app" \
            --app-drop-link 440 180 \
            "$@" \
            "$DMG_PATH" \
            "$STAGING"
    }
    # The Finder window layout is scripted through AppleScript, which can
    # time out on headless build machines. Retry without the layout step.
    if ! create_dmg; then
        echo "create-dmg window layout failed; retrying without it" >&2
        rm -f "$DMG_PATH"
        create_dmg --skip-jenkins
    fi
else
    ln -s /Applications "$STAGING/Applications"
    hdiutil create -volname "LungViZ" -srcfolder "$STAGING" -ov -format UDZO "$DMG_PATH"
fi

echo "Created $DMG_PATH"
