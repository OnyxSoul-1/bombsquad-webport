# Publish the port, not your personal game
**PORT BY ONYX$OUL-1**

Create an empty **public** GitHub repository in your account. These commands are for the newly extracted ZIP folder whose top level contains `README.md` and `.github/`. Don't run them in your Downloads folder or in a personal play kit. Use GitHub Desktop if you prefer; in either case include the workflow file.

```sh
git init -b main
python3 tools/audit_repo.py
git add .
git status --short          # only the release code, workflow, docs, tests and public payload
git commit -m "Publish BombSquad Party Lab web port with personal offline HTML export"
git remote add origin https://github.com/YOUR-ACCOUNT/YOUR-REPOSITORY.git
git push -u origin main
```

Replace the example remote with the **actual URL of the empty repository you own**. If you already have a repository with work in it, use a new branch and review/merge the changes; do not force-push over existing history. Sign in on your own device, never by pasting a token into the project or a chat.

In Settings → Pages, select **GitHub Actions**, not “Deploy from a branch.” Enable Actions if disabled. In Actions → **Publish Party Lab**, choose **Run workflow** on `main`; after future pushes it runs automatically. Allow the `github-pages` deployment environment if your account has protection rules. Use the deployment URL GitHub reports after the job succeeds. If Pages wasn’t enabled when you first pushed, enable it, then rerun the workflow. This release does not depend on a Netlify site, a Git bundle or an old `gh-pages` branch.

## Other static hosts

With CPython 3.14.2, run `python3.14 -B tools/export_site.py _site` and publish **only `_site/`**. Use HTTPS and a top-level tab. On a header-capable host, use the included `_headers` rules: host, workers and reader need COOP `same-origin` and COEP `require-corp`. The optional public first-play receiver must retain its non-isolating handoff policy. On Pages the scoped `sw.js` supplies isolation on a top-level reload, including project subpaths. Ordinary double-click hosting of `web/index.html` cannot run the engine.

## Separate files with separate purposes

| Public repository / export | Private to each player |
| --- | --- |
| Port source, patches, scripts, notices, compressed public Wasm and Python code | Original `.baw`, all `.baw.partN` pieces, `BombSquad-Party-Lab-Offline*.html` |
| Generated `runtime.baw`: **only Python/runtime code**, not media | Local database, saves, transfer capabilities, pairing codes, owner or claim links |

The generated HTML has recognizable markers in addition to its suggested filename. Never treat a renamed copy as public. The included audit checks the release inventory as well as obvious private artifacts; don't skip a review when adding files. If you edit public source intentionally, update `PUBLIC-FILES.tsv` after reviewing all additions (`python3 tools/audit_repo.py --refresh`).
