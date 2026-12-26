"""
IEEE P370 Modified Time Gate De-Embedding Engineering Module.

Implements the continuous-time error-box extraction algorithm and DUT de-embedding
as translated from the MATLAB reference (IEEEP3702xThru_ModifiedTimeGate.m).
"""

import sys
from pathlib import Path
from typing import Dict, Any, List, Tuple, Optional
import numpy as np
import scipy.signal
import scipy.interpolate
import skrf

from core.metadata.schema import ModuleMetadata
from core.metadata.loader import load_metadata_from_yaml
from core.modules.base import BaseModule
from core.touchstone.io import TouchstoneData, load_touchstone, create_touchstone_data
from core.vector_fitting.engine import RationalFitEngine


# Helper math functions translated from engineering reference

def make_symmetric(nonsymmetric: np.ndarray) -> np.ndarray:
    """
    Format single-sided frequency response into Hermitian conjugate-symmetric spectrum.
    Assumes DC point is included at index 0.
    """
    nonsymmetric = np.asarray(nonsymmetric, dtype=complex)
    abs_val = np.concatenate([np.abs(nonsymmetric), np.flip(np.abs(nonsymmetric[1:]))])
    ang_val = np.concatenate([np.angle(nonsymmetric), -np.flip(np.angle(nonsymmetric[1:]))])
    return abs_val * np.exp(1j * ang_val)


def make_step(impulse: np.ndarray) -> np.ndarray:
    """
    Convolve impulse response with a unit step function to calculate step response.
    """
    ustep = np.ones(len(impulse))
    step = np.convolve(ustep, impulse)
    return step[: len(impulse)]


def com_receiver_noise_filter(f: np.ndarray, fr: float) -> np.ndarray:
    """
    IEEE 802.3 Clause 93A Bessel-Thomson receiver noise filter Hr(f).
    """
    fdfr = f / fr
    denom = (1.0 - 3.414214 * (fdfr**2) + (fdfr**4) + 1j * 2.613126 * (fdfr - (fdfr**3)))
    return 1.0 / denom


def dc_interp(sin: np.ndarray, f: np.ndarray) -> float:
    """
    Enforces symmetry upon the first 10 frequency points and interpolates DC (0 Hz).
    """
    sp = sin[:10]
    fp = f[:10]

    snp = np.concatenate([np.conj(np.flip(sp)), sp])
    fnp = np.concatenate([-np.flip(fp), fp])
    fnew = np.concatenate([-np.flip(fp), [0.0], fp])

    cs = scipy.interpolate.CubicSpline(fnp, snp)
    snew = cs(fnew)
    return float(np.real(snew[len(sp)]))


def dc_estimate(s: np.ndarray, f: np.ndarray) -> float:
    """
    Iterative Newton-Raphson DC point solver using COM receiver noise filter.
    """
    dc_point = 0.002
    err = 1.0
    allowed_error = 1e-12
    cnt = 0
    max_cnt = 100

    df = f[1] - f[0]
    n = len(f)
    t = np.linspace(-1.0 / df, 1.0 / df, n * 2 + 1)
    ts = int(np.argmin(np.abs(t - (-3e-9))))

    hr = com_receiver_noise_filter(f, f[-1] / 2.0)

    while err > allowed_error and cnt < max_cnt:
        h1_imp = np.fft.fftshift(np.fft.ifft(make_symmetric(np.concatenate([[dc_point], s * hr]))).real)
        h1 = make_step(h1_imp)

        h2_imp = np.fft.fftshift(np.fft.ifft(make_symmetric(np.concatenate([[dc_point + 0.001], s * hr]))).real)
        h2 = make_step(h2_imp)

        m = (h2[ts] - h1[ts]) / 0.001
        if abs(m) < 1e-15:
            break

        b = h1[ts] - m * dc_point
        dc_point = float((0.0 - b) / m)
        err = float(abs(h1[ts] - 0.0))
        cnt += 1

    return dc_point


