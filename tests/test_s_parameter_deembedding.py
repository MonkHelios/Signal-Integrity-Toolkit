"""
Unit and Validation Tests for Direct S-Parameter De-Embedding (FIX1-DUT-FIX2).

Validates:
- Exact numerical recovery of DUT from synthetic asymmetric FIX1 ** DUT ** FIX2 cascade (< -120 dB error)
- Flipped FIX2 port orientation handling (Port 1 <-> Port 2)
- Automatic frequency grid cubic interpolation & Z0 renormalization alignment
- End-to-end module validation with IEEE P370 reference fixture/DUT files (< -40 dB error)
- Validation error reporting on missing input files and port mismatches
"""

from pathlib import Path
import tempfile
import numpy as np
import pytest
import skrf

from core.touchstone.io import TouchstoneData, create_touchstone_data, load_touchstone
from modules.ieee_p370_modified_time_gate.algorithm import ieee_p370_2xthru_modified_time_gate
from modules.s_parameter_deembedding.algorithm import (
    SParameterDeembeddingModule,
    deembed_fix1_dut_fix2,
    flip_network_ports,
    align_network_to_reference,
)


def _make_lossy_line(freqs: np.ndarray, length_m: float, z_line: float, z0: float = 50.0, alpha: float = 0.5) -> TouchstoneData:
    """Create a realistic passive, reciprocal, non-trivial 2-port transmission line network."""
    # Use slight impedance mismatch to produce realistic non-zero S11/S22 reflections
    media_line = skrf.media.DefinedGammaZ0(
        frequency=skrf.Frequency.from_f(freqs, unit="Hz"),
        z0=z_line,
        gamma=alpha + 1j * 2.0 * np.pi * freqs / 1.5e8,
    )
    net = media_line.line(length_m, unit="m")
    net.renormalize(z0)
    return TouchstoneData(net)


def test_exact_asymmetric_fix1_dut_fix2_deembedding():
    """De-embedding synthetic FIX1 ** DUT ** FIX2 should recover DUT to machine precision."""
    freqs = np.linspace(100e6, 20e9, 200)

    # Asymmetric left & right fixtures with distinct lengths and impedances
    fix1 = _make_lossy_line(freqs, length_m=0.015, z_line=46.0, alpha=0.8)
    dut = _make_lossy_line(freqs, length_m=0.030, z_line=53.5, alpha=1.2)
    fix2 = _make_lossy_line(freqs, length_m=0.022, z_line=48.0, alpha=0.6)

    net_total = fix1.network ** dut.network ** fix2.network
    ts_fdf = TouchstoneData(net_total)

    ts_recovered = deembed_fix1_dut_fix2(ts_fdf, fix1, fix2)

    assert ts_recovered.num_ports == 2
    assert len(ts_recovered.frequencies) == len(freqs)

    max_err_db = float(
        np.max(20.0 * np.log10(np.abs(ts_recovered.parameters - dut.parameters) + 1e-15))
    )
    assert max_err_db < -120.0, f"Expected machine-precision recovery (<-120 dB), got {max_err_db:.2f} dB"


def test_flipped_fix2_port_orientation():
    """Verify flip_fix2_ports=True recovers DUT when FIX2 was characterized with Port 1 on outer side."""
    freqs = np.linspace(100e6, 15e9, 150)

    # Create an asymmetric FIX2 (cascade of two different sections so S11 != S22)
    seg_a = _make_lossy_line(freqs, length_m=0.010, z_line=44.0, alpha=0.5)
    seg_b = _make_lossy_line(freqs, length_m=0.012, z_line=57.0, alpha=0.9)
    fix2_cascade = TouchstoneData(seg_a.network ** seg_b.network)

    fix1 = _make_lossy_line(freqs, length_m=0.014, z_line=47.0, alpha=0.7)
    dut = _make_lossy_line(freqs, length_m=0.025, z_line=52.0, alpha=1.0)

    ts_fdf = TouchstoneData(fix1.network ** dut.network ** fix2_cascade.network)

    # Simulate user having FIX2 saved with Port 1 on outer side (flipped relative to cascade)
    fix2_outer_port1 = flip_network_ports(fix2_cascade)

    ts_recovered = deembed_fix1_dut_fix2(ts_fdf, fix1, fix2_outer_port1, flip_fix2_ports=True)
    max_err_db = float(
        np.max(20.0 * np.log10(np.abs(ts_recovered.parameters - dut.parameters) + 1e-15))
    )
    assert max_err_db < -120.0, f"Expected <-120 dB recovery with flipped FIX2, got {max_err_db:.2f} dB"


