#!/usr/bin/env bash
# Official upstream binary; do not vendor it in Git. Reuse an existing verified archive.
set -euo pipefail
cd "$(dirname "$0")/.."
[[ "$(uname -s)" == Linux && "$(uname -m)" == x86_64 ]] || { echo 'Use the official platform-specific OIDN release instead.' >&2; exit 1; }
base=tools/oidn
release=oidn-2.3.3.x86_64.linux
archive="$base/oidn-2.3.3.tar.gz"
url="https://github.com/RenderKit/oidn/releases/download/v2.3.3/$release.tar.gz"
sha=3c385230d9e6f63527ba72f2229594dbac5051674219d72e0044b5d0b841796f
mkdir -p "$base"
if [[ ! -f "$archive" ]]; then
  curl -fL --retry 2 --connect-timeout 15 -o "$archive.part" "$url"
  printf '%s  %s\n' "$sha" "$archive.part" | sha256sum -c -
  mv "$archive.part" "$archive"
fi
printf '%s  %s\n' "$sha" "$archive" | sha256sum -c -
if [[ ! -x "$base/$release/bin/oidnDenoise" ]]; then
  tar -xzf "$archive" -C "$base"
fi
"$base/$release/bin/oidnDenoise" --help
echo "OIDN executable: $base/$release/bin/oidnDenoise"
