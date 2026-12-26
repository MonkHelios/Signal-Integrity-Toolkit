# Module 1: IEEE P370 Modified Time Gate (`IEEE370 2X THRU`)

**Module ID:** `ieee_p370_modified_time_gate`  
**Category:** Frequency Domain / Fixture De-embedding

Extracts Side 1 (`FIX1`) and Side 2 (`FIX2`) fixture error boxes from a `2X-Thru` calibration structure using continuous-time Laplace domain gating and de-embeds them from a total `FIX-DUT-FIX` measurement.

---

## Inputs & Outputs

| Role | Parameter ID | Type | Required |
| :--- | :--- | :--- | :---: |
| 2X-Thru Calibration Fixture | `fixture` | `.s2p` | Yes |
| Total Measurement (`FIX-DUT-FIX`) | `fixture_dut_fixture` | `.s2p` | Yes |
| Benchmark Reference DUT | `reference` | `.s2p` | Optional |
| Continuous-Time Gating Toggle | `use_continuous_time_gating` | `boolean` (default `True`) | No |

**Outputs:** `s_side1` (FIX1 error box), `s_side2` (FIX2 error box), `s_dut_deembedded` (exportable `.sNp`), `s_fdf`, `s_2xthru`.

---

## Algorithm Workflow (9 Steps)

1. **Load Touchstone** — Reads `2X-Thru` and `FIX-DUT-FIX` `.s2p` networks (`core.touchstone.io.load_touchstone`).
2. **Validate** — Evaluates passivity ($\sigma_{\max} \le 1$), reciprocity, and frequency grid uniformity.
3. **Estimate Delay** — Extrapolates $S_{21}(0)$ (`dc_interp`), builds Hermitian spectrum (`make_symmetric`), and finds peak delay index $x = \arg\max(\text{IFFT}(S_{21}))$.
4. **Estimate Impedance** — Estimates $S_{11}(0)$ via Newton–Raphson with COM Bessel–Thomson filter (`dc_estimate`), computes step response (`make_step`), evaluates $Z_{11x} = \operatorname{Re}[Z_{11}(x)]$, and renormalizes the 2X-Thru to $Z_{11x}$.
5. **Rational Fit** — Fits a continuous-time pole–residue model to $S_{11r}$ and $S_{22r}$ via `RationalFitEngine.fit()` (`skrf.vectorFitting.VectorFitting`).
6. **Continuous-Time Model** — Evaluates analytical Laplace gate $F_{\text{gate}}(s) = \sum_k \frac{c_k}{s - a_k} e^{a_k t_n} e^{-(t_d + t_n)s}$ starting at half-delay $t_n$.
7. **Generate Error Boxes** — Computes $e_{001}, e_{002}, e_{111}, e_{112}, e_{01}, e_{10}$, restores DC/original grid, and renormalizes back to $50\ \Omega$.
8. **De-embed DUT** — Computes $\mathbf{T}_{\text{DUT}} = \mathbf{T}_{\text{side1}}^{-1}\,\mathbf{T}_{\text{FDF}}\,\mathbf{T}_{\text{side2}}^{-1}$ (`deembed_sparams`).
9. **Compare Results** — Generates Frequency S-parameter, Error (dB), and TDR impedance ($Z_{11}(t)$) plots.

---

## Key Functions in `algorithm.py`

- `ieee_p370_2xthru_modified_time_gate(s_2xthru, use_continuous_time_gating)` — Core error-box extraction engine.
- `deembed_sparams(s_fdf, s_side1, s_side2)` — Wave transfer matrix cascade inversion.
- `dc_interp(sin, f)` / `dc_estimate(s, f)` — Cubic spline and Newton–Raphson DC point estimators.
- `com_receiver_noise_filter(f, fr)` — IEEE 802.3 Clause 93A Bessel–Thomson filter.
- `make_symmetric(nonsymmetric)` / `make_step(impulse)` — Hermitian spectrum builder and step convolution.
