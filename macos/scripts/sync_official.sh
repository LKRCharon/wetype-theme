#!/bin/bash
# Capture a new official installation without touching an existing source.
set -euo pipefail
installed="${1:?installed bundle required}"
work="${2:?work directory required}"
config="${3:?configuration required}"
scripts="$(cd "$(dirname "$0")" && pwd)"
info="$installed/Contents/Info.plist"
build=$(/usr/bin/plutil -extract CFBundleVersion raw -o - "$info")
[[ "$build" =~ ^[0-9]+$ && -d "$work" && -f "$config" ]] || exit 2
/usr/bin/codesign --verify --strict --deep -R='anchor apple generic and identifier "com.tencent.inputmethod.wetype" and certificate leaf[subject.OU] = "88L2Q4487U"' "$installed"
dest="$work/WeType-official-$build.app"
tmp=$(/usr/bin/mktemp -d "$work/.import.XXXXXX")
trap '/bin/rm -rf "$tmp"' EXIT
/bin/cp -cRp "$installed" "$tmp/WeType.app"
/bin/bash "$scripts/verify_official_wetype.sh" "$tmp/WeType.app"
[[ "$(/usr/bin/plutil -extract CFBundleVersion raw -o - "$tmp/WeType.app/Contents/Info.plist")" == "$build" ]] || exit 1
if [[ -e "$dest" || -L "$dest" ]]; then
    [[ ! -L "$dest" ]] || exit 1
    /bin/bash "$scripts/verify_official_wetype.sh" "$dest"
else
    /bin/mv "$tmp/WeType.app" "$dest"
fi
# Keep the original config until the new source passes every check.
edit=$(/usr/bin/mktemp "$config.XXXXXX")
trap '/bin/rm -rf "$tmp"; /bin/rm -f "$edit"' EXIT
/bin/cat "$config" > "$edit"
/usr/bin/plutil -replace officialBundle -string "$dest" "$edit"
/bin/mv -f "$edit" "$config"
echo "Using verified official source for build $build."
