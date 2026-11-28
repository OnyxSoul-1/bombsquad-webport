# Players and controllers
**PORT BY ONYX$OUL-1**

## Play
1. Choose Solo campaign, Couch co-op, Teams or Free-for-all. Set a **1–8** limit (Solo is always 1). The limit is a cap, not a request for bots or a wait-for-all minimum.
2. In join order, set names, character looks and both colors. Team modes use the team's color for the body. The original account-free model is Spaz; the supplied four skins are authored color/ornament variants, not unlocked retail characters.
3. Teams/FFA: choose compatible games and maps, add rounds, reorder or shuffle. Each mode remembers its own list. The original game runs the scores, intermissions and series. The campaign chooses levels and maps through its own progression.
4. Launch, press **Play** on the native title. Each player first presses **join** on their device. After everyone appears, everyone presses it again to ready. Onslaught Training can show the original tutorial before the round; use the action buttons to skip.
5. Inputs: keyboard layout 1 = WASD, K jump/join, J punch, I pickup, O bomb. Layout 2 = arrow keys and top row 2/1/3/4. Browser-standard USB/Bluetooth pads: left stick/D-pad, south jump, west punch, east bomb, north pickup. Browser/OS gamepad limits vary; supplement with phones. The host touchscreen supports native landscape touch controls.

### Phones on the same Wi-Fi
Open **Phone pads → Pair another phone**. The phone scans the host's QR, taps **Make my reply QR**, and shows its reply to the host's **Scan reply** camera. If no host camera is available, use local clipboard/text sharing and the paste fields instead. Each pairing is separate, expires after three minutes if unfinished, and may be disconnected. Keep codes private. For a second screen, launch the game and check **Also mirror the host picture** before pairing; this sends the same shared camera view, not a separate match or independent camera. Mute/no audio on the phone; use the host's sound. Guest networks, blocked local-network permissions, restrictive VPNs and unsupported capture codecs can interfere. Pair without mirror if video is unavailable.

There are no STUN/TURN, discovery, relay or signaling servers. Full compressed offers/answers are exchanged manually; the controller link carries the offer in a URL **fragment**, promptly removed in the phone tab. Only local host ICE candidates are retained/accepted. The host reads bounded axes/buttons and optionally sends an outbound video track. No file, remote code or game command is accepted over the channel. Camera scanning is on-device using the bundled QR libraries.

## Content
- **10 stock versus games**: Assault, Capture the Flag, Chosen One, Conquest, Death Match, Elimination, Football, Hockey, Keep Away, King of the Hill. The native session type and map play types still apply: for example Hockey needs Teams + Hockey Stadium.
- **15 stock versus arenas** plus **Neon Yard** and **Afterglow**, actual registered arena remixes. The campaign-only Tower D isn't offered as a general versus arena, and the purchasable Lake Frigid is excluded.
- **Beacon Dash**: an original native minigame. Run through glowing checkpoints; the nearest eligible player scores, the ring moves, and reaching the target or running out of time invokes genuine BombSquad scoring. **Beacon Blitz** is the supplied shorter variant.
- **Workshop** creates, removes or imports named skins (Spaz palette and ring/halo/pulse cosmetic), arena variants (available base geometry, scene tint, team ends or FFA spread, movable collision crates), and named local minigame variants (available rules, timer, optional epic mode and beacon target). New entries feed the actual native pickers/playlist. No arbitrary Python, new binary meshes, external textures, remote URLs or retail entitlements are imported. Artists can exchange their data-only JSON. See [example.pack.json](example.pack.json). Only use material you have permission to use.


### Offline phone controllers

For the personal HTML, go to **Phone pads** and save the small **included controller HTML**. Transfer just that file to each phone using local sharing and open it in a normal browser, not an in-app file preview. It does not contain your game media. Connect both devices to the same non-guest Wi-Fi; Internet is unnecessary, but disabling the local radio prevents pairing. Use **Pair another phone** on the host, copy/scan its invitation text, paste the code into the phone page, then make the reply and return it to the host. This avoids relying on a localhost QR address that another device cannot open. Keep codes private. Controllers, host touch and keyboard support still depend on browser/device capabilities.

### Your game data

Use your own authorized, matching English/fallback game media from build 23099. If you already have your `.baw` or its numbered pieces, do not rebuild them. Otherwise `native/prepare.py` can use a matching official desktop installation and its warmed cache; the public `web/asset-tools.zip` also contains the helper and packer. Initial official downloads may require Internet; the helper does not mirror original assets. Never commit the resulting pack.
