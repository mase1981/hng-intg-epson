#!/bin/bash
# Cross build for the Hub (MIPS32 uClibc, platform v4-time64): BearSSL stub with the Hub's export list, the plugin, the archive.
#   BEARSSL_DIR     BearSSL sources (required)
#   PLUGINS_ROOT    a harmony-ng-plugins checkout, for common/ and the export list (default: next to this repo)
#   CC              the cross compiler (default mips-buildroot-linux-uclibc-gcc, from PATH)
#   OUT             build output (default build/)
set -eu

ROOT=$(cd "$(dirname "$0")/.." && pwd)
PLUGINS_ROOT="${PLUGINS_ROOT:-$(cd "$ROOT/.." && pwd)/harmony-ng-plugins}"
BEARSSL_DIR="${BEARSSL_DIR:?set BEARSSL_DIR to the BearSSL source tree}"
CC="${CC:-mips-buildroot-linux-uclibc-gcc}"
AR="${AR:-${CC%gcc}ar}"
STRIP="${STRIP:-${CC%gcc}strip}"
OUT="${OUT:-$ROOT/build}"
ID=epson-projector
BIN=epson_projector

VERSION=$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1], encoding="utf-8-sig"))["version"])' "$ROOT/manifest.json")
rm -rf "$OUT"
mkdir -p "$OUT/obj" "$OUT/so" "$OUT/pkg/bin"

(
    cd "$OUT/obj"
    find "$BEARSSL_DIR/src" -name '*.c' ! -name 'brssl.c' ! -name 'test_*.c' -print0 | xargs -0 -n 24 -P "$(nproc)" \
        $CC -Os -fPIC -ffunction-sections -fdata-sections -I"$BEARSSL_DIR/inc" -I"$BEARSSL_DIR/src" -c
    $AR rcs "$OUT/libbearssl.a" ./*.o
)
{ echo "{ global:"; grep -v '^#' "$PLUGINS_ROOT/scripts/bearssl_exports.txt" | sed '/^$/d; s/$/;/'; echo "local: *; };"; } > "$OUT/so/exports.map"
$CC -shared -s -Wl,--gc-sections -Wl,--version-script="$OUT/so/exports.map" -Wl,-soname,libbearssl.so.0 \
    -o "$OUT/so/libbearssl.so.0" -Wl,--whole-archive "$OUT/libbearssl.a" -Wl,--no-whole-archive

$CC -Wall -Wextra -Wformat=2 -Os -s -no-pie -Wl,-z,max-page-size=4096 -ffunction-sections -fdata-sections -Wl,--gc-sections \
    -I"$PLUGINS_ROOT/common" -I"$ROOT/src" -I"$BEARSSL_DIR/inc" \
    "$ROOT/src/$BIN.c" -o "$OUT/pkg/bin/$BIN" -L"$OUT/so" -l:libbearssl.so.0
$STRIP "$OUT/pkg/bin/$BIN"
cp "$ROOT/manifest.json" "$OUT/pkg/manifest.json"

ARCHIVE="$OUT/$ID-v$VERSION-plugin-v4-time64.tar.gz"
tar -czf "$ARCHIVE" -C "$OUT/pkg" manifest.json bin
(cd "$OUT" && sha256sum "$(basename "$ARCHIVE")" > "$(basename "$ARCHIVE").sha256")
ls -l "$OUT/pkg/bin/$BIN" "$ARCHIVE"
cat "$ARCHIVE.sha256"