def test_frequency_grid_interpolation_and_z0_alignment():
    """Verify automatic frequency interpolation and Z0 renormalization when fixtures differ from FDF."""
    freqs_fdf = np.linspace(1e9, 10e9, 91)
    freqs_fix = np.linspace(0.5e9, 12e9, 231)  # finer/wider grid covering FDF

    fix1_75 = _make_lossy_line(freqs_fix, length_m=0.012, z_line=48.0, z0=75.0, alpha=0.5)
    fix2_75 = _make_lossy_line(freqs_fix, length_m=0.018, z_line=52.0, z0=75.0, alpha=0.5)

    # Build ground-truth total network on freqs_fdf at 50 ohms
    fix1_ref = align_network_to_reference(fix1_75, _make_lossy_line(freqs_fdf, 0.01, 50.0, z0=50.0))
    fix2_ref = align_network_to_reference(fix2_75, _make_lossy_line(freqs_fdf, 0.01, 50.0, z0=50.0))
    dut = _make_lossy_line(freqs_fdf, length_m=0.020, z_line=54.0, z0=50.0, alpha=0.8)

    ts_fdf = TouchstoneData(fix1_ref.network ** dut.network ** fix2_ref.network)

    ts_recovered = deembed_fix1_dut_fix2(ts_fdf, fix1_75, fix2_75, auto_interpolate_freq=True)
    max_err_db = float(
        np.max(20.0 * np.log10(np.abs(ts_recovered.parameters - dut.parameters) + 1e-15))
    )
    assert max_err_db < -60.0, f"Expected <-60 dB after grid/Z0 alignment, got {max_err_db:.2f} dB"


def test_module_wrapper_with_ieee_p370_benchmark_files():
    """
    Use extracted FIX1 & FIX2 error boxes from IEEE P370 validation 2X-Thru, write them
    to .s2p files, run SParameterDeembeddingModule on FIX1-DUT-FIX2 + FIX1 + FIX2,
    and verify S11 & S22 residual error vs Reference DUT is < -40 dB.
    """
    example_dir = Path(__file__).resolve().parent.parent / "IEEEP370-Matlab-Example"
    f_2xthru = example_dir / "2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p"
    f_fdf = example_dir / "2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p"
    f_dut = example_dir / "2X-De-embed-validation_DUT_noDC.s2p"

    if not f_2xthru.is_file() or not f_fdf.is_file() or not f_dut.is_file():
        pytest.skip("MATLAB reference Touchstone files not found.")

    s_2xthru = load_touchstone(f_2xthru)
    s_dut_ref = load_touchstone(f_dut)
    s_side1, s_side2 = ieee_p370_2xthru_modified_time_gate(s_2xthru, use_continuous_time_gating=True)

    with tempfile.TemporaryDirectory() as tmpdir:
        p_fix1 = Path(tmpdir) / "FIX1.s2p"
        p_fix2 = Path(tmpdir) / "FIX2.s2p"
        s_side1.write_touchstone(p_fix1)
        s_side2.write_touchstone(p_fix2)

        progress_log = []
        module = SParameterDeembeddingModule()
        module.initialize({
            "sparam_fdf": str(f_fdf),
            "sparam_fix1": str(p_fix1),
            "sparam_fix2": str(p_fix2),
            "flip_fix2_ports": False,
            "auto_interpolate_freq": True,
        })

        assert module.validate() == []

        results = module.execute(
            progress_callback=lambda sid, idx, total, name: progress_log.append((sid, idx, total, name))
        )

        assert len(progress_log) == 6
        assert "s_dut_deembedded" in results
        assert "s_fdf" in results

        s_deemb = results["s_dut_deembedded"]
        s11_mean_err_db = float(np.mean(20.0 * np.log10(np.abs(s_deemb.parameters[0, 0, :] - s_dut_ref.parameters[0, 0, :]) + 1e-12)))
        s22_mean_err_db = float(np.mean(20.0 * np.log10(np.abs(s_deemb.parameters[1, 1, :] - s_dut_ref.parameters[1, 1, :]) + 1e-12)))
        s21_max_err_db = float(np.max(20.0 * np.log10(np.abs(s_deemb.parameters[1, 0, :] - s_dut_ref.parameters[1, 0, :]) + 1e-12)))

        assert s11_mean_err_db < -40.0, f"S11 mean error {s11_mean_err_db:.2f} dB exceeds -40 dB metric"
        assert s22_mean_err_db < -40.0, f"S22 mean error {s22_mean_err_db:.2f} dB exceeds -40 dB metric"
        assert s21_max_err_db < -50.0, f"S21 max error {s21_max_err_db:.2f} dB exceeds -50 dB metric"

        # Verify Touchstone export
        exported = module.export("s2p", tmpdir)
        assert Path(exported).is_file()


def test_module_validation_missing_files():
    module = SParameterDeembeddingModule()
    module.initialize({"sparam_fdf": "some_fdf.s2p"})
    issues = module.validate()
    assert len(issues) == 2
    assert all(i["severity"] == "error" for i in issues)
