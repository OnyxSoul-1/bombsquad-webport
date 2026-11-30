# Source map · What builds what

**After Hours / web.5** · [File-by-file changes](CHANGES.md) · [Publishing](PUBLISH.md) · [Verification](TESTED.md)

The game is not a JavaScript imitation. Emscripten runs the threaded native Ballistica engine with embedded CPython **3.14.2**. JavaScript chooses the session and connects inputs; the engine runs the actual lobby, players and rounds. The release uses build **23099**, API 9. Its [pinned native fork](https://github.com/OnyxSoul-1/ballistica/tree/4284632d831dc16512f1cb806084dec7e8f5bd70) is based on Eric Froemling’s BombSquad engine.

## Follow a round through the code

| Layer | Entry points | Responsibility |
| --- | --- | --- |
| Launcher | [`web/index.html`](../web/index.html), [`web/party.css`](../web/party.css), [`web/setup.mjs`](../web/setup.mjs) | Layout, local roster, session cap and two playlists |
| Content | [`web/catalog.mjs`](../web/catalog.mjs), [`web/studio.mjs`](../web/studio.mjs) | Allowed rules, compatible arenas, validated tile grids/paint and the Map & fighter book |
| Runtime | [`web/launcher.mjs`](../web/launcher.mjs), [`game/onyxparty.py`](../game/onyxparty.py), [`game/onyxstudio.py`](../game/onyxstudio.py) | Mount the public code + local media, configure the native match, build original terrain and suits |
| Input | [`web/keyboards.mjs`](../web/keyboards.mjs), [`web/pads.mjs`](../web/pads.mjs), [`web/lan-pad.html`](../web/lan-pad.html), [`tools/play-offline.py`](../tools/play-offline.py) | Host inputs and optional trusted-LAN PIN controls. [`web/lan.mjs`](../web/lan.mjs) handles manual WebRTC. |
| Portable HTML | [`tools/make_offline.py`](../tools/make_offline.py), [`web/offline-export.mjs`](../web/offline-export.mjs), [`web/player.js`](../web/player.js) | Build an isolated reader, verify public resources and assemble the user’s private export locally |
| Pages edition | [`tools/export_site.py`](../tools/export_site.py), [`web/field-guide.html`](../web/field-guide.html), [`guide/art/after-hours.svg`](art/after-hours.svg) | Build the public site, add hosting-only help/downloads, retain the original web.4 and pre-keyboard web.5 readers for older exports |

## Ordinary build (no native compiler)

```sh
python3 -B tools/audit_repo.py
node tests/catalogue.mjs
python3 -B tools/export_site.py ../after-hours-site
python3 -B tests/docs.py ../after-hours-site
python3 -B tools/serve_site.py ../after-hours-site --port 8252
```

Open `http://127.0.0.1:8252/` on the same computer. Use a new/empty destination outside the repo. Python **3.8+** with its standard library builds the public site; use modern Node for the catalogue test (Node 22+ recommended). No pip install, account or game data is needed for that build. To test a no-custom-headers host, add `--pages` to the local server command.

1. [`payload/release.json`](../payload/release.json) pins a compressed Wasm module, public Python records and their base order. [`tools/compile_runtime.py`](../tools/compile_runtime.py) overlays the two editable game modules, updates the native menu and keyboard Save callback, and emits **1,196** runtime records. The embedded interpreter compiles Python as it is imported; there is no `.pyc` rebuild on the host in web.5.
2. [`tools/export_game.py`](../tools/export_game.py) verifies the raw engine/runtime hashes, emits only the allowlisted sources, and invokes the offline builder. The generated `runtime.baw` is **public code**, not the player’s `.baw`. The portable resource list is derived from the actual emitted bytes.
3. [`tools/export_site.py`](../tools/export_site.py) wraps the game with the public Linux kit, plain-text Linux instructions, example pack, field guide and versioned readers. [`tools/pages/linux-source-files.txt`](../tools/pages/linux-source-files.txt) is an explicit allowlist, not a scan of a home directory. The Linux archive contains the game-only builder under the kit’s `engine/tools/export_site.py` name.
4. The [existing workflow](../.github/workflows/pages.yml) audits, builds, verifies the resource pins and publishes both the root and `/web/` path. Source Markdown is for GitHub; the hosted field guide ships as standalone HTML. No personal export or stock media belongs in either tree.

## One keyboard, one source of truth

The two player columns store native SDL key symbols, not JavaScript `keyCode` numbers. The launcher mounts full `Controllers → Keyboard → #1 / #2` maps before the engine starts. The native editor checks those same seats and allowed keys, skips the unavailable account-service report, and flushes config before returning. The browser reads back only those maps and the keyboard-P2 switch. Campaign progress keeps its original storage key; a Solo launch disables P2 for that run, not for the next party. No gameplay is simulated in JavaScript.

Personal HTML exports contain the same editor. Preferences stay with the host browser/site rather than being imported as Workshop data. New downloads point to `offline-player-v5-keys.html`; the original `offline-player-v5.html` keeps the pins of the preceding Pages release.

## Native engine work (advanced)

[`native/build.sh`](../native/build.sh) records upstream download checksums, patch order and compiler flags. It needs Emscripten **5.0.3**, host CPython **3.14.2**, its build dependencies and a native toolchain. Use a scratch directory outside the repo:

```sh
BUILD_PYTHON=python3.14 BA_BUILD_ROOT="$HOME/party-lab-native-build" bash native/build.sh
```

This reproduces the native **base** pipeline, including the older [`game/party-runtime.patch`](../game/party-runtime.patch). The web.5 release’s Python is applied by `compile_runtime.py`; don’t substitute the native script’s historical runtime for the release pack. Publishing docs, playlists or Workshop changes does not require recompiling C++. If you intentionally change game Python, use the [pin and audit steps](PUBLISH.md#after-your-own-edits). Never “fix” an unexpected hash mismatch by accepting an unexplained binary.
