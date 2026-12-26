# Releasing & Updating Future Versions on GitHub

This repository is structured so that releasing a new version (e.g., `v6.0.0`, `v6.1.0`, ...) — including tests, Windows `.exe` packaging, Git tag, and GitHub Release upload — takes **one command**.

---

## Quick 3-Step Checklist Before Releasing

1. **Implement & test your new module or feature** (see [modules/README.md](modules/README.md) for adding new SI modules).
2. **Update documentation:**
   - Add a new section at the top of [CHANGELOG.md](CHANGELOG.md).
   - Add a row and engineering entry in [UPDATE_LOG.md](UPDATE_LOG.md).
   - Update the Module Roadmap table in [README.md](README.md) if a new module was added.
3. **Run the automated release script:**

```powershell
.\scripts\publish_release.ps1 -Version "6.0.0" -Notes "Added Asymmetric 2X-Thru and Peeling TDR modules"
```

---

## What `scripts/publish_release.ps1` Does Automatically

1. Runs the full automated test suite (`pytest tests/ -v`) — aborts if any test fails.
2. Updates the `VERSION` file and `IEEE_P370_Toolkit.spec` output directory name (`IEEE_P370_Toolkit_v6`).
3. Builds the standalone Windows executable via PyInstaller (`dist/IEEE_P370_Toolkit_v6/`).
4. Compresses the build into `dist/IEEE_P370_Toolkit_v6_Windows.zip`.
5. Stages, commits, tags (`v6.0.0`), and pushes to `origin main --tags`.
6. Creates a GitHub Release `v6.0.0` via `gh release create` and attaches `IEEE_P370_Toolkit_v6_Windows.zip` for direct download.

### Useful Flags
- **`-SkipBuild`** — Push source changes, git tag, and GitHub Release notes without rebuilding the `.exe` (fast for doc/web-only updates):
  ```powershell
  .\scripts\publish_release.ps1 -Version "5.0.1" -Notes "Documentation & web UI polish" -SkipBuild
  ```
- **`-DryRun`** — Preview every step without pushing to GitHub.

---

## Manual Git Update (Day-to-Day Commits)

For regular development commits between releases:

```powershell
git status
git add .
git commit -m "feat(peeling): add layer-peeling TDR prototype"
git push origin main
```

GitHub Actions (`.github/workflows/ci.yml`) will automatically run `pytest` on every push to `main`.
