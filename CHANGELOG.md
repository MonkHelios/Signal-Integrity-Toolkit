# Changelog

All notable changes to the **Signal Integrity Toolkit (IEEE P370 & S-Parameter Workbench)** are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project uses [Semantic Versioning](https://semver.org/).

---

## [v5.0.0] - 2026-12-14

### Added
- **New Engineering Module — Direct S-Parameter De-embedding (`modules/s_parameter_deembedding`):**
  - Accepts `FIX1-DUT-FIX2`, `FIX1`, and `FIX2` Touchstone files (`.s2p` / `.sNp`) plus an optional Reference DUT file.
  - Implements per-frequency wave transfer ($\mathbf{T}$-matrix) cascade inversion: $\mathbf{T}_{\text{DUT}} = \mathbf{T}_{\text{FIX1}}^{-1}\,\mathbf{T}_{\text{total}}\,\mathbf{T}_{\text{FIX2}}^{-1}$ with `pinv` singularity fallback.
  - Automatic cubic frequency-grid interpolation alignment and $Z_0$ reference impedance renormalization.
  - Optional **`Flip FIX2 Port Order (Port 1 <-> Port 2)`** toggle in Stage 5 (Configure) for fixtures characterized from the outer port.
  - Real-time 6-step progress tracking in the Engineering Workflow panel.
- **Dual Upload Sections in Stage 3 (Upload):**
  - Renamed the original upload section to **`IEEE370 2X THRU`**.
  - Added mutually-exclusive **`S-parameter de-embedding`** upload section, synced 1:1 with Stage 2 (Module Selection), Stage 4 (Validation), and the Engineering Workflow panel.
- **One-Click De-embedded DUT Export Button (`.sNp`):**
  - Added prominent `💾 Export De-embedded DUT (.sNp)` button directly in Stage 6 (Run) and Stage 7 (Results) on both Desktop and Web apps, with dynamic `.s{N}p` naming based on port count.
- **Automated Test Coverage:** Expanded pytest suite to **23 tests** covering synthetic `< -120 dB` asymmetric de-embedding, flipped `FIX2` orientation, grid/Z0 alignment, MATLAB benchmark validation, and Desktop end-to-end UI workflows.
- **GitHub Release & Maintenance Tooling:** Added `README.md`, module READMEs, `CHANGELOG.md`, `UPDATE_LOG.md`, `RELEASING.md`, GitHub Actions CI, and `scripts/publish_release.ps1`.
- **Packaged Executable:** Built standalone Windows distribution `IEEE_P370_Toolkit_v5`.

### Changed
- `ParameterPane` Configure stage upgraded from static radio buttons to live wired `QCheckBox` controls with engineering tooltips.
- `SIDesktopApp` now dynamically populates execution parameters from each module's `metadata.yaml` and resets stale results on module or file changes.
- Synchronized `web/app.py` (Streamlit) to full Version 5 parity with the Desktop application.

---

## [v4.0.0] - 2026-08-02

### Added
- **Reordered 7-Stage Pipeline Sequence:** `1. Mode` → `2. Module` → `3. Upload` → `4. Validation` → `5. Configure` → `6. Run` → `7. Results` so downstream menus follow module selection.
- **Touchstone Upload Removal Controls (`✕`):** Added X-shaped delete buttons beside each file slot plus explicit guidance that the Reference DUT file is optional.
- **Automated Tab Switching:** Stage 4 auto-selects **Validation**, Stage 6 auto-selects **Frequency**, and Stage 7 auto-selects **Time**.
- **Real-Time Sequential Engineering Workflow Execution:** Integrated `progress_callback` into `BaseModule.execute()` with live Qt event loop repainting (`□` → `►` → `✓`) and in-place label updates eliminating text overlap.
- **Stage-Specific TDR Impedance Profiles ($Z_{11}(t)$ in $\Omega$):**
  - Stage 6 (Run) displays TDR impedance of `FIX-DUT-FIX Total Measurement`.
  - Stage 7 (Results) displays TDR impedance of `De-embedded DUT` (overlaid with Reference DUT if provided), removing unnecessary $S_{12}$/$S_{21}$ time-domain subplots.
- **Web App Parity:** Synced `web/app.py` to full Version 4 feature parity.
- **Packaged Executable:** Built standalone Windows distribution `IEEE_P370_Toolkit_v4`.

### Fixed
- Fixed empty module dropdown inside PyInstaller frozen `.exe` bundles via static fallback discovery in `core/modules/discovery.py`.
- Fixed text overlapping in `EngineeringWorkflowPanel` by updating `QLabel` instances in place.
- Fixed Stage 6 workflow state reverting to *Estimate Impedance* after completion.

---

## [v3.0.0] - 2026-08-01

### Added
- **Continuous-Time Laplace Gating (Improved Error-Box Extraction):** Replicated the IEEE P370 improved algorithm from `IEEEP370Example.m` achieving **$S_{11}$ & $S_{22}$ mean error < -40 dB** (`-44.05 dB`) and **$S_{21}$ max error < -50 dB** (`-56.77 dB`).
- **MATLAB Numerical Validation Suite:** Added `tests/validate_matlab_comparison.py` generating qualitative comparison and quantitative error HTML reports.
- **Standalone Windows Packaging:** Added `IEEE_P370_Toolkit.spec` and packaged first frozen executable `IEEE_P370_Toolkit_v3`.

---

## [v2.0.0] - 2026-07-31

### Added
- Embedded interactive **Plotly** charts inside Desktop `PlotWorkspace` via `QWebEngineView` across **Frequency**, **Time**, and **Error** tabs.
- Pre-loaded IEEE P370 validation datasets for immediate out-of-the-box verification.

### Fixed
- Fixed module selection state bug causing *"Please select an engineering module first"* popup even after choosing a module.
- Fixed Pipeline Ribbon vertical sizing to a narrow fixed `48 px` bar (~5–8% of window height).

---

## [v1.0.0] - 2026-07-30

### Added
- Initial modular Python architecture separating `core/`, `modules/`, `desktop/` (PySide6), and `web/` (Streamlit).
- Core services: Touchstone I/O (`scikit-rf`), Validation Framework (passivity, reciprocity, frequency grid), Vector Fitting Engine, Unified Plotly Engine, Project Manager (`.siproj`), and YAML Metadata Schema.
- Initial implementation of `ieee_p370_modified_time_gate` module and 7-stage engineering workbench UI.
