# After Hours · Two devices, one screen

**Linux host + Chromebook or phone pad** · BombSquad Party Lab / web.5 · **PORT BY ONYX$OUL-1**

One computer runs the match. The other sends controls. You don’t need Internet during play, and the controller never needs the `.baw`. Keep both devices on the same trusted, non-guest Wi-Fi or hotspot.

## Choose the right download

| You have | What to do |
| --- | --- |
| **Complete Linux kit** (`party-lab-linux.zip`) | Extract it to a writable folder. It includes the public code, launcher and example. Bring your own build-23099 game data. |
| **Personal game HTML** | Use the separate `play-offline.py` saved from that HTML. Don’t use `party-lab.py` for this route. |
| **Source edits for GitHub** | Upload the extracted files to the existing repository. It is not a runnable game download. |

An older **compact** Linux update needs the original unopened `BombSquad-Party-Lab-Public.zip` beside its launcher (or `--base PATH`). The complete kit from the website does **not** need it.

## Host on Linux

1. Open a terminal in the extracted folder containing `party-lab.py`. Use Python **3.8+** and a current browser with worker WebGL 2. No pip, compiler or game account required.
2. Start the launcher:

   ```sh
   python3 party-lab.py --lan
   ```

3. Open the **entire HOST GAME** link on Linux, including the part after `#`. Leave the terminal open. Under **Game data & first play**, select your own build-23099 `.baw`, or all its matching numbered parts at once. Pick a session and set the player limit. Use Teams, Free-for-all or Couch co-op for multiple players.
4. On the Chromebook, open the printed **CHROMEBOOK PAD** address in normal Chrome. Enter the six-digit PIN. No Linux container needed on the pad. You can also scan the QR from the host’s Controllers panel.
5. Push Right on the Chromebook and check the meter in **Controllers** on the host. Then **Launch game → Play**. Everyone presses **Jump once to join**, then **Jump again to ready**. Watch the host screen.

| On the Chromebook | Keys |
| --- | --- |
| Move / run | WASD or arrows / Shift |
| Jump, join, ready | Space or K |
| Punch / pick up / bomb | J / I / O |

The pad also has touch controls. Without a second device, run `python3 party-lab.py` instead; the game stays on loopback. In **Keyboard controls**, keep the classic layouts (WASD + K/J/I/O and arrows + top-row 2/1/3/4), or choose **Small keyboard** for WASD + F/G/R/T and IJKL + N/M/U/O. Click any binding, press a free key, then **Save controls**. Both players’ choices stay in this browser. Standard gamepads work too. Ctrl+C stops the helper.

## One private HTML

In the web launcher, verify the pack, then use **Download full game HTML offline**. Save the included Linux launcher (`play-offline.py`) beside the private HTML. You can save it from inside the downloaded HTML, even before the game can run in a file tab. From that folder:

```sh
python3 play-offline.py          # game on this computer
python3 play-offline.py --lan    # also accept trusted Wi-Fi controllers
```

The helper supplies the browser headers that double-clicking an HTML cannot. The private copy carries the public engine, **your media**, roster, playlist and validated designs. A previously prepared browser also has the saved-reader option. New campaign progress and subsequent edits belong to the playing browser. Back up your Workshop designs separately. **Never publish the personal HTML or media.**

## If the pad won’t connect

| Symptom | First thing to check |
| --- | --- |
| No PIN screen | Use the printed Wi-Fi **pad** address, not `127.0.0.1` (that means the Chromebook itself), and not the public website. Avoid guest isolation/VPNs. |
| Wrong network interface | Run `python3 party-lab.py --show-ips`; restart with `--ip YOUR_WIFI_IPV4`. The helper needs a reachable private IPv4. A Linux VM/container may not be directly reachable; a native Linux host is simplest. |
| Host firewall blocks the pad | Allow **TCP 8785 only from the trusted home subnet** if needed. The game port (default **8784**) stays loopback-only. Don’t port-forward either port on the router. The pad uses local HTTP, not encryption. |
| PIN rejected / no meter | Keep the HOST GAME tab open. Use this run’s PIN, not yesterday’s. Watch the meter and reconnect if a pad expired. |
| Meter moves but nobody joins | Press **Play** on the native title; check the player cap. Jump to join on *each* device before anyone readies. |

The alternative manual WebRTC flow in **Controllers** uses an invitation **and a reply**, and optionally mirrors video. The recommended Linux PIN route needs neither a camera nor a reply QR and sends **controls only**.

## Bring an arena

Use **Workshop → Import a .pack.json file** and choose the included [lantern.pack.json](lantern.pack.json). Add **Beacon Dash @ Tiles / Lantern Bridge** to the playlist, move it first, and equip **Lantern Suit**. Save your current custom pack before replacing it. The book’s stock pictures load from your verified local data; they do not grant account items. Of 17 stock maps, 15 are versus arenas, Tower D is in co-op Runaround, and Lake Frigid is store-only here.

Original BombSquad and Ballistica by Eric Froemling and contributors. This unofficial public kit does not distribute original game media or an account login.
