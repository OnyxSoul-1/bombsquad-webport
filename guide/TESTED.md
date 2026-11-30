# Verification · What actually ran

**After Hours / web.5 · 28 November 2026** · [Source map](SOURCE.md) · [web.4 archive](WEB4-QA.md) · [web.3 archive](WEB3-QA.md)

The following separates game tests on the web.5 release from checks on the GitHub source upload. “Eight players” means eight independently routed inputs in a native match, **not** eight physical controllers. No personal media, player export or live account is a test fixture in this repository.

## Shared keyboard · real Save and reload

- In headless Chromium, selected **Small keyboard**, changed P1 Right to **E** and P2 Left to **H**, and reloaded. Both edits survived. A duplicate key and a reserved key were refused, and Cancel did not apply a preset.
- On the native title, opened **Settings → Controllers**, captured **Z** on P1 Jump and **X** on P2 Jump and clicked each native **Save**. Also checked the P2 enable switch and rejection of a collision with the other player. Reloaded the page immediately after the save returned. Both join badges reflected the native edits; existing campaign progress was preserved.
- Launched again: the old jump keys did not join anyone. **Z** and **X** joined and readied two distinct `Keyboard #1` / `Keyboard #2` players in **Beacon Dash on The Pad**. Read-only scene observations confirmed opposite movement, both sticks back at neutral, both jumps, P1 punching while P2 picked up, and both actors holding a bomb. The in-match **Show keys** card matched these bindings. Real Wasm engine; browser-generated key events, not a physical keyboard rollover test.

- Exported a fresh personal HTML and reopened it in the cached reader with networking disabled. The embedded key editor saved **Q** for P1 Jump; Q joined and readied a real one-player Beacon Dash round. No HTTP request was made after selecting the file. The private export is not distributed.

## Game and controls · original web.5 release

| Check | Observed result |
| --- | --- |
| Workshop geometry | Imported Lantern Bridge and Lantern Suit. A native PlayerSpaz wearing the selected look moved across its generated 27-tile collision surface in Beacon Dash. |
| Arena coverage | An accelerated native sweep instantiated **21 scenes** with a live actor and terrain: 15 stock versus arenas, three original tile maps, two remixes and one imported bridge. This was not 21 completed matches. Separately launched Runaround on Tower D and Football on Football Stadium. |
| Editor round-trip | Created, saved and reimported designs. A bad import left the previous pack intact. A two-color PNG produced the expected 64-cell stencil. The book read 17 stock map previews and 19 fighter portraits from authorized local media; account-only choices stayed unavailable. |
| Two-device LAN | Two isolated Linux network namespaces with distinct private IPs and **no default route**. Keyboard and touch pads joined and readied a real two-player round. An incorrect PIN failed, the pad could not fetch the game, and a dropped input returned to neutral and expired. |
| Eight inputs | Two host keyboard layouts, four browser-emulated standard pads, two LAN controllers. All eight joined a native Beacon Dash round on the imported bridge using the Linux kit. |
| Personal HTML | Whole game data and all matching numbered parts worked. Missing pieces, wrong public code, truncation and unrelated files were rejected in the relevant validation tests. A fresh Chromium profile loaded a private HTML from loopback; after the helper stopped and browser networking was disabled, touch-only solo reached Onslaught Training. |
| Top-level HTTPS | A separate public test host served the release. A fresh browser ran an imported match and produced a personal export with no off-origin game requests or media upload observed. Runtime isolation there came from the service worker; not all hosts supplied raw isolation headers. |

## Public source handoff

The owner upload is tested by extracting **only the changed-files ZIP** over a clean copy of the specified `main`. The check runs the existing workflow’s normalization and build commands, including the public inventory, catalogue tests, game export, SHA-256 pins and JavaScript syntax checks. Both Pages paths are checked against local Pages-style hosting. The Linux kit is unpacked and rebuilt from its own public inputs. These are local release checks: they are **not** a claim that a new production deployment or GitHub Actions run has taken place.

| Engine fingerprint | SHA-256 |
| --- | --- |
| WebAssembly engine | `bd61fc16a86c96c99b822dc3f01dad911b9c97f1addbd9c422df791d1b711717` |
| Original, pre-keyboard web.5 Python records | `d571ac7096b9415745e6fccce7c8faf233a5e339fd2e08b8f585b42241e87b3a` |
| Shared-keyboard Python records (raw) | `0b614c83ebf8650f94cc299c1bfb26d3fd5790a54e24834656c772dc7f6444c9` |
| Previous Pages web.5 reader, retained byte for byte | `a71a636ef4af5e48be240f68cd73801deb2ba641b80bb5ab54a8d302d0ca84b3` |
| Immutable public web.4 reader | `7e3fa1e37bd31ad2e4d94b1590be42541f8be563ecb890c7288cb6fb0a116996` |

The README/guide refresh changes the guide and credits **inside** the Linux kit, so the updated kit’s ZIP digest is not the digest of the earlier download. Compare the engine/runtime pins and the kit’s own `code-files.json` rather than expecting two differently documented ZIPs to match.

## Repeat locally

- No media needed: [build and serve](SOURCE.md#ordinary-build-no-native-compiler). `node tests/catalogue.mjs` checks compatibility and validation without starting a browser.
- `python3 -B tests/docs.py ../after-hours-site` checks the authored Markdown links, embedded cover, guide anchors and same-scope links in a public export.
- [`tests/keyboards.cjs`](../tests/keyboards.cjs) reproduces both native saves and the two-player match. Serve a local built site and provide your own `ASSETFILE`. [`tests/key-symbols.mjs`](../tests/key-symbols.mjs) is also run by the normal catalogue test without media.
- Optional browser tests use `playwright-core`, Chromium, and the tester’s own matching assets. [`tests/download.cjs`](../tests/download.cjs) exercises whole/split-file selection and the real download. [`tests/reader-validation.cjs`](../tests/reader-validation.cjs) checks the reader. [`tests/portable.cjs`](../tests/portable.cjs) boots the saved copy; [`tests/party.cjs`](../tests/party.cjs) drives actual party inputs. Read the environment variables at the top of each test; put **all** outputs outside the repo.
- Not certified: every physical GPU or Chromebook, eight hardware devices, every match/rule combination, every campaign level, browser storage survival or retail account functionality. Browser-only account ownership is not implemented.
