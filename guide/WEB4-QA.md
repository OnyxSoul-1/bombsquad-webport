# Archive 04 · The portable HTML release

**Historical evidence: web.4, build 23099.** For the current runtime, counts and instructions, use the [web.5 verification page](TESTED.md). The old reader is deliberately kept under its original filename; it is not the active web.5 player.

| Scenario | What the web.4 run demonstrated |
| --- | --- |
| Export gate | With no media, the button stayed hidden. Junk gzip, public code instead of game data, missing pieces and a truncated first part did not enable it. A valid whole file or verified browser-local copy did; an invalid new selection didn’t quietly reuse the older one. |
| Personal download | Selecting three valid parts in reverse order produced a **134,418,063-byte** personal HTML for that test pack. All **13** embedded resources matched the corresponding public files and the tester’s local media byte for byte. No personal fixture is published. |
| Cached reader | In a prepared, disconnected browser under a Pages-style subpath, the tiny isolated reader reopened a personal file. Native Beacon Dash on The Pad accepted movement and bomb input. No HTTP request followed file selection. Wrong public code, truncation and unrelated HTML were refused. |
| Fresh profile | Saved the Python helper from the file tab. Loopback served the HTML with the required headers. A clean profile reached native touch-only Onslaught Training with 2,387 public and 1,119 private data records. One loopback GET supplied the game. A separate offline controller file paired over local WebRTC while nonlocal HTTP was blocked. |
| Eight inputs | Two keyboards, four emulated standard gamepads and two independently paired controller pages reached a native Beacon Dash round. The reader work did not replace the web.3 game engine. |

A clean public export also ran with the Ubuntu 24.04 x64 CPython 3.14.2 distribution used in the Pages build. The web.4 Wasm hash was `bd61fc16a86c96c99b822dc3f01dad911b9c97f1addbd9c422df791d1b711717`; the **historical** raw runtime hash was `2df187d227cd693b40f4e261cad2914180c70436e6a6fbb48a09d977de82ce62`. Don’t use this runtime pin for web.5.

Tests used real Chromium, worker WebGL 2 and emulated touch/controller hardware. They did not certify every GPU, file viewer or browser. No production Pages deployment is inferred from that test. [Earlier party-mode tests →](WEB3-QA.md)
