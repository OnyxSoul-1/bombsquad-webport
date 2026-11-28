# Source and reproducible release
**PORT BY ONYX$OUL-1** · web.4 · API 9

The pinned native source is [OnyxSoul-1/ballistica at 4284632d831dc16512f1cb806084dec7e8f5bd70](https://github.com/OnyxSoul-1/ballistica/tree/4284632d831dc16512f1cb806084dec7e8f5bd70). The port is based on original BombSquad by Eric Froemling and contributors. The Emscripten 5.0.3 pthread module runs the original engine plus embedded CPython 3.14.2; there is no substitute JS game simulation. Source archive SHA-256, dependencies, patch order and compiler flags are in `native/build.sh` and `native/web_deps.cmake`.

- `web/`: editable host, roster/workshop/playlist code, phone-controller page, vendor QR libraries, local data reader, plus the conditional export action. Its offline template compiles to a real game front end; no dynamic user-supplied code is imported from a game-data pack.
- `tools/make_offline.py`: deterministic, dependency-free adapters for the single-file edition. It takes the actual canonical host modules, uses embedded Blob URLs for the real engine and worker scripts, and pins each public component in the local reader. The Wasm and Emscripten module are not rewritten. `play-offline.py` is embedded as plain, inspectable source in the personal HTML.
- `payload/`: a losslessly compressed public Wasm module, the public Python source/resource records and their record order. The 1,192 `.pyc` files are **not duplicates in the ZIP**: `tools/compile_runtime.py` regenerates them in an isolated CPython 3.14.2 subprocess. `tools/export_site.py` verifies the compressed inputs, the final Wasm and the entire uncompressed 2,387-record runtime. These are code resources, not the 3D models, textures, music or sounds. Standard gzip encoders can differ; the offline manifest is made from the actual exported bytes.
- `native/`: BSD/MIT/other upstream notices are retained under `licenses/`; port glue, patches, fetch pins, CMake, compiler options and code generation are included. `game/party-runtime.patch` contains the Party Lab Python changes applied to the pinned upstream. `game/onyxparty.py` is the readable module source.
- `tests/`: pure catalogue checks and optional browser QA using a tester's authorized local pack. Never commit test output containing private media.

## Optional native rebuild

On Linux, activate Emscripten 5.0.3 and install a native CPython 3.14.2 with venv/pip, CMake, Ninja, Make, curl, patch, pkg-config and the ordinary native build tools. Use a **fresh build directory**; the script downloads pinned public upstream sources and SDK ports. Then run:

```sh
BUILD_PYTHON=python3.14 BA_BUILD_ROOT="$PWD/.cache/native-build" bash native/build.sh
```

The script applies `ballistica-web.patch`, `local-modes.patch`, `party-input.patch` and `game/party-runtime.patch`, builds the thread-capable engine, and packs only the code runtime into `.cache/native-build/rebuilt/`. A fresh full-toolchain rebuild may differ in byte encoding/toolchain metadata from the shipped binary; it is not needed for publishing. To try a changed engine, first export a normal site, replace its three engine files with your rebuilt ones, then rerun `python3 tools/make_offline.py _site` to regenerate the personal-export pins. Do not change public release pins to bypass a verification failure.

## Credits

Port integration: **PORT BY ONYX$OUL-1**. Original game, engine and libraries retain their own authors and licenses. See `LICENSE`, `LICENSE-upstream.txt`, `licenses/`, `web/notices.txt` and both `web/vendor/LICENSE-*` files. This is an unofficial distribution of the port work. Proprietary media and account/store entitlements are not provided.
