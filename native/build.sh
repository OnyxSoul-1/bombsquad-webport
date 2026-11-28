#!/usr/bin/env bash
# PORT BY ONYX$OUL-1
# Rebuild the original game, not a JS scene reconstruction. Linux build host.
# Prereqs: git, curl, tar, perl, pkg-config, cmake, ninja, make, GNU patch,
# activated Emscripten 5.0.3, native CPython 3.14.2 with venv/pip (or uv).
set -euo pipefail
W=$(cd "$(dirname "$0")" && pwd); B=${BA_BUILD_ROOT:-$W/.cache/web-build}; mkdir -p "$B"; B=$(cd "$B" && pwd)
PIN=4284632d831dc16512f1cb806084dec7e8f5bd70
PY=${BUILD_PYTHON:-python3.14}; PY=$("$PY" -c 'import sys; assert sys.version_info[:3]==(3,14,2);print(sys.executable)'); J=${JOBS:-2}
command -v emcc >/dev/null; emcc --version | head -1 | grep '5\.0\.3' >/dev/null
fetch(){ local url=$1 out=$2 sum=$3; if ! test -f "$out"; then curl -fL --retry 2 "$url" -o "$out.tmp"; mv "$out.tmp" "$out"; fi; printf '%s  %s\n' "$sum" "$out" | sha256sum -c -; }
cd "$B"
if [[ ! -f fork.tgz && -f "$W/upstream/ballistica-4284632.tar.gz" ]]; then cp "$W/upstream/ballistica-4284632.tar.gz" fork.tgz; fi
fetch "https://codeload.github.com/OnyxSoul-1/ballistica/tar.gz/$PIN" fork.tgz 72a22aba551c5ef0fe8e7654536ed10c252d8eb8bd246bc87ae86fe46e264ca5
fetch https://www.python.org/ftp/python/3.14.2/Python-3.14.2.tar.xz python.tar.xz ce543ab854bc256b61b71e9b27f831ffd1bfd60a479d639f8be7f9757cf573e9
fetch https://codeload.github.com/facebook/zstd/tar.gz/refs/tags/v1.5.7 zstd.tgz 37d7284556b20954e56e1ca85b80226768902e2edabd3b649e9e72c0c9012ee3
if ! test -f "$B/ballistica/.web4-patched"; then mkdir -p ballistica; tar xf fork.tgz --strip-components=1 -C ballistica; (cd ballistica && patch -p1 < "$W/ballistica-web.patch" && patch -p1 < "$W/local-modes.patch" && patch -p1 < "$W/party-input.patch" && patch -p1 < "$W/../game/party-runtime.patch"); touch ballistica/.web4-patched; fi
if ! test -f "$B/Python-3.14.2/.web4-patched"; then tar xf python.tar.xz; (cd Python-3.14.2 && patch -p1 < "$W/cpython-embed.patch"); touch Python-3.14.2/.web4-patched; fi
if ! test -d zstd-1.5.7; then tar xf zstd.tgz; fi
export BA_SOURCE="$B/ballistica"; P="$B/Python-3.14.2"; PB="$B/python-target"; Z="$B/zstd-1.5.7/lib"
if ! test -f toolvenv/bin/python; then "$PY" -m venv toolvenv; fi
if command -v uv >/dev/null; then uv pip install --python "$B/toolvenv/bin/python" -r "$W/build-requirements.txt"; else "$B/toolvenv/bin/python" -m pip install -r "$W/build-requirements.txt"; fi
make -C "$BA_SOURCE/src/codegen" -j"$J" PCOMMAND="$B/toolvenv/bin/python $W/codegen_web.py"
emmake make -C "$Z" -j"$J" libzstd.a CFLAGS='-O1 -g0 -pthread' ZSTD_LEGACY_SUPPORT=0 ZSTD_LIB_DEPRECATED=0 ZSTD_LIB_DICTBUILDER=1
# Fetch/build SDK ports BEFORE compiling the engine; their headers are used
# by individual original game translation units, not just the final link.
printf 'int ba_ports_prepared;\n' > deps.c
emcc -pthread -sUSE_SDL=3 -sUSE_OGG=1 -sUSE_VORBIS=1 -sUSE_ZLIB=1 -sUSE_BZIP2=1 -c deps.c -o deps.o
mkdir -p "$PB"; cd "$PB"
if ! test -f Makefile; then
 CONFIG_SITE="$P/Tools/wasm/emscripten/config.site-wasm32-emscripten" OPT='-O0 -g0' emconfigure "$P/configure" --host=wasm32-unknown-emscripten --build="$(sh "$P/config.guess")" --with-build-python="$PY" --enable-wasm-pthreads --disable-shared --disable-ipv6 --without-ensurepip --prefix=/python 'CFLAGS=-O0 -g0 -pthread -DPY_CALL_TRAMPOLINE -DBA_EMBEDDED_SYNC_IO -sUSE_ZLIB=1' 'LDFLAGS=-pthread -sUSE_ZLIB=1'
fi
printf '_zstd _zstd/_zstdmodule.c _zstd/zstddict.c _zstd/compressor.c _zstd/decompressor.c -I%s\n' "$Z" > Modules/Setup.local
make -j"$J" libpython3.14.a
# At -O0 the giant eval loop can exhaust a JS engine's native stack when
# Python imports several real application packages. Optimize this TU.
rm -f Python/ceval.o; make -j"$J" libpython3.14.a CFLAGS='-O2 -g0 -DBA_EMBEDDED_SYNC_IO'
cd "$B"; emcmake cmake -G Ninja -S "$BA_SOURCE/ballisticakit-cmake" -B "$B/app" -DCMAKE_BUILD_TYPE=Release '-DCMAKE_C_FLAGS_RELEASE=-O1 -g0 -DNDEBUG' '-DCMAKE_CXX_FLAGS_RELEASE=-O1 -g0 -DNDEBUG' -DBA_WEB_PORT="$W" -DBA_WEB_PYTHON_SRC="$P" -DBA_WEB_PYTHON_BUILD="$PB" -DBA_WEB_ZSTD_LIBRARY="$Z/libzstd.a"
cmake --build "$B/app" --target ballisticakitbin -j"$J"; mkdir -p "$B/rebuilt"; cp "$B/app"/ballisticakit.{mjs,wasm} "$B/rebuilt/"
SITE=$("$B/toolvenv/bin/python" -c 'import sysconfig; print(sysconfig.get_path("purelib"))'); "$PY" "$W/pack.py" runtime "$BA_SOURCE" "$P" "$SITE" "$B/rebuilt/runtime.baw"

printf 'Rebuilt public engine and Python code: %s/rebuilt\n' "$B"