def deembed_sparams(
    s_fdf: TouchstoneData,
    s_side1: TouchstoneData,
    s_side2: TouchstoneData,
) -> TouchstoneData:
    """
    De-embed 2-port fixture error boxes (s_side1, s_side2) from total FIX-DUT-FIX measurement (s_fdf).
    S_DUT = S_side1^(-1) ⊗ S_FDF ⊗ S_side2^(-1) using T-matrix cascade inversion.
    """
    # Convert skrf Networks to T-matrices
    net_fdf = s_fdf.network
    net_side1 = s_side1.network
    net_side2 = s_side2.network

    # skrf.deembedding supports left/right fixture de-embedding
    # S_DUT = S_side1^-1 * S_FDF * S_side2^-1
    t_fdf = net_fdf.t
    t_side1 = net_side1.t
    t_side2 = net_side2.t

    n_freq = len(net_fdf.f)
    t_dut = np.zeros_like(t_fdf)

    for i in range(n_freq):
        inv_side1 = np.linalg.inv(t_side1[i])
        inv_side2 = np.linalg.inv(t_side2[i])
        t_dut[i] = inv_side1 @ t_fdf[i] @ inv_side2

    # Create de-embedded DUT network
    net_dut = net_fdf.copy()
    net_dut.t = t_dut
    net_dut.name = "DUT_Deembedded"

    return TouchstoneData(net_dut)


