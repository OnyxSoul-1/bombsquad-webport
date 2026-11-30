# Change list · After Hours source handoff

**[Upload these edits](PUBLISH.md)** · [README](../README.md) · [Test notes](TESTED.md)

## Shared keyboard update · upload this one

For `main` at `5320ceb8bb619b7d5677ce4fc0cb1426d47f2fcf`. Both players can change controls from setup or the real game. Only the following files belong to the new overlay; the older list below is history. No deletions, workflow edits, compressed engine replacements, game media or skin-test files.

| What changed | Paths from the repo root |
| --- | --- |
| Editor, both live player columns, persistence and reference | `web/keyboards.mjs` **(new)**, `web/index.html`, `web/launcher.mjs`, `web/party.css` |
| Actual native Save, shared validation, commit before leaving the tab | `game/onyxparty.py`, `tools/compile_runtime.py`, `payload/release.json` |
| Website, public-only serving, portable game and Linux kit | `tools/export_game.py`, `tools/export_site.py`, `tools/make_offline.py`, `tools/serve_site.py`, `tools/pages/linux-source-files.txt` |
| Current offline reader and the exact previous reader | `tools/pages/legacy-reader-v5.html` **(new)**, `web/player.js`, `web/offline-export.mjs`, `web/sw.js`, `web/_headers` |
| Input and offline regressions | `tests/key-symbols.mjs` **(new)**, `tests/keyboards.cjs` **(new)**, `tests/catalogue.mjs`, `tests/download.cjs`, `tests/reader-validation.cjs` |
| Player and owner instructions | `README.md`, `web/field-guide.html`, `guide/PLAY.md`, `guide/AFTER-HOURS.md`, `guide/CHANGES.md`, `guide/PUBLISH.md`, `guide/SOURCE.md`, `guide/TESTED.md` |
| Reviewed source inventory for the existing Pages workflow | `PUBLIC-FILES.tsv` |

## Archive · earlier After Hours handoff

Against `OnyxSoul-1/bombsquad-webport` at `fce3dcd`, the **previous** update contained **52 files: 36 edited, 16 new, none deleted**. It includes the earlier 41-file web.5 source update as well as this field-guide edition. Upload this ZIP’s extracted contents once; don’t stack the older ZIP on top afterward.

The game adds tile arenas, painted suits, the map/fighter book, Linux PIN controllers and a private offline export that carries your Workshop settings. This documentation pass adds a playable example walkthrough, an original Lantern Bridge cover, a public help page in the launcher/book, and an owner’s upload guide. **It does not add retail accounts or ownership sync.**

The path in each row starts at the repository root. “New” means add the file; “Edit” means replace the existing file with the updated one.

## Read first / documentation

| Change | Path | Role |
| --- | --- | --- |
| Edit | [`README.md`](../README.md) | Project home: cover art, first round, playable content and editing shortcuts. |
| Edit | [`CREDITS.md`](../CREDITS.md) | Original game/team attribution and a linked license index. |
| New | [`guide/AFTER-HOURS.md`](../guide/AFTER-HOURS.md) | Standalone instructions shipped as the Linux kit’s START-HERE.md and the hosted Linux guide. |
| New | [`guide/CHANGES.md`](../guide/CHANGES.md) | This upload inventory and release summary. |
| Edit | [`guide/PLAY.md`](../guide/PLAY.md) | Controls, playlists, compatible maps and the difference between a preview and an unlock. |
| Edit | [`guide/PUBLISH.md`](../guide/PUBLISH.md) | Existing-repo upload, pull request, Pages and later source edits. |
| Edit | [`guide/SOURCE.md`](../guide/SOURCE.md) | Source-to-game architecture, build commands and pinning rules. |
| Edit | [`guide/TESTED.md`](../guide/TESTED.md) | Current web.5 evidence, handoff checks and test limits. |
| Edit | [`guide/WEB3-QA.md`](../guide/WEB3-QA.md) | Historical native party and WebRTC results, clearly labeled. |
| New | [`guide/WEB4-QA.md`](../guide/WEB4-QA.md) | Preserved historical private-HTML and reader tests. |
| New | [`guide/WORKSHOP.md`](../guide/WORKSHOP.md) | Lantern Bridge walk-through, tile/paint schemas and pack import/export. |
| New | [`guide/art/after-hours.svg`](../guide/art/after-hours.svg) | Original offline-friendly cover, drawn from the 27 solid tiles in the example. |
| New | [`guide/lantern.pack.json`](../guide/lantern.pack.json) | Importable original Lantern Bridge map and Lantern Suit stencil. |

## Launcher / play / controllers

