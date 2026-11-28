# BombSquad Party Lab — public web port

**PORT BY ONYX$OUL-1** · Ballistica 1.8.11, build 23099 · web.4

This is the **real threaded WebAssembly port**, not a Hockey demo. Run Solo campaign, couch co-op, Teams or Free-for-all with a host-selected limit of 1–8. No online room. This release adds one action: **Download full game HTML offline**.

## Put this on GitHub Pages

1. Extract the ZIP into a new folder. Put **the contents of that folder** on the `main` branch of a public repository you control. Include `.github/workflows/pages.yml`; do **not** upload just the ZIP. [Git commands and troubleshooting →](guide/PUBLISH.md)
2. In **Settings → Pages → Build and deployment → Source**, select **GitHub Actions**.
3. Under **Actions → Publish Party Lab → Run workflow**, run it on `main`. Later pushes to `main` also deploy. When the deployment succeeds, use the URL GitHub shows under **Settings → Pages**. Open that address in its own tab, not the GitHub source viewer.

The workflow reconstructs the public engine from this repository and publishes **only** the generated static site. No account tokens in source, no Git LFS, no private bundle and no native C++ build required. Don’t publish a player’s personal HTML, media pack or numbered parts. This ZIP is not a claim that the repository has already been published to your account.

## Play or make a personal offline HTML

- Open **Game data & first play** and select your authorized build-23099 `.baw`, or select **all** its 24 MiB `.baw.partN` pieces together. A pack already attached in this browser works too. The picker does not upload anything.
- After local verification, **Download full game HTML offline** appears below the picker. The same unchanged **Launch game** action still starts normal play. Missing pieces, corrupt archives and the public `runtime.baw` do not enable export.
- The personal HTML contains the Wasm game, its pthread loader, CPython code, Party Lab interface, local controller and **your own game media**. It is not a bookmark and does not need to fetch game assets when played. Keep it private.
- **On the exporting browser:** open the HTML, follow **Open the saved offline player**, then select that HTML. This works without Internet while the browser retains the tiny saved reader. It reads the file without executing arbitrary imported HTML. A different browser profile or cleared site data can remove the reader.
- **On a fresh desktop:** open the HTML, save its included `play-offline.py` beside it, and run `python3 play-offline.py` (Windows: `py play-offline.py`). If the export was renamed or multiple copies exist, pass its filename as an argument. A normal Python 3 is enough **to play** the downloaded HTML; no Git, pip or original website required. The launcher serves only that file on loopback and supplies the isolation headers. Keep the same port for local saves. Do not serve the personal HTML publicly.

A plain double-clicked `file://` tab normally cannot start the engine’s shared-memory workers. **No security flags should be disabled.** Use a current browser with shared memory, worker WebGL 2, WebAssembly and gzip streams. The HTML can be large (the tested pack produced about 128 MiB); allow memory and disk space. Phone controllers need only their small controller page and a working local network. [Play, controls, modes and offline controllers →](guide/PLAY.md)

## Run this public repository locally (developer)

Use **CPython 3.14.2** for the export step, matching the embedded interpreter. On Windows use `py -3.14` with that patch release installed.

```sh
python3.14 -B tools/export_site.py _site
python3 tools/serve_site.py _site
```

Open `http://127.0.0.1:8252/`. `_site` must be empty or absent. Export and serving require no Internet or external packages. `web/` is the editable launcher, **not** the generated document root. The shipped compressed Wasm and Python code rebuild the full public site; exact hashes guard the code payload. Optional fresh native builds and attribution are described in [SOURCE.md](guide/SOURCE.md). [Tests and limits →](guide/TESTED.md)

Original BombSquad/Ballistica: Eric Froemling and contributors. Unofficial port. See `LICENSE`, `LICENSE-upstream.txt`, `licenses/` and `web/notices.txt`. Original game media is not included or relicensed.
