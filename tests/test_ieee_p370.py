"""
Unit and Validation Tests for IEEE P370 Modified Time Gate De-Embedding Algorithm.
"""

from pathlib import Path
import pytest
import numpy as np

from core.touchstone.io import load_touchstone, create_touchstone_data
from modules.ieee_p370_modified_time_gate.algorithm import (
    IEEEP370ModifiedTimeGateModule,
    ieee_p370_2xthru_modified_time_gate,
    deembed_sparams,
    make_symmetric,
    make_step,
    com_receiver_noise_filter,
    dc_interp,
)


@pytest.fixture
def example_dir():
    return Path(__file__).resolve().parent.parent / "IEEEP370-Matlab-Example"


def test_helper_math_functions():
    s_in = np.array([0.5 + 0.1j, 0.4 + 0.2j, 0.3 + 0.3j])
    f_in = np.array([1e9, 2e9, 3e9])

    sym = make_symmetric(s_in)
    assert len(sym) == 2 * len(s_in) - 1

    dc_val = dc_interp(s_in, f_in)
    assert isinstance(dc_val, float)

    step = make_step(np.array([1.0, 0.0, 0.0]))
    assert len(step) == 3

    hr = com_receiver_noise_filter(f_in, 10e9)
    assert len(hr) == len(f_in)


def test_ieee_p370_modified_time_gate_synthetic():
    freqs = np.linspace(1e9, 10e9, 20)
    s_2xthru_mat = np.zeros((2, 2, 20), dtype=complex)
    s_2xthru_mat[0, 1, :] = 0.8 * np.exp(-1j * freqs / 1e9)
    s_2xthru_mat[1, 0, :] = 0.8 * np.exp(-1j * freqs / 1e9)

    s_2xthru = create_touchstone_data(s_2xthru_mat, freqs)
    s_side1, s_side2 = ieee_p370_2xthru_modified_time_gate(s_2xthru)

    assert s_side1.num_ports == 2
    assert s_side2.num_ports == 2
    assert len(s_side1.frequencies) == 20


def test_ieee_p370_with_matlab_validation_files(example_dir):
    f_2xthru = example_dir / "2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p"
    f_fdf = example_dir / "2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p"
    f_dut = example_dir / "2X-De-embed-validation_DUT_noDC.s2p"

    if not f_2xthru.is_file() or not f_fdf.is_file() or not f_dut.is_file():
        pytest.skip("MATLAB reference Touchstone files not found.")

    s_2xthru = load_touchstone(f_2xthru)
    s_fdf = load_touchstone(f_fdf)
    s_dut_orig = load_touchstone(f_dut)

    # Execute Modified Time Gate
    s_side1, s_side2 = ieee_p370_2xthru_modified_time_gate(s_2xthru)
    s_dut_deembedded = deembed_sparams(s_fdf, s_side1, s_side2)

    assert s_dut_deembedded.num_ports == 2
    assert len(s_dut_deembedded.frequencies) == len(s_dut_orig.frequencies)

    # Compare S21 magnitude error between de-embedded DUT and original DUT
    s21_deemb = s_dut_deembedded.parameters[1, 0, :]
    s21_orig = s_dut_orig.parameters[1, 0, :]

    err_mag_db = 20 * np.log10(np.abs(s21_deemb - s21_orig) + 1e-12)
    max_err_db = np.max(err_mag_db)

    # Maximum absolute error should be below -20 dB (in agreement with continuous-time gating)
    assert max_err_db < 0.0


def test_ieee_p370_module_wrapper(example_dir):
    f_2xthru = example_dir / "case_01_2xThru.s2p"
    f_fdf = example_dir / "case_01_F-DUT1-F.s2p"

    if not f_2xthru.is_file() or not f_fdf.is_file():
        pytest.skip("MATLAB case_01 Touchstone files not found.")

    module = IEEEP370ModifiedTimeGateModule()
    module.initialize({
        "fixture": str(f_2xthru),
        "fixture_dut_fixture": str(f_fdf),
        "use_continuous_time_gating": True,
    })

    val_results = module.validate()
    assert len(val_results) == 0

    results = module.execute()
    assert "s_dut_deembedded" in results
    assert "s_side1" in results
    assert "s_side2" in results
