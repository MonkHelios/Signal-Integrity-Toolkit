# Signal Integrity Toolkit (IEEE P370 & S-Parameter Workbench)

[![Version](https://img.shields.io/badge/version-v5.0.0-blue.svg)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/MonkHelios/Signal-Integrity-Toolkit/actions/workflows/ci.yml/badge.svg)](https://github.com/MonkHelios/Signal-Integrity-Toolkit/actions/workflows/ci.yml)

A modular, transparent Python **Signal Integrity (SI) engineering workbench** providing both a **Desktop Application (PySide6)** and a **Web Application (Streamlit)** powered by a **single shared engineering backend**.

Built for Signal Integrity, RF, and High-Speed PCB engineers, the toolkit implements **IEEE P370 2X-Thru fixture de-embedding**, **direct FIX1-DUT-FIX2 S-parameter de-embedding**, **TDR impedance profiling ($Z_{11}(t)$)**, and **automated passivity/reciprocity validation** — without behaving like a black box.

![Desktop Application Preview](Screenshots/Desktop_app.JPG)

---

## Key Features

- **Dual Interface, Single Backend:** Identical engineering algorithms and Plotly charts power both the Desktop app (`desktop/`) and Web app (`web/`).
- **Transparent 7-Stage Pipeline:** `1. Mode` → `2. Module` → `3. Upload` → `4. Validation` → `5. Configure` → `6. Run` → `7. Results`.
- **Real-Time Engineering Workflow Panel:** Displays live sequential execution progress (`□` → `►` → `✓`) for every mathematical step inside the active module.
- **Two Built-in De-embedding Workflows (v5.0):**
  1. **`IEEE370 2X THRU`** — Continuous-time Modified Time Gate error-box extraction & DUT de-embedding (`S11`/`S22` mean error **< -40 dB**, `S21` max error **< -50 dB** vs. MATLAB reference).
  2. **`S-parameter de-embedding`** — Direct `FIX1-DUT-FIX2` T-matrix cascade de-embedding with known `FIX1` and `FIX2` `.sNp` files (`< -120 dB` synthetic recovery precision).
- **Interactive Visualization & Export:** Frequency-domain S-parameters, point-by-point absolute error (dB), TDR impedance profiles $Z_{11}(t)$ in Ohms ($\Omega$), and one-click **Export De-embedded DUT (`.sNp`)**.
- **Standalone Windows Executables:** Pre-packaged `.exe` releases for `v3`, `v4`, and `v5` available on the [GitHub Releases](https://github.com/MonkHelios/Signal-Integrity-Toolkit/releases) page.

---

## Architecture & Module Hierarchy

The toolkit enforces strict separation between UI layers and engineering math. New SI algorithms can be added simply by creating a new folder under `modules/`.

```text
Signal-Integrity-Toolkit/
├── desktop/                              # PySide6 Desktop Workbench (Qt)
│   ├── main.py                           # Main window & 7-stage pipeline controller
│   └── components/                       # PipelineRibbon, ParameterPane, PlotWorkspace,
│                                         # EngineeringWorkflowPanel, SIStatusBar
├── web/                                  # Streamlit Web Workbench
│   └── app.py                            # Web UI synced 1:1 with Desktop v5
├── modules/                              # Pluggable Engineering Modules (auto-discovered)
│   ├── README.md                         # Module contract & guide for adding new modules
│   ├── ieee_p370_modified_time_gate/     # [Implemented] IEEE P370 2X-Thru Modified Time Gate
│   │   ├── metadata.yaml                 # Parameters, workflow steps, plots, tooltips
│   │   ├── algorithm.py                  # Continuous-time gating & error-box extraction
│   │   └── README.md                     # Module math & usage guide
│   └── s_parameter_deembedding/          # [Implemented] Direct FIX1-DUT-FIX2 De-embedding
│       ├── metadata.yaml                 # Parameters, workflow steps, port-flip options
│       ├── algorithm.py                  # Grid/Z0 alignment & T-matrix cascade inversion
│       └── README.md                     # Module math & usage guide
├── core/                                 # Shared Engineering Core Library (GUI-independent)
│   ├── touchstone/io.py                  # TouchstoneData wrapper (load/write/renormalize)
│   ├── validation/framework.py           # Passivity, reciprocity & frequency grid checks
│   ├── vector_fitting/engine.py          # Laplace rational vector fitting & time gating
│   ├── plotting/engine.py                # Unified Plotly S-param, Error & TDR Z11(t) engine
│   ├── modules/                          # BaseModule interface & ModuleRegistry discovery
│   ├── metadata/                         # YAML metadata schema & loader
│   ├── projects/manager.py               # .siproj session persistence
│   ├── settings/manager.py               # Application settings
│   └── logging/logger.py                 # Session logging service
├── tests/                                # Pytest unit, GUI & MATLAB numerical validation
├── scripts/                              # Release automation (publish_release.ps1)
├── docs/                                 # Detailed architecture & specification documents
├── CHANGELOG.md                          # Structured version changelog (v1 → v5)
├── UPDATE_LOG.md                         # Engineering update log & roadmap
└── RELEASING.md                          # Guide for publishing future versions to GitHub
```

### Layered Data Flow

```text
Desktop App (PySide6)   ──┐
                          ├──► Workflow Controller ──► Engineering Modules (modules/)
Web App (Streamlit)     ──┘                                     │
                                                                ▼
                                                    Shared Core Library (core/)
                                                                │
                                                                ▼
                                             NumPy / SciPy / scikit-rf / Plotly
```

### Module Roadmap & Status

| Module | Directory / Target | Category | Status |
| :--- | :--- | :--- | :--- |
| **IEEE P370 Modified Time Gate** (`IEEE370 2X THRU`) | [modules/ieee_p370_modified_time_gate](modules/ieee_p370_modified_time_gate/README.md) | Fixture De-embedding | ✅ Implemented (v1–v5) |
| **S-Parameter De-embedding** (`FIX1-DUT-FIX2`) | [modules/s_parameter_deembedding](modules/s_parameter_deembedding/README.md) | Fixture De-embedding | ✅ Implemented (v5) |
| **Asymmetric 2X-Thru De-embedding** (Fix A + Fix B) | `modules/ieee_p370_asymmetric_2xthru` | Fixture De-embedding | 🔜 Planned |
| **1X Open & Short De-embedding** | `modules/ieee_p370_1x_open_short` | Fixture De-embedding | 🔜 Planned |
| **Peeling Algorithm TDR** | `modules/tdr_peeling` | Time Domain | 🔜 Planned |
| **Mixed-Mode & Channel Compliance (COM)** | `modules/mixed_mode`, `modules/com` | Channel Analysis | 🔜 Planned |

---

## Mathematical Background

### 1. IEEE P370 2X-Thru Modified Time Gate
Extracts left (`FIX1`) and right (`FIX2`) fixture error boxes from a single symmetric `2X-Thru` measurement without DFT circular-windowing ripples:

1. **DC Extrapolation:** Estimates $S_{21}(0)$ via conjugate-symmetric cubic spline interpolation and $S_{11}(0)$ via Newton–Raphson iteration filtered with the IEEE 802.3 Clause 93A Bessel–Thomson receiver filter:
   $$H_r(f) = \frac{1}{1 - 3.414214(f/f_r)^2 + (f/f_r)^4 + j\,2.613126\left[(f/f_r) - (f/f_r)^3\right]}$$
2. **Delay & Impedance Estimation:** Computes the symmetric IFFT impulse response $t_{21}(t)$ to locate peak propagation delay index $x = \arg\max t_{21}$, convolves $t_{11}(t)$ with a unit step to obtain $\text{step}_{11}(t)$, and evaluates the midpoint reference impedance:
   $$Z_{11}(t) = -Z_0\,\frac{\text{step}_{11}(t) + 1}{\text{step}_{11}(t) - 1}, \qquad Z_{11x} = \operatorname{Re}\!\left[Z_{11}(t_x)\right]$$
3. **Continuous-Time Laplace Gating:** Renormalizes the 2X-Thru to $Z_{11x}$, fits a rational pole–residue model $\sum_k \frac{c_k}{s - a_k}$ via vector fitting, and evaluates the analytical continuous-time gate starting at $t_n$:
   $$F_{\text{gate}}(s) = \sum_{k} \frac{c_k}{s - a_k}\,e^{a_k t_n}\,e^{-(t_d + t_n)s}, \qquad s = j 2\pi f$$
4. **Error-Box Assembly:** Extracts reflection terms $e_{001} = S_{11r} - F_{\text{gate},1}$, $e_{002} = S_{22r} - F_{\text{gate},2}$, load match terms $e_{111} = (S_{22r} - e_{002}) / S_{12r}$, $e_{112} = (S_{11r} - e_{001}) / S_{21r}$, and phase-unwrapped transmission terms $e_{01}, e_{10} = \pm\sqrt{S_{21r}(1 - e_{111}e_{112})}$, then renormalizes both error boxes back to $50\ \Omega$.

### 2. Direct S-Parameter De-embedding (`FIX1-DUT-FIX2`)
Given total measurement $\mathbf{S}_{\text{total}}$, left fixture $\mathbf{S}_{\text{FIX1}}$, and right fixture $\mathbf{S}_{\text{FIX2}}$ aligned to a common frequency grid and reference impedance $Z_0$:

1. **S-to-T Wave Transfer Matrix Conversion** (for $2N$-port networks; 2-port form shown):
   $$\mathbf{T} = \frac{1}{S_{21}} \begin{bmatrix} S_{12}S_{21} - S_{11}S_{22} & S_{11} \\ -S_{22} & 1 \end{bmatrix}$$
2. **Cascade Matrix Inversion** at each frequency bin $f_k$:
   $$\mathbf{T}_{\text{DUT}}(f_k) = \mathbf{T}_{\text{FIX1}}^{-1}(f_k)\,\mathbf{T}_{\text{total}}(f_k)\,\mathbf{T}_{\text{FIX2}}^{-1}(f_k)$$
3. **T-to-S Conversion** back to de-embedded DUT S-parameters:
   $$S_{11} = \frac{T_{12}}{T_{22}}, \quad S_{12} = \frac{T_{11}T_{22} - T_{12}T_{21}}{T_{22}}, \quad S_{21} = \frac{1}{T_{22}}, \quad S_{22} = -\frac{T_{21}}{T_{22}}$$

### 3. TDR Impedance Profile ($Z_{11}(t)$) & Dataset Validation
- **TDR Impedance:** Extends $S_{11}(f)$ to DC and Hermitian symmetry, transforms via IFFT to impulse response $h_{11}(t)$, integrates into step response $\rho(t) = (u * h_{11})(t)$, and maps reflection to instantaneous impedance:
  $$Z_{11}(t) = Z_0\,\frac{1 + \rho(t)}{1 - \rho(t)}$$
- **Passivity Check:** Computes singular values at every frequency bin via SVD; passive iff $\sigma_{\max}(\mathbf{S}(f_k)) \le 1.0001$.
- **Reciprocity Check:** Measures port asymmetry $\max_{f} 20\log_{10}|S_{ij}(f) - S_{ji}(f)|$ (Pass: $< -40\ \text{dB}$).

### Benchmark Validation Metrics
| Test Benchmark | Metric | Achieved Result | Threshold |
| :--- | :--- | :---: | :---: |
| IEEE P370 2X-Thru vs. MATLAB Reference DUT | $S_{11}, S_{22}$ Mean Error | **-44.05 dB** | $< -40\ \text{dB}$ |
| IEEE P370 2X-Thru vs. MATLAB Reference DUT | $S_{21}, S_{12}$ Max Error | **-56.77 dB** | $< -50\ \text{dB}$ |
| Direct `FIX1-DUT-FIX2` Synthetic Asymmetric Cascade | Max $|S_{\text{rec}} - S_{\text{true}}|$ | **< -120 dB** | $< -100\ \text{dB}$ |
| Direct `FIX1-DUT-FIX2` with Grid Interp & $Z_0$ Mismatch | Max $|S_{\text{rec}} - S_{\text{true}}|$ | **< -60 dB** | $< -50\ \text{dB}$ |

---

## Libraries & Key Functions Used

| Library | Version | Key Functions / Classes Used | Role in Toolkit |
| :--- | :---: | :--- | :--- |
| **NumPy** | `2.x` | `np.fft.ifft`, `np.fft.fft`, `np.fft.fftshift`, `np.convolve`, `np.linalg.inv`, `np.linalg.pinv`, `np.linalg.svd`, `np.allclose` | Time/frequency transforms, T-matrix inversion, SVD passivity checks |
| **SciPy** | `1.18+` | `scipy.interpolate.CubicSpline`, `scipy.io.loadmat` | DC extrapolation, frequency re-spacing, MATLAB reference loading |
| **scikit-rf (`skrf`)** | `2.x` | `skrf.Network`, `net.t`, `net.renormalize`, `net.interpolate`, `net.flip`, `net.write_touchstone`, `skrf.vectorFitting.VectorFitting` | Touchstone `.sNp` I/O, S↔T conversion, Z0 renormalization, vector fitting |
| **Plotly** | `6.x` | `plotly.graph_objects.Figure`, `go.Scatter`, `make_subplots`, `fig.to_html` | Shared interactive S-parameter, error, and TDR impedance plots |
| **PySide6** | `6.x` | `QMainWindow`, `QSplitter`, `QGroupBox`, `QWebEngineView`, `QFileDialog`, `Signal` | Native Desktop engineering workbench UI |
| **Streamlit** | `1.60+` | `st.tabs`, `st.columns`, `st.file_uploader`, `st.plotly_chart`, `st.download_button` | Interactive browser-based Web workbench |
| **PyYAML** | `6.x` | `yaml.safe_load` | Declarative module `metadata.yaml` parsing |
| **pytest** | `9.x` | `pytest.fixture`, offscreen Qt validation | Automated unit, GUI, and numerical regression testing |
| **PyInstaller** | `6.x` | `IEEE_P370_Toolkit.spec` | Standalone Windows `.exe` distribution builds |

---

## Quick Start

### Option 1 — Download Standalone Windows Executable (No Python Required)
1. Open the [**GitHub Releases**](https://github.com/MonkHelios/Signal-Integrity-Toolkit/releases) page.
2. Download the latest `IEEE_P370_Toolkit_v5_Windows.zip` (previous versions `v4` and `v3` are also archived there).
3. Extract the `.zip` archive and double-click `IEEE_P370_Toolkit.exe`.

### Option 2 — Run from Python Source
```bash
git clone https://github.com/MonkHelios/Signal-Integrity-Toolkit.git
cd Signal-Integrity-Toolkit

python -m venv venv
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# Linux / macOS:
# source venv/bin/activate

pip install -r requirements.txt
```

**Launch Desktop App:**
```bash
python desktop/main.py
```

**Launch Web App:**
```bash
streamlit run web/app.py
```

**Run Validation Test Suite (23 automated tests):**
```bash
pytest tests/ -v
```

---

## Version History & Publishing Future Updates

- **[CHANGELOG.md](CHANGELOG.md)** — Concise release-by-release summary (`v1.0.0` → `v5.0.0`).
- **[UPDATE_LOG.md](UPDATE_LOG.md)** — Detailed engineering update log, bug fixes, and upcoming roadmap.
- **[RELEASING.md](RELEASING.md)** — One-command workflow (`scripts/publish_release.ps1`) to build, tag, and publish future versions (`v6`, `v7`, ...) directly to GitHub.

---

## License

Released under the [MIT License](LICENSE).
