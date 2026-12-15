#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
dest="$PWD/dist/mac"
app="$dest/Nivra.app"
mkdir -p "$app/Contents/"{MacOS,Resources} "$dest/setup"/{core,scripts,macos}
cp macos/Info.plist "$app/Contents/"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir "$tmp/Flight.iconset"
(cd "$tmp" && swift "$OLDPWD/macos/Icon.swift")
for size in 16 32 128 256 512; do
  for scale in 1 2; do
    suffix=""
    if [[ $scale == 2 ]]; then suffix="@2x"; fi
    sips -z $((size*scale)) $((size*scale)) "$tmp/icon.png" --out "$tmp/Flight.iconset/icon_${size}x${size}${suffix}.png" >/dev/null
  done
done
iconutil -c icns "$tmp/Flight.iconset" -o "$app/Contents/Resources/Flight.icns"
swiftc -swift-version 5 -parse-as-library macos/{Nivra,Chat,State,Attachments}.swift -o "$app/Contents/MacOS/Nivra"
swiftc -O macos/Read41.swift -o "$dest/setup/core/reader41"
codesign --force --sign - "$dest/setup/core/reader41"
codesign --force --sign - "$app"
codesign --verify --strict "$app"
cp core/*.py core/*.sb "$dest/setup/core/"
cp macos/*.txt macos/models.json "$dest/setup/macos/"
cp scripts/setup_mac.py "$dest/setup/scripts/"
cp LICENSE NOTICE THIRD_PARTY.md "$dest/"
cp macos/Install.command "$dest/"
chmod +x "$dest/Install.command"
(cd "$dest" && /usr/bin/ditto -c -k --norsrc --noextattr . ../Nivra-1.0.0-macOS-arm64.zip)
