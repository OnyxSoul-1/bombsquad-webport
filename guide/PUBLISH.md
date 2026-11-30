# Publish · The owner’s upload route

**Destination: `OnyxSoul-1/bombsquad-webport`** · [README](../README.md) · [Every changed file](CHANGES.md)

This update is a **source overlay**: it contains changed and new files for your existing repo. It does not contain the unchanged engine archives, and it isn’t meant for an empty repository. It was prepared against `main` at `5320ceb8bb619b7d5677ce4fc0cb1426d47f2fcf`. If main has moved, compare the changes first so you don’t replace somebody’s newer work.

## Upload in the browser

1. **Extract the source ZIP on your device.** You should see `README.md`, `PUBLIC-FILES.tsv`, `web/`, `guide/` and the other source folders. Do not upload the ZIP itself, the Linux kit, or an extra enclosing folder.
2. Open the [repository root](https://github.com/OnyxSoul-1/bombsquad-webport). From the branch selector, create a branch such as `shared-keyboard` **from main**, and make sure that branch is selected.
3. Choose **Add file → Upload files**. Drag **all the extracted contents together**. For this update, the game page must be `web/index.html` and the new key editor `web/keyboards.mjs`. Keep `game/`, `guide/`, `payload/`, `tests/`, `tools/` and `web/` at the repo root. If you only see files without their folders, cancel and use a desktop browser or a local Git client that preserves the paths.
4. Commit the files to your update branch, then open a pull request into `main`. In **Files changed**, compare the paths with [the change list](CHANGES.md). The ZIP already has the matching `PUBLIC-FILES.tsv`. Don’t edit just the README while committing this batch unless you also refresh that inventory.
5. Merge when you’re ready. In **Settings → Pages → Source**, use **GitHub Actions**. In **Actions → Publish Party Lab**, wait for **build** and **deploy** to succeed. A draft PR doesn’t deploy this workflow. If Pages was enabled after the push, run the workflow on `main`, leaving the optional **tidy** input off.

**Check the result:** open the [game root](https://onyxsoul-1.github.io/bombsquad-webport/) and the [older bookmark](https://onyxsoul-1.github.io/bombsquad-webport/web/index.html) in a regular top-level tab. Both should show **Keyboard controls** next to the player-limit setup. Try **Small keyboard → Save controls**, reload and check the Jump badges: **F** and **N**. If an old tab is open, reload once after the deployment finishes. Don’t clear someone’s saved game data just to refresh the UI.

## What belongs in the upload?

| Yes | No |
| --- | --- |
| Changed source, guide artwork, tests, docs and the reviewed public inventory | Your `.baw`/`.baw.partN`, downloaded personal HTML, keys, PINs, browser saves or claim links |
| The **existing** Pages workflow and existing compressed public payload stay in the repo | No need to replace the workflow, delete existing folders, upload a generated website or force-push |

If the audit fails, read the first error in the **build** job. A nested outer folder, a missed upload, or one edited byte can cause it. Compare paths and files before regenerating anything. Never approve a private file just to make the build pass.

## After your own edits

Use a clean clone or Codespace and keep test data and build output **outside** the repo. From the repo root:

```sh
git status --short
git diff
# Only after reviewing every changed and untracked file:
python3 -B tools/audit_repo.py --refresh
python3 -B tools/audit_repo.py
node tests/catalogue.mjs
python3 -B tools/export_site.py ../after-hours-site
```

Choose a new or empty output directory. For changes to embedded Python in `game/` or its transformation in `tools/compile_runtime.py`, **first** run `python3 -B tools/refresh_runtime_pin.py` and review `payload/release.json`, then refresh the public inventory. A Markdown, HTML or CSS edit doesn’t need a runtime pin change. Commit the intentional source changes **and** the updated inventory together; do not add a CI step that silently approves any new file.

## Another static host

Publish only the output of `tools/export_site.py`, not the repository. Use HTTPS, correct Wasm MIME type and a top-level tab. A header-capable host can use the generated `_headers` rules; Pages uses the scoped service worker for cross-origin isolation. Keep the first-play receiver’s separate policy intact. The workflow mirrors the built output under `/web/` for old bookmarks; a different hosting setup must do that explicitly if it needs both paths.
