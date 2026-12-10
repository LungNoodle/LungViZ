#!/bin/sh
# Add LungViZ to the application menu and dock of a Linux desktop.
#
# Run this once from the extracted LungViZ folder:
#     ./install-desktop-entry.sh
# Run it again after moving the folder. Remove the entry with:
#     ./install-desktop-entry.sh --uninstall
set -eu

APP_DIR=$(cd "$(dirname "$0")" && pwd)
DATA_HOME=${XDG_DATA_HOME:-"$HOME/.local/share"}
DESKTOP_FILE="$DATA_HOME/applications/lungviz.desktop"
ICON_DIR="$DATA_HOME/icons/hicolor/512x512/apps"

if [ "${1:-}" = "--uninstall" ]; then
    rm -f "$DESKTOP_FILE" "$ICON_DIR/lungviz.png"
    echo "Removed the LungViZ menu entry."
    exit 0
fi

ICON_SOURCE=$(find "$APP_DIR/_internal" -path "*LungViZ/resources/lungviz.png" | head -n 1)
mkdir -p "$DATA_HOME/applications" "$ICON_DIR"
if [ -n "$ICON_SOURCE" ]; then
    cp "$ICON_SOURCE" "$ICON_DIR/lungviz.png"
fi

cat > "$DESKTOP_FILE" <<DESKTOP
[Desktop Entry]
Type=Application
Name=LungViZ
GenericName=Lung model viewer
Comment=Inspect airway meshes, surfaces and CT volumes
Exec="$APP_DIR/LungViZ" %F
Icon=lungviz
Terminal=false
Categories=Science;Graphics;Viewer;
StartupWMClass=LungViZ
DESKTOP

command -v update-desktop-database >/dev/null 2>&1 && \
    update-desktop-database "$DATA_HOME/applications" >/dev/null 2>&1 || true
command -v gtk-update-icon-cache >/dev/null 2>&1 && \
    gtk-update-icon-cache -q -t "$DATA_HOME/icons/hicolor" >/dev/null 2>&1 || true

echo "LungViZ was added to your applications menu."
