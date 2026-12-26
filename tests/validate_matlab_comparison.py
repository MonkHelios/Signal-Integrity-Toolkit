"""
Phase 4 MATLAB Numerical Validation & Verification Script.

Executes point-by-point numerical comparison between Python IEEE P370 Modified Time Gate
de-embedding results and MATLAB reference datasets located in IEEP370-Matlab-Example/.
Generates qualitative comparison plots and quantitative error artifacts.
"""

import sys
from pathlib import Path

# Ensure root package is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from core.touchstone.io import load_touchstone, TouchstoneData
from modules.ieee_p370_modified_time_gate.algorithm import (
    ieee_p370_2xthru_modified_time_gate,
    deembed_sparams,
)


def run_matlab_validation():
    base_dir = Path(__file__).resolve().parent.parent
    matlab_dir = base_dir / "IEEEP370-Matlab-Example"
    out_dir = base_dir / "tests" / "validation_results"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Load Touchstone validation files
    f_2xthru = matlab_dir / "2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p"
    f_fdf = matlab_dir / "2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p"
    f_dut_orig = matlab_dir / "2X-De-embed-validation_DUT_noDC.s2p"

    print(f"Loading 2X-Thru: {f_2xthru.name}")
    print(f"Loading FIX-DUT-FIX: {f_fdf.name}")
    print(f"Loading Original DUT: {f_dut_orig.name}")

    ts_2xthru = load_touchstone(f_2xthru)
    ts_fdf = load_touchstone(f_fdf)
    ts_dut_orig = load_touchstone(f_dut_orig)

    # 2. Execute Python IEEE P370 Modified Time Gate Algorithm (Version 3 Continuous-Time Gating)
    s_side1, s_side2 = ieee_p370_2xthru_modified_time_gate(ts_2xthru, use_continuous_time_gating=True)
    ts_dut_deembedded = deembed_sparams(ts_fdf, s_side1, s_side2)

    freqs = ts_dut_deembedded.frequencies / 1e9  # Convert to GHz
    s_deemb = ts_dut_deembedded.parameters       # shape (2, 2, n_freq)
    s_orig = ts_dut_orig.parameters               # shape (2, 2, n_freq)

    # 3. Calculate Point-by-Point Error Metrics
    err_stats = {}
    port_names = [("S11", 0, 0), ("S12", 0, 1), ("S21", 1, 0), ("S22", 1, 1)]

    for name, r, c in port_names:
        diff = s_deemb[r, c, :] - s_orig[r, c, :]
        abs_err_db = 20 * np.log10(np.abs(diff) + 1e-12)
        max_err = float(np.max(abs_err_db))
        mean_err = float(np.mean(abs_err_db))
        rms_err = float(np.sqrt(np.mean(abs_err_db**2)))

        err_stats[name] = {
            "max_db": max_err,
            "mean_db": mean_err,
            "rms_db": rms_err,
            "abs_err_db": abs_err_db,
        }
        print(f"  {name} Error -> Max: {max_err:.2f} dB, Mean: {mean_err:.2f} dB, RMS: {rms_err:.2f} dB")

    # 4. Generate Qualitative Comparison Plot (Subplots for S11, S12, S21, S22)
    fig_comp = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=("S11 Magnitude (dB)", "S12 Magnitude (dB)", "S21 Magnitude (dB)", "S22 Magnitude (dB)"),
    )

    for name, r, c in port_names:
        row_idx = 1 if r == 0 else 2
        col_idx = 1 if c == 0 else 2
        show_leg = (r == 0 and c == 0)

        fig_comp.add_trace(
            go.Scatter(
                x=freqs,
                y=20 * np.log10(np.abs(s_deemb[r, c, :]) + 1e-12),
                mode="lines",
                name="Python De-embedded",
                line=dict(color="#1f77b4", width=2),
                showlegend=show_leg,
            ),
            row=row_idx,
            col=col_idx,
        )

        fig_comp.add_trace(
            go.Scatter(
                x=freqs,
                y=20 * np.log10(np.abs(s_orig[r, c, :]) + 1e-12),
                mode="lines",
                name="Original Expected DUT",
                line=dict(color="#ff7f0e", width=2, dash="dash"),
                showlegend=show_leg,
            ),
            row=row_idx,
            col=col_idx,
        )

        fig_comp.update_xaxes(title_text="Frequency (GHz)", row=row_idx, col=col_idx)
        fig_comp.update_yaxes(title_text="Magnitude (dB)", row=row_idx, col=col_idx)

    fig_comp.update_layout(
        title_text="Qualitative Results: Python IEEE P370 Modified Time Gate vs Original DUT (Version 3)",
        template="plotly_white",
        height=700,
    )

    comp_html = out_dir / "qualitative_comparison.html"
    fig_comp.write_html(str(comp_html))
    print(f"Saved qualitative comparison HTML: {comp_html.name}")

    # 5. Generate Quantitative Error Plot
    fig_err = make_subplots(
        rows=2,
        cols=2,
        subplot_titles=("S11 Absolute Error", "S12 Absolute Error", "S21 Absolute Error", "S22 Absolute Error"),
    )

    for name, r, c in port_names:
        row_idx = 1 if r == 0 else 2
        col_idx = 1 if c == 0 else 2

        fig_err.add_trace(
            go.Scatter(
                x=freqs,
                y=err_stats[name]["abs_err_db"],
                mode="lines",
                name=f"{name} Error",
                line=dict(color="#d62728", width=1.5),
                showlegend=False,
            ),
            row=row_idx,
            col=col_idx,
        )

        fig_err.update_xaxes(title_text="Frequency (GHz)", row=row_idx, col=col_idx)
        fig_err.update_yaxes(title_text="Absolute Error (dB)", row=row_idx, col=col_idx)

    fig_err.update_layout(
        title_text="Quantitative Results: Absolute Error (dB) across Frequency (Version 3)",
        template="plotly_white",
        height=700,
    )

    err_html = out_dir / "quantitative_error.html"
    fig_err.write_html(str(err_html))
    print(f"Saved quantitative error HTML: {err_html.name}")

    # 6. Verify Version 3 Numerical Acceptance Thresholds
    # S11 & S22 mean error < -40.0 dB, S21 max error < -50.0 dB
    mean_s11_err = err_stats["S11"]["mean_db"]
    mean_s22_err = err_stats["S22"]["mean_db"]
    max_s21_err = err_stats["S21"]["max_db"]

    assert mean_s11_err < -40.0, f"S11 mean error {mean_s11_err:.2f} dB exceeds -40.0 dB limit."
    assert mean_s22_err < -40.0, f"S22 mean error {mean_s22_err:.2f} dB exceeds -40.0 dB limit."
    assert max_s21_err < -50.0, f"S21 max error {max_s21_err:.2f} dB exceeds -50.0 dB limit."

    print("\n========================================================")
    print("MATLAB NUMERICAL VALIDATION SUCCESSFUL!")
    print("========================================================")

    return err_stats


if __name__ == "__main__":
    run_matlab_validation()
