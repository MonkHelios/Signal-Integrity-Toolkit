# Module 2: Direct S-Parameter De-embedding (`FIX1-DUT-FIX2`)

**Module ID:** `s_parameter_deembedding`  
**Category:** Frequency Domain / Fixture De-embedding

Directly de-embeds known left (`FIX1`) and right (`FIX2`) fixture S-parameter files from a total cascaded `FIX1-DUT-FIX2` measurement using wave transfer ($\mathbf{T}$-matrix) cascade inversion.

---

## Inputs & Outputs

| Role | Parameter ID | Type | Required |
| :--- | :--- | :--- | :---: |
| Total Cascaded Measurement (`FIX1-DUT-FIX2`) | `sparam_fdf` | `.s2p` / `.sNp` | Yes |
| Left Fixture (`FIX1`: Port 1 outer → Port 2 DUT) | `sparam_fix1` | `.s2p` / `.sNp` | Yes |
| Right Fixture (`FIX2`: Port 1 DUT → Port 2 outer) | `sparam_fix2` | `.s2p` / `.sNp` | Yes |
| Benchmark Reference DUT | `sparam_reference` | `.s2p` / `.sNp` | Optional |
| Flip FIX2 Port Order (`Port 1 <-> Port 2`) | `flip_fix2_ports` | `boolean` (default `False`) | No |
| Auto-Interpolate Frequency Grid | `auto_interpolate_freq` | `boolean` (default `True`) | No |

**Outputs:** `s_dut_deembedded` (exportable `.sNp`), `s_side1` (aligned FIX1), `s_side2` (aligned FIX2), `s_fdf`.

---

## Mathematical Procedure (6 Workflow Steps)

1. **Load Touchstone** — Loads `FIX1-DUT-FIX2`, `FIX1`, and `FIX2` via `skrf.Network`.
2. **Validate Datasets** — Checks even port counts, port-count equality across all 3 files, passivity, and reciprocity.
3. **Align Grids & $Z_0$** — Optionally flips `FIX2` ports (`net.flip()`), interpolates fixture frequency grids onto `FIX1-DUT-FIX2` (`net.interpolate(kind="cubic")`), and renormalizes reference impedances (`net.renormalize(z0)`).
4. **Convert to T-Matrices** — Maps each $2N \times 2N$ S-matrix (partitioned into left ports $\text{I}$ and right ports $\text{II}$) to its wave transfer matrix:
   $$\mathbf{T} = \begin{bmatrix} \mathbf{S}_{\text{I,II}} - \mathbf{S}_{\text{I,I}}\mathbf{S}_{\text{II,I}}^{-1}\mathbf{S}_{\text{II,II}} & \mathbf{S}_{\text{I,I}}\mathbf{S}_{\text{II,I}}^{-1} \\ -\mathbf{S}_{\text{II,I}}^{-1}\mathbf{S}_{\text{II,II}} & \mathbf{S}_{\text{II,I}}^{-1} \end{bmatrix}$$
5. **De-embed FIX1 & FIX2** — Computes per-frequency cascade inversion (with `np.linalg.pinv` safeguard for singular bins):
   $$\mathbf{T}_{\text{DUT}}(f_k) = \mathbf{T}_{\text{FIX1}}^{-1}(f_k)\,\mathbf{T}_{\text{total}}(f_k)\,\mathbf{T}_{\text{FIX2}}^{-1}(f_k)$$
   and converts $\mathbf{T}_{\text{DUT}}(f_k) \to \mathbf{S}_{\text{DUT}}(f_k)$.
6. **Generate Results** — Renders DUT Frequency S-parameters, optional benchmark Error (dB), TDR impedance $Z_{11}(t)$, and enables `.sNp` export.

---

## Key Functions in `algorithm.py`

- `deembed_fix1_dut_fix2(s_fdf, s_fix1, s_fix2, flip_fix2_ports, auto_interpolate_freq)` — Pure functional de-embedding API.
- `align_network_to_reference(ts_target, ts_ref, auto_interpolate)` — Frequency grid cubic interpolation & $Z_0$ renormalization.
- `flip_network_ports(ts_data)` — Swaps left/right port ordering when `FIX2` is measured outer-port first.
- `SParameterDeembeddingModule` — `BaseModule` wrapper consumed by Desktop and Web UIs.
