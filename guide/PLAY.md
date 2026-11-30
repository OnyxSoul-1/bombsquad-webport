# Playbook · From file picker to first jump

**After Hours / web.5** · [Back to the README](../README.md) · [Two-device setup](AFTER-HOURS.md) · [Workshop](WORKSHOP.md)

## Start on the host

Open the [published game](https://onyxsoul-1.github.io/bombsquad-webport/) in its own tab in a current Chrome/Chromium or Firefox with working worker WebGL 2. A preview frame or a double-clicked source `index.html` is not a game host.

1. **Game data & first play:** attach your authorized build-23099 `.baw`, or select every matching numbered part at once. `runtime.baw` is public Python code, **not** your media. Already have the right pack? Skip rebuilding it.
2. Choose **Free-for-all**, **Teams**, **Couch co-op**, or **Solo campaign**. Set up the roster in join order. The cap is 1–8; Solo is always one. Teams use team body colors for visibility.
3. In Teams/FFA, choose a **Game** then a **Compatible map**, press **Add round**, and move the round up if you want it first. Turn off **Shuffle** for a particular order. These two modes save separate playlists of up to 24 rounds. Co-op uses its event picker instead.
4. **Launch game → Play** on the native title screen. Everybody joins once with Jump; *after the last player joins*, everybody presses Jump again to ready.

## Controls at a glance

Classic defaults (the launcher and **Show keys** always show your current choices):

| Input | Move | Jump / join / ready | Punch | Pick up | Bomb |
| --- | --- | --- | --- | --- | --- |
| Host keyboard 1 | WASD | K | J | I | O |
| Host keyboard 2 | Arrows | 2 | 1 | 3 | 4 |
| Standard gamepad | Left stick / D-pad | South | West | North | East |
| Chromebook PIN pad | WASD / arrows | Space or K | J | I | O |

Classic uses the **top number row** for keyboard 2. On a smaller keyboard, choose **Keyboard controls → Small keyboard → Save controls**. P1: WASD to move, **F/G/R/T** for jump/punch/pick up/bomb. P2: IJKL to move, **N/M/U/O** for those actions. The preset changes both columns; you can edit any single action instead. A key already in use tells you which player owns it. If two actions need to swap keys, temporarily put one on a free key first.

Use **Show keys** during a match to check both layouts. The engine keeps Esc for the menu; Enter and otherwise unused arrows can also work for Player 1. Remap during play in **Settings → Controllers → Configure Keyboard** (or **Configure Keyboard P2**) and choose **Save**. Both editors use the same settings, stored on the host for this browser and website. Solo uses only P1 and does not erase P2. Clearing site data or switching browsers does not carry your keys across. A shared keyboard that misses some combinations can often use a different set of keys.

The PIN pad also supports Shift to run and labeled touchscreen buttons. Touch-only hosts can play in landscape. A browser may expose fewer physical gamepads than the game has seats; add LAN pads for extra inputs. The PIN pad is an input device, **not a second game screen**.

## Which maps can I play?

- **Versus:** 15 stock arenas, three built-in tile arenas and two remixes. Choose the game first: **Teams → Hockey → Hockey Stadium** is a quick compatibility check. Ten stock versus games are available, plus the original checkpoint game **Beacon Dash** and its shorter **Beacon Blitz** preset.
- **Co-op:** choose **Runaround · Tower D** to play Tower D. Choose **Football challenge · Football Stadium** for Football, or **Easy campaign** to continue the locally saved sequence. Play a level to progress; no account skip is simulated.
- **Store:** Lake Frigid is the 17th registered stock map. It appears for reference, not as an unlocked versus arena.

## Why do I see initials or Account only?

These mean different things. **Initials** stand in for artwork: select your full matching `.baw` or *all* its parts on the host and wait for verification. **Account only** means the game has no way to check ownership. Loading the picture, making a new account elsewhere, or selecting more parts will not enable that button. Spaz and the Workshop looks play here; the other 18 registered stock fighters do not. To use items your account owns in the official game, sign in *there*, not on this site.

## A second device

**Recommended:** the [Linux PIN route](AFTER-HOURS.md). No camera, code exchange or Internet connection is required; both devices still need the same private network.

**Browser-only alternative:** open **Controllers → Alternative** on the host. Start a pairing, open or scan the host’s invitation on the other device, make its **reply**, then paste/scan that reply back on the host. An invitation by itself does not connect anything. Test the input meter before launching. A camera is optional; the paste fields work too. The optional WebRTC mirror shows the *same* shared screen, not another camera. Pair without video if the browser cannot capture/decode it. Local ICE candidates only; no Internet signaling or relay. In a personal HTML, use the included controller HTML and exchange invitation text instead of giving another device a localhost URL.

## No matching game data yet?

The [preparation helper](../native/prepare.py) and [packager](../native/pack.py) work with your own matching official desktop install and warmed English/fallback cache. The [helper ZIP](../web/asset-tools.zip) contains both. The official game may need Internet the first time it fetches its data. Save the result **outside** this repo. A different build’s assets, an APK and a public code pack are not substitutes.
