# Engineering Update Log

This document maintains a chronological engineering log of every version milestone, numerical verification result, bug-fix root cause, and planned future modules across the lifecycle of the **Signal Integrity Toolkit**.

---

## Version Matrix

| Version | Release Tag | Desktop App | Web App | Key Engineering Milestone | Packaged Windows `.exe` |
| :---: | :---: | :---: | :---: | :--- | :---: |
| **v1.0.0** | `v1.0.0` | PySide6 Base | Streamlit Base | Core architecture, metadata schema, initial IEEE P370 2X-Thru | Source only |
| **v2.0.0** | `v2.0.0` | Plots + Ribbon Fix | Synced | Interactive `QWebEngineView` Plotly plots, compact 48 px ribbon, module state fix | Source only |
| **v3.0.0** | `v3.0.0` | Frozen `.exe` | Shared Backend | Continuous-time Laplace gating achieving `< -40 dB` S11/S22 error; PyInstaller build | `IEEE_P370_Toolkit_v3` |
| **v4.0.0** | `v4.0.0` | Full Workflow v4 | Synced v4 | Module-first stage order, `✕` file deletion, sequential workflow updates, TDR $Z_{11}(t)$ in $\Omega$ | `IEEE_P370_Toolkit_v4` |
| **v5.0.0** | `v5.0.0` | Dual De-embed + Export | Synced v5 | New `S-parameter de-embedding` (`FIX1-DUT-FIX2`) module, `IEEE370 2X THRU` rename, `.sNp` Export button | `IEEE_P370_Toolkit_v5` |

---

## Detailed Engineering Updates

### Version 5.0.0 — Direct S-Parameter De-embedding & `.sNp` Export (`2026-12-14`)
- **Motivation:** Support engineers who already possess characterized `FIX1.s2p`, `FIX2.s2p`, and `FIX1-DUT-FIX2.s2p` files without needing a `2X-Thru` extraction step, and make exporting the resulting DUT `.sNp` file a single click.
- **Engineering Changes:**
  - Added independent module `modules/s_parameter_deembedding/` (`metadata.yaml` + `algorithm.py`) using Dobrowolski wave transfer ($\mathbf{T}$-matrix) cascade inversion with `np.linalg.pinv` fallback, automatic cubic frequency interpolation, $Z_0$ renormalization, and optional `FIX2` port-flipping.
  - Updated Stage 3 (Upload) to show two mutually-exclusive sections: **`IEEE370 2X THRU`** and **`S-parameter de-embedding`**, automatically synchronized with Stage 2 Module Selection and the Engineering Workflow panel.
  - Added **`💾 Export De-embedded DUT (.sNp)`** button in Stage 6 (Run) and Stage 7 (Results) for both Desktop and Web apps.
- **Verification:**
  - `pytest tests/ -v`: **23 / 23 passed**.
  - Synthetic asymmetric `FIX1 ** DUT ** FIX2` recovery error: **< -120 dB** (standard and flipped `FIX2`).
  - Frequency grid interpolation + $Z_0 = 75\ \Omega \to 50\ \Omega$ alignment recovery error: **< -60 dB**.
  - IEEE P370 benchmark validation: `S11`/`S22` mean error **-44.05 dB**, `S21`/`S12` max error **-56.77 dB**.

### Version 4.0.0 — Workflow UX, Real-Time Progress & TDR Impedance (`2026-08-02`)
- **Update 4.1 (Frozen Discovery Fix):** Added static fallback module registration in `ModuleRegistry` so PyInstaller executables always populate the module dropdown.
- **Update 4.2 (Pipeline Reorder & File Management):** Reordered stages to `Mode -> Module -> Upload -> Validation -> Configure -> Run -> Results`, added square `✕` file deletion buttons, optional Reference DUT guidance, and automated tab switching.
- **Update 4.3 (Sequential Workflow Rendering & Text-Overlap Fix):** Added `progress_callback` step dispatching and refactored `EngineeringWorkflowPanel` to update persistent `QLabel` instances in place rather than recreating/destroying labels via `deleteLater()`. Preserved completed state in Stage 6 once results exist.
- **Update 4.4 (TDR Impedance Profiling):** Standardized `SIPlotter.plot_tdr_impedance()` to display $Z_{11}(t)$ in Ohms ($\Omega$) — showing `FIX-DUT-FIX` in Stage 6 (Run) and `De-embedded DUT` (vs Reference DUT) in Stage 7 (Results).
- **Update 4.5 (Web App Sync):** Brought `web/app.py` to full Version 4 feature parity.

### Version 3.0.0 — Improved Continuous-Time Error-Box Extraction (`2026-08-01`)
- Analyzed and replicated the IEEE P370 continuous-time gating section of `IEEEP370Example.m`.
- Achieved benchmark acceptance criteria: `S11`/`S22` mean error **< -40 dB** and `S21`/`S12` max error **< -50 dB**.
- Packaged standalone Windows Desktop executable `IEEE_P370_Toolkit_v3`.

### Version 2.0.0 — Interactive Plotting & Ribbon Ergonomics (`2026-07-31`)
- Fixed Pipeline Ribbon vertical bloat (`48 px` fixed height).
- Fixed module selection popup bug in Desktop app.
- Integrated Plotly HTML rendering in `PlotWorkspace` via `QWebEngineView`.

### Version 1.0.0 — Foundation & Modular Architecture (`2026-07-30`)
- Established `core/`, `modules/`, `desktop/`, `web/`, and `tests/` layered structure per `AGENTS.md`.
- Implemented core Touchstone I/O, validation framework, vector fitting engine, and initial IEEE P370 2X-Thru module.

---

## Upcoming Roadmap (v6.0.0+)

Planned modules tracked for future releases (from engineering roadmap notes):
1. **Asymmetric 2X-Thru De-embedding** — Support separate `2X-Thru Fix A` and `2X-Thru Fix B` calibration structures.
2. **1X Open & Short De-embedding** — Extract fixture error boxes from single-ended/differential 1X reflection standards.
3. **Peeling Algorithm TDR** — Layer-peeling impedance profile extraction removing multiple reflections for high-accuracy PCB stackup characterization.
4. **Mixed-Mode & Channel Compliance** — Full 4-port single-ended $\leftrightarrow$ mixed-mode (`SDD`, `SDC`, `SCD`, `SCC`) conversion and COM metrics.
