# BombSquad Party Lab · After Hours

![After Hours arcade field manual. An isometric drawing shows the 27 walkable tiles of Lantern Bridge.](guide/art/after-hours.svg)

**[Play in your browser](https://onyxsoul-1.github.io/bombsquad-webport/)** · [Get the Linux kit](https://onyxsoul-1.github.io/bombsquad-webport/party-lab-linux.zip) · [Player guide](guide/PLAY.md) · [Upload the source edits](guide/PUBLISH.md)

Build a bridge, paint an eight-pixel-wide suit, and see who can keep their footing. After Hours runs the original Ballistica engine in WebAssembly. One host draws the match; up to eight players share it using keyboards, gamepads, touch or a Chromebook on the same Wi-Fi.

**PORT BY ONYX$OUL-1** · Ballistica 1.8.11 · build `23099` · unofficial local-play edition

## Get one round running

1. **Bring your game data.** Open the [launcher](https://onyxsoul-1.github.io/bombsquad-webport/) in its own tab. Under **Game data & first play**, select your own build-23099 `.baw`, or select *all* its numbered parts together. The file stays on your device.
2. **Choose the match.** Start with **Free-for-all**, leave the first **Beacon Dash** round in the playlist, and set the player limit. The limit is a ceiling; empty seats don’t need filling.
3. **Join, then ready.** Click **Launch game**, then **Play** on the game’s title screen. Everyone presses **Jump** once to join. When all names are in the lobby, everyone presses it again. The **Jump / join** badges beside **Keyboard controls** show which keys to press.

**Already have the right `.baw`?** You don’t need another one. **Seeing initials instead of faces?** The book fills in artwork after your pack verifies. **Seeing “Account only”?** That’s different: the web build can’t check purchases. The artwork is not an unlock.

## One small keyboard, two players

Select **Keyboard controls → Small keyboard → Save controls** before launching. Player 1 moves with **WASD** and jumps with **F**. Player 2 moves with **IJKL** and jumps with **N**. No arrow keys or number pad needed. To make it yours, click any action in either player’s column and press a free key.

Already in a round? **Show keys** displays both live layouts. **Settings → Controllers → Configure Keyboard / Keyboard P2 → Save** changes the actual game bindings and keeps them in this browser for your next visit. The [playbook](guide/PLAY.md#controls-at-a-glance) lists the classic defaults too.

## Pick a way to play

| At your table | Start here |
| --- | --- |
| **One computer** | [Controls & match setup](guide/PLAY.md). Use two keyboard layouts, standard gamepads or touch. Solo campaign supports one player. |
| **Linux host + Chromebook pad** | Extract the **Linux kit** and run `python3 party-lab.py --lan`. Open **HOST GAME** on Linux; enter the printed **CHROMEBOOK PAD** address and PIN on the other device. [Two-device guide](guide/AFTER-HOURS.md) |
| **One private offline copy** | After verification, select **Download full game HTML offline**. Keep the personal HTML and its `play-offline.py` launcher together. [Fresh-device instructions](guide/AFTER-HOURS.md#one-private-html) |

## Tonight’s build: Lantern Bridge

Open **Workshop → Try Lantern Bridge**. Save your existing custom pack first if you want to keep it. Equip **Lantern Suit** in the roster. Choose **Beacon Dash** and **Tiles / Lantern Bridge**, add the round, and move it to the top of an unshuffled playlist. That bridge on the cover is the floor plan you’ll play on.

[See the 7 × 5 tile design](guide/lantern.pack.json) · [Make your own arena and suit](guide/WORKSHOP.md)

| Playable in this edition | In the book for reference |
| --- | --- |
| 15 stock versus arenas; **Tower D** via **Couch co-op → Runaround**. Three original tile arenas and two remixes before you import anything. | **Lake Frigid** is a store map; this build has no purchase sync. Each playable arena still needs a compatible game mode. |
| **Spaz**, six built-in Spaz-based looks, and your Workshop suits. | The other **18 stock fighters** show portraits from your pack, but can’t be equipped here, even if you own them in the official game. |

## Inside the repo

| I want to… | Open… |
| --- | --- |
| Change the launcher or its styling | [`web/index.html`](web/index.html) · [`web/party.css`](web/party.css) |
| Edit the designs or Workshop controls | [`web/catalog.mjs`](web/catalog.mjs) · [`web/studio.mjs`](web/studio.mjs) |
| Change how an arena or round actually plays | [`game/onyxstudio.py`](game/onyxstudio.py) · [`game/onyxparty.py`](game/onyxparty.py) |
| Review every file in the update | [File-by-file change list](guide/CHANGES.md) |
| Build, verify or publish my changes | [Source map](guide/SOURCE.md) · [What was tested](guide/TESTED.md) · [GitHub Pages steps](guide/PUBLISH.md) |

The repository contains the port, public engine code, original Workshop designs and notices. **Never upload your game-data pack, personal offline HTML, passwords or pairing codes.** Original BombSquad and Ballistica by Eric Froemling and contributors. [Credits & licenses](CREDITS.md)
