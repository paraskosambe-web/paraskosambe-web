# Setup guide

Your profile repository already exists: **`paraskosambe-web/paraskosambe-web`** (its name equals your username, which is what makes GitHub show its `README.md` on your profile). You only need to replace its contents with this project.

## 1. Replace the repository contents

```bash
git clone https://github.com/paraskosambe-web/paraskosambe-web
cd paraskosambe-web
# remove the old design (old assets, old card workflow, stray screenshots)
git rm -r assets .github/workflows/profile-cards.yml "Screenshot 2026-11-21 115810.png" "Screenshot 2026-11-21 120634.png"
# unzip this project over the folder (README.md, assets/, scripts/, documentation/, .github/)
git add -A
git commit -m "Redesign profile README"
git push
```

`profile-cards.yml` is removed because it generates a second, colourful set of cards that this design does not use.

## 2. Allow workflows to push (one time)

Repository **Settings → Actions → General → Workflow permissions → Read and write permissions → Save.**
Both workflows declare `permissions: contents: write`, but the repository-level setting must not be locked to read-only.

## 3. Run the workflows once

Open the **Actions** tab, then run each workflow with **Run workflow**:

1. **Generate GitHub Analytics** writes the five dashboard cards into `assets/generated/` (replacing the "waiting for first run" placeholders).
2. **Generate Contribution Snake** writes `github-snake.svg` and `github-snake-dark.svg` to a branch called `output`.

After that both run on a schedule (every 6 and 12 hours). No secret is required: each run uses the automatic `GITHUB_TOKEN`.

### Optional: include private contributions
The automatic token only sees public data. To count private contributions:
1. GitHub → Settings → Developer settings → Personal access tokens → create a token with only the `read:user` scope.
2. Repository → Settings → Secrets and variables → Actions → New repository secret named `METRICS_TOKEN`.
The workflow already prefers `METRICS_TOKEN` when it exists. Never paste a token into a file.

## 4. Verify everything works

- Actions tab: both workflows show a green tick.
- Repository branches: an `output` branch exists with two `.svg` files.
- Open https://github.com/paraskosambe-web in a normal and a private window, then switch GitHub's theme (Settings → Appearance). Cards should change between light and dark variants.
- If the snake is missing, re-run its workflow; the profile reads it from `raw.githubusercontent.com/paraskosambe-web/paraskosambe-web/output/`.
- Check on a phone width: all cards stack in one column and scale down.

## 5. Updating the profile

| To change | Edit |
|---|---|
| Text, projects, internship status, links | `README.md` |
| A technology logo | add `assets/icons/tiles/<name>.svg` (96×84) and reference it in the README |
| Card design or colours | `THEMES` in `scripts/generate_dashboard.py` |
| Banner | `assets/banner/hero-*.svg` |

Update an internship's status (`ONGOING` / `COMPLETED`) when it changes. Do not add dates you cannot verify.

## 6. How the analytics work, and their limits

- Cards are produced by `scripts/generate_dashboard.py` using GitHub's official GraphQL API. Python standard library only.
- Contribution totals, streaks and the calendar cover the **last 12 months** (what the API returns), so "longest streak" is the longest within that window.
- Languages are measured by bytes of code in owned, non-fork, non-archived public repositories.
- Third-party card services (github-readme-stats, streak-stats) and trophy services were deliberately **not** used: they run on shared free hosting, hit API rate limits and often show errors. A trophy section is omitted for the same reason.
- To preview the cards without touching GitHub: `python scripts/generate_dashboard.py --demo --out /tmp/preview` (synthetic data, never committed).