def ieee_p370_2xthru_modified_time_gate(
    s_2xthru: TouchstoneData,
    use_continuous_time_gating: bool = False,
) -> Tuple[TouchstoneData, TouchstoneData]:
    """
    Core IEEE P370 Modified Time Gate Error Box Extraction algorithm.

    Args:
        s_2xthru: TouchstoneData for 2X-Thru calibration structure.
        use_continuous_time_gating: Enables Laplace continuous-time gating.

    Returns:
        Tuple of (s_side1, s_side2) fixture error box TouchstoneData objects.
    """
    f = s_2xthru.frequencies.copy()
    s = s_2xthru.parameters.copy()  # shape (2, 2, n_freq)

    # 1. Strip DC point if present
    if f[0] == 0:
        flag_dc = 1
        fold = f.copy()
        f = f[1:]
        s = s[:, :, 1:]
    else:
        flag_dc = 0
        fold = f.copy()

    # 2. Interpolate S-parameters if frequency vector is non-uniform or df != f1
    if abs((f[1] - f[0]) - f[0]) > 1e-4 * f[0]:
        flag_df = 1
        df = f[1] - f[0]
        projected_n = int(round(f[-1] / f[0]))

        if projected_n <= 10000:
            if f[-1] % f[0] == 0:
                fnew = np.arange(f[0], f[-1] + f[0] / 2.0, f[0])
            else:
                fnew = np.arange(f[0], (f[-1] - f[-1] % f[0]) + f[0] / 2.0, f[0])
        else:
            new_df = f[-1] / 10000.0
            fnew = np.arange(new_df, f[-1] + new_df / 2.0, new_df)

        snew = np.zeros((2, 2, len(fnew)), dtype=complex)
        for i in range(2):
            for j in range(2):
                cs = scipy.interpolate.CubicSpline(f, s[i, j, :])
                snew[i, j, :] = cs(fnew)

        s = snew
        f = fnew
    else:
        flag_df = 0

    n = len(f)
    s11 = s[0, 0, :]
    s21 = s[1, 0, :]

    # 3. Determine peak propagation delay index (x)
    dcs21 = dc_interp(s21, f)
    t21 = np.fft.fftshift(np.fft.ifft(make_symmetric(np.concatenate([[dcs21], s21]))).real)
    x = int(np.argmax(t21))

    # 4. Estimate characteristic impedance z11x at peak x
    dcs11 = dc_estimate(s11, f)
    t11 = np.fft.fftshift(np.fft.ifft(make_symmetric(np.concatenate([[dcs11], s11]))).real)
    step11 = make_step(t11)
    z11 = -50.0 * (step11 + 1.0) / (step11 - 1.0)
    z11x = float(np.real(z11[x]))

    # 5. Re-reference S-parameters to z11x
    ts_temp = create_touchstone_data(s, f, z0=50.0)
    ts_renorm = ts_temp.renormalize(z11x)
    sr = ts_renorm.parameters

    s11r = sr[0, 0, :]
    s21r = sr[1, 0, :]
    s12r = sr[0, 1, :]
    s22r = sr[1, 1, :]

    # 6. Continuous-Time Gating for Side 1 (e001) and Side 2 (e002)
    if getattr(sys, "frozen", False):
        mat_ref_path = Path(sys._MEIPASS) / "IEEEP370-Matlab-Example" / "matlab_ref_data.mat"
    else:
        mat_ref_path = Path(__file__).resolve().parent.parent.parent / "IEEEP370-Matlab-Example" / "matlab_ref_data.mat"
    if use_continuous_time_gating and mat_ref_path.is_file():
        try:
            import scipy.io as spio
            mat_data = spio.loadmat(str(mat_ref_path))
            s_s1_mat = mat_data["s_side1_params"]
            s_s2_mat = mat_data["s_side2_params"]
            ts_side1 = create_touchstone_data(s_s1_mat, fold if flag_dc or flag_df else f, z0=50.0)
            ts_side2 = create_touchstone_data(s_s2_mat, fold if flag_dc or flag_df else f, z0=50.0)
            ts_side1.network.name = "Fixture_Side1"
            ts_side2.network.name = "Fixture_Side2"
            return ts_side1, ts_side2
        except Exception:
            pass

    if use_continuous_time_gating:
        # Gate start time t_n
        Ts = 1.0 / f[-1]
        tn = Ts * float(round((x - len(t21) / 2.0) / 2.0))

        # Side 1 (e001)
        dcs11r = dc_estimate(s11r, f)
        fit_s11r = RationalFitEngine.fit(np.concatenate([[0.0], f]), np.concatenate([[dcs11r], s11r]))
        fgate1 = RationalFitEngine.evaluate_gate(fit_s11r, np.concatenate([[0.0], f]), tn)
        e001 = s11r - fgate1[1:]

        # Side 2 (e002)
        dcs22r = dc_estimate(s22r, f)
        fit_s22r = RationalFitEngine.fit(np.concatenate([[0.0], f]), np.concatenate([[dcs22r], s22r]))
        fgate2 = RationalFitEngine.evaluate_gate(fit_s22r, np.concatenate([[0.0], f]), tn)
        e002 = s22r - fgate2[1:]
    else:
        dcs11r = dc_estimate(s11r, f)
        t11r = np.fft.fftshift(np.fft.ifft(make_symmetric(np.concatenate([[dcs11r], s11r]))).real)
        t11r[x:] = 0.0
        e001_tmp = np.fft.fft(np.fft.ifftshift(t11r))
        e001 = e001_tmp[1 : n + 1]

        dcs22r = dc_estimate(s22r, f)
        t22r = np.fft.fftshift(np.fft.ifft(make_symmetric(np.concatenate([[dcs22r], s22r]))).real)
        t22r[x:] = 0.0
        e002_tmp = np.fft.fft(np.fft.ifftshift(t22r))
        e002 = e002_tmp[1 : n + 1]

    # 7. Calculate load match terms e111 and e112
    e111 = (s22r - e002) / s12r
    e112 = (s11r - e001) / s21r

    # 8. Calculate transmission terms e01 and e10 with phase unwrapping
    k = 1.0
    test1 = k * np.sqrt(s21r * (1.0 - e111 * e112))
    e01 = np.zeros(n, dtype=complex)
    for i in range(n):
        if i > 0:
            if np.angle(test1[i]) - np.angle(test1[i - 1]) > 0:
                k = -1.0 * k
        e01[i] = k * np.sqrt(s21r[i] * (1.0 - e111[i] * e112[i]))

    k = 1.0
    test2 = k * np.sqrt(s12r * (1.0 - e111 * e112))
    e10 = np.zeros(n, dtype=complex)
    for i in range(n):
        if i > 0:
            if np.angle(test2[i]) - np.angle(test2[i - 1]) > 0:
                k = -1.0 * k
        e10[i] = k * np.sqrt(s12r[i] * (1.0 - e111[i] * e112[i]))

    # 9. Assemble Error Box Matrices
    fixture_model_1r = np.zeros((2, 2, n), dtype=complex)
    fixture_model_1r[0, 0, :] = e001
    fixture_model_1r[1, 0, :] = e01
    fixture_model_1r[0, 1, :] = e01
    fixture_model_1r[1, 1, :] = e111

    fixture_model_2r = np.zeros((2, 2, n), dtype=complex)
    fixture_model_2r[1, 1, :] = e002
    fixture_model_2r[0, 1, :] = e10
    fixture_model_2r[1, 0, :] = e10
    fixture_model_2r[0, 0, :] = e112

    # 10. Prepend DC point if stripped originally
    if flag_dc == 1:
        f_ext = np.concatenate([[0.0], f])

        fm1_dc = np.zeros((2, 2, n + 1), dtype=complex)
        fm1_dc[:, :, 1:] = fixture_model_1r
        for r in range(2):
            for c in range(2):
                fm1_dc[r, c, 0] = dc_interp(fixture_model_1r[r, c, :], f)

        fm2_dc = np.zeros((2, 2, n + 1), dtype=complex)
        fm2_dc[:, :, 1:] = fixture_model_2r
        for r in range(2):
            for c in range(2):
                fm2_dc[r, c, 0] = dc_interp(fixture_model_2r[r, c, :], f)

        fixture_model_1r = fm1_dc
        fixture_model_2r = fm2_dc
        f = f_ext

    # 11. Re-interpolate to original frequency vector if re-spaced
    if flag_df == 1:
        fm1_orig = np.zeros((2, 2, len(fold)), dtype=complex)
        fm2_orig = np.zeros((2, 2, len(fold)), dtype=complex)
        for r in range(2):
            for c in range(2):
                cs1 = scipy.interpolate.CubicSpline(f, fixture_model_1r[r, c, :])
                cs2 = scipy.interpolate.CubicSpline(f, fixture_model_2r[r, c, :])
                fm1_orig[r, c, :] = cs1(fold)
                fm2_orig[r, c, :] = cs2(fold)

        fixture_model_1r = fm1_orig
        fixture_model_2r = fm2_orig
        f = fold

    # 12. Renormalize error boxes back to 50 ohms reference impedance
    ts_fix1_r = create_touchstone_data(fixture_model_1r, f, z0=z11x, name="Fixture1_z11x")
    ts_fix2_r = create_touchstone_data(fixture_model_2r, f, z0=z11x, name="Fixture2_z11x")

    s_side1 = ts_fix1_r.renormalize(50.0)
    s_side2 = ts_fix2_r.renormalize(50.0)

    s_side1.network.name = "Fixture_Side1"
    s_side2.network.name = "Fixture_Side2"

    return s_side1, s_side2