| Change | Path | Role |
| --- | --- | --- |
| Edit | [`web/index.html`](../web/index.html) | After Hours launcher, roster, modes, book, Workshop and pairing controls. |
| Edit | [`web/party.css`](../web/party.css) | Responsive arcade styling for the launcher, shelf, tile grid and suit editor. |
| New | [`web/field-guide.html`](../web/field-guide.html) | Public script-free guide with book-lock explanations and same-scope play/download links. |
| Edit | [`web/catalog.mjs`](../web/catalog.mjs) | Studio designs, map compatibility, schema checks and native launch configuration. |
| New | [`web/studio.mjs`](../web/studio.mjs) | Interactive Workshop grids, PNG sampler, book, portraits and original pack exchange. |
| Edit | [`web/setup.mjs`](../web/setup.mjs) | Persists/selects roster, co-op choices and playlists; connects the editor and book. |
| Edit | [`web/launcher.mjs`](../web/launcher.mjs) | Exposes native title/lobby readiness and local game-data status. |
| New | [`web/lan-pad.html`](../web/lan-pad.html) | Touch/keyboard PIN pad for the Linux helper; no game assets on the controller. |
| Edit | [`web/pads.mjs`](../web/pads.mjs) | Linux host input bridge, connection meters and the manual pairing alternative. |
| Edit | [`web/pad.html`](../web/pad.html) | Manual WebRTC pad page and keyboard control hints. |
| Edit | [`web/phone.mjs`](../web/phone.mjs) | WebRTC pad keyboard/touch routing and neutral state on loss of focus. |

## Personal HTML / offline readers

| Change | Path | Role |
| --- | --- | --- |
| Edit | [`web/_headers`](../web/_headers) | Isolation path for the active web.5 reader on header-capable hosts. |
| Edit | [`web/offline-check.mjs`](../web/offline-check.mjs) | Validate local game data and derive supported stock previews on-device. |
| Edit | [`web/offline-validate.mjs`](../web/offline-validate.mjs) | Verification worker returns the accepted previews along with record counts. |
| Edit | [`web/offline-export.mjs`](../web/offline-export.mjs) | Connects validation, current reader/pins and private HTML download. |
| Edit | [`web/player-template.html`](../web/player-template.html) | Current isolated reader and offline instructions template. |
| Edit | [`web/player.js`](../web/player.js) | Checks versioned embedded resources, restores match data and exposes the helper. |
| Edit | [`web/sw.js`](../web/sw.js) | Caches explicitly scoped public resources and prepares the active reader. |

## Native game / release packaging

| Change | Path | Role |
| --- | --- | --- |
| Edit | [`game/onyxparty.py`](../game/onyxparty.py) | Native co-op mission selection, tile maps, painted roster and compatible match rules. |
| New | [`game/onyxstudio.py`](../game/onyxstudio.py) | Builds original terrain/collision meshes and painted suit textures inside the game. |
| Edit | [`payload/release.json`](../payload/release.json) | Web.5 edition, runtime record count and verified runtime fingerprint. |
| Edit | [`PUBLIC-FILES.tsv`](../PUBLIC-FILES.tsv) | Reviewed path, size and SHA-256 inventory of the public source tree. |
| Edit | [`tools/audit_repo.py`](../tools/audit_repo.py) | Public-file checks, including recognizing current personal-HTML markers. |
| Edit | [`tools/compile_runtime.py`](../tools/compile_runtime.py) | Overlays game Python and emits 1,196 public runtime records for on-import compilation. |
| New | [`tools/export_game.py`](../tools/export_game.py) | Verifies and materializes the core game from pinned public inputs. |
| Edit | [`tools/export_site.py`](../tools/export_site.py) | Builds Pages, Linux download, field guide and byte-verified reader-cache migration. |
| Edit | [`tools/make_offline.py`](../tools/make_offline.py) | Builds offline front ends and pins from the real current modules, not a parallel game. |
| New | [`tools/pages/legacy-reader-v4.html`](../tools/pages/legacy-reader-v4.html) | Exact original public web.4 reader, for existing private exports. |
| New | [`tools/pages/linux-source-files.txt`](../tools/pages/linux-source-files.txt) | Explicit allowlist for the Linux source kit. |
| New | [`tools/pages/party-lab.py`](../tools/pages/party-lab.py) | Self-contained Linux launch/build tool; the archive need not run pip or Git. |
| Edit | [`tools/play-offline.py`](../tools/play-offline.py) | Loopback game helper and optional private-LAN controller service. |
| New | [`tools/refresh_runtime_pin.py`](../tools/refresh_runtime_pin.py) | Owner tool to recalculate the runtime pin after intentional Python changes. |
| Edit | [`tools/serve_site.py`](../tools/serve_site.py) | Local host allowlist includes both readers, the public guide and Linux downloads. |

## Checks

| Change | Path | Role |
| --- | --- | --- |
| Edit | [`tests/catalogue.mjs`](../tests/catalogue.mjs) | Tests tile geometry/paint data, compatibility and rejection cases. |
| New | [`tests/docs.py`](../tests/docs.py) | Checks Markdown paths/anchors and the actual exported field-guide links/art. |
| Edit | [`tests/download.cjs`](../tests/download.cjs) | Browser download regression updated for the web.5 reader. |
| Edit | [`tests/party.cjs`](../tests/party.cjs) | Uses the current controls/pairing UI in native party regression checks. |
| Edit | [`tests/portable.cjs`](../tests/portable.cjs) | Fresh-profile offline boot checks for the current runtime and controls. |
| Edit | [`tests/reader-validation.cjs`](../tests/reader-validation.cjs) | Targets the active web.5 markers in invalid-file tests. |

**Untouched:** the existing Pages workflow, upstream license texts, compressed engine archives and original repo history. The source ZIP has no media, personal HTML, account data, generated Linux archive or enclosing folder.