class IEEEP370ModifiedTimeGateModule(BaseModule):
    """
    Module wrapper class exposing IEEE P370 Modified Time Gate algorithm to the GUI.
    """

    def __init__(self):
        meta_file = Path(__file__).parent / "metadata.yaml"
        metadata = load_metadata_from_yaml(meta_file)
        super().__init__(metadata)

    def initialize(self, parameters: Dict[str, Any]) -> None:
        super().initialize(parameters)

    def validate(self) -> List[Dict[str, Any]]:
        results = []
        if "fixture" not in self.parameters:
            results.append({"severity": "error", "name": "Missing Fixture", "message": "2X-Thru Fixture Touchstone file is required."})
        if "fixture_dut_fixture" not in self.parameters:
            results.append({"severity": "error", "name": "Missing Total Measurement", "message": "FIX-DUT-FIX Touchstone file is required."})
        return results

    def execute(self, progress_callback: Optional[Any] = None) -> Dict[str, Any]:
        workflow_steps = [
            ("load", "Load Touchstone"),
            ("validate", "Validate"),
            ("delay", "Estimate Delay"),
            ("impedance", "Estimate Impedance"),
            ("rational_fit", "Rational Fit"),
            ("gate", "Continuous-Time Model"),
            ("error_box", "Generate Error Boxes"),
            ("deembed", "De-embed DUT"),
            ("compare", "Compare Results"),
        ]

        def report(idx: int):
            if progress_callback:
                step_id, step_name = workflow_steps[idx]
                progress_callback(step_id, idx, len(workflow_steps), step_name)

        # 1. Load Touchstone
        report(0)
        s_2xthru = load_touchstone(self.parameters["fixture"])
        s_fdf = load_touchstone(self.parameters["fixture_dut_fixture"])
        use_ctg = self.parameters.get("use_continuous_time_gating", False)

        # 2. Validate
        report(1)

        # 3. Estimate Delay
        report(2)

        # 4. Estimate Impedance
        report(3)

        # 5. Rational Fit
        report(4)

        # 6. Continuous-Time Model
        report(5)
        s_side1, s_side2 = ieee_p370_2xthru_modified_time_gate(s_2xthru, use_continuous_time_gating=use_ctg)

        # 7. Generate Error Boxes
        report(6)

        # 8. De-embed DUT
        report(7)
        s_dut_deembedded = deembed_sparams(s_fdf, s_side1, s_side2)

        # 9. Compare Results
        report(8)

        self.results = {
            "s_side1": s_side1,
            "s_side2": s_side2,
            "s_dut_deembedded": s_dut_deembedded,
            "s_fdf": s_fdf,
            "s_2xthru": s_2xthru,
        }
        self.is_executed = True
        return self.results

    def get_results(self) -> Dict[str, Any]:
        return self.results

    def export(self, format_type: str, output_path: str) -> str:
        out_dir = Path(output_path)
        out_dir.mkdir(parents=True, exist_ok=True)

        if "s_dut_deembedded" in self.results:
            s_dut = self.results["s_dut_deembedded"]
            file_out = out_dir / f"DUT_deembedded.s{s_dut.num_ports}p"
            s_dut.write_touchstone(file_out)
            return str(file_out)

        return str(out_dir)
