"""
Direct S-Parameter De-Embedding Engineering Module (FIX1-DUT-FIX2).

De-embeds known left (FIX1) and right (FIX2) fixture S-parameter networks
from a total cascaded FIX1-DUT-FIX2 S-parameter measurement using wave
transfer (T-matrix) cascade inversion.
"""

import sys
from pathlib import Path
from typing import Dict, Any, List, Optional
import numpy as np

from core.metadata.loader import load_metadata_from_yaml
from core.modules.base import BaseModule
from core.touchstone.io import TouchstoneData, load_touchstone


def flip_network_ports(ts_data: TouchstoneData) -> TouchstoneData:
    """
    Swap left-side and right-side port ordering of a 2N-port network.

    For a standard 2-port network, swaps Port 1 <-> Port 2 so that a fixture
    characterized from the outer port (Port 1 = outer, Port 2 = DUT side)
    is oriented for right-side cascade de-embedding (Port 1 = DUT side, Port 2 = outer).

    Args:
        ts_data: Input 2N-port TouchstoneData object.

    Returns:
        New TouchstoneData instance with flipped port order.
    """
    net_flipped = ts_data.network.copy()
    net_flipped.flip()
    net_flipped.name = f"{ts_data.name}_flipped"
    return TouchstoneData(net_flipped, ts_data.file_path)


def align_network_to_reference(
    ts_target: TouchstoneData,
    ts_ref: TouchstoneData,
    auto_interpolate: bool = True,
) -> TouchstoneData:
    """
    Align reference impedance (Z0) and frequency grid of ts_target to match ts_ref.

    Args:
        ts_target: Fixture TouchstoneData to align.
        ts_ref: Reference (FIX1-DUT-FIX2) TouchstoneData defining target grid and Z0.
        auto_interpolate: When True, interpolates ts_target onto ts_ref frequencies if they differ.

    Returns:
        Aligned TouchstoneData instance matching ts_ref's frequency grid and Z0.

    Raises:
        ValueError: If port counts mismatch, frequency ranges do not cover ts_ref,
            or frequency grids differ while auto_interpolate is disabled.
    """
    if ts_target.num_ports != ts_ref.num_ports:
        raise ValueError(
            f"Port count mismatch: '{ts_target.name}' has {ts_target.num_ports} ports, "
            f"expected {ts_ref.num_ports} ports to match '{ts_ref.name}'."
        )

    net_aligned = ts_target.network.copy()
    net_ref = ts_ref.network

    # 1. Align frequency grid if points differ
    same_freq = (
        len(net_aligned.f) == len(net_ref.f)
        and np.allclose(net_aligned.f, net_ref.f, rtol=1e-6, atol=1.0)
    )
    if not same_freq:
        if not auto_interpolate:
            raise ValueError(
                f"Frequency grid of '{ts_target.name}' ({len(net_aligned.f)} pts, "
                f"{net_aligned.f[0]/1e9:.3f}-{net_aligned.f[-1]/1e9:.3f} GHz) does not match "
                f"'{ts_ref.name}' ({len(net_ref.f)} pts, "
                f"{net_ref.f[0]/1e9:.3f}-{net_ref.f[-1]/1e9:.3f} GHz)."
            )

        # Verify frequency coverage (allow tiny floating-point tolerance)
        tol = max(1.0, 1e-6 * float(net_ref.f[-1]))
        if net_aligned.f[0] > net_ref.f[0] + tol or net_aligned.f[-1] < net_ref.f[-1] - tol:
            raise ValueError(
                f"Frequency range of '{ts_target.name}' "
                f"({net_aligned.f[0]/1e9:.3f}-{net_aligned.f[-1]/1e9:.3f} GHz) does not cover "
                f"'{ts_ref.name}' ({net_ref.f[0]/1e9:.3f}-{net_ref.f[-1]/1e9:.3f} GHz)."
            )

        interp_kind = "cubic" if len(net_aligned.f) >= 4 else "linear"
        net_aligned = net_aligned.interpolate(net_ref.frequency, kind=interp_kind)

    # 2. Renormalize reference impedance Z0 if different from FIX1-DUT-FIX2
    if not np.allclose(net_aligned.z0, net_ref.z0, rtol=1e-5, atol=1e-5):
        net_aligned.renormalize(net_ref.z0)

    return TouchstoneData(net_aligned, ts_target.file_path)


def deembed_fix1_dut_fix2(
    s_fdf: TouchstoneData,
    s_fix1: TouchstoneData,
    s_fix2: TouchstoneData,
    flip_fix2_ports: bool = False,
    auto_interpolate_freq: bool = True,
) -> TouchstoneData:
    """
    De-embed left fixture (FIX1) and right fixture (FIX2) from total FIX1-DUT-FIX2 S-parameters.

    Uses wave transfer (T-matrix) cascade inversion:
        T_DUT(f) = T_FIX1(f)^(-1) @ T_FDF(f) @ T_FIX2(f)^(-1)

    Args:
        s_fdf: Total cascaded FIX1-DUT-FIX2 TouchstoneData.
        s_fix1: Left fixture (FIX1) TouchstoneData.
        s_fix2: Right fixture (FIX2) TouchstoneData.
        flip_fix2_ports: If True, swaps FIX2 Port 1 <-> Port 2 before de-embedding.
        auto_interpolate_freq: If True, interpolates FIX1/FIX2 onto FIX1-DUT-FIX2 frequency grid.

    Returns:
        De-embedded DUT TouchstoneData.
    """
    if s_fdf.num_ports % 2 != 0:
        raise ValueError(
            f"Cascade de-embedding requires an even number of ports (e.g. 2-port .s2p or 4-port .s4p), "
            f"got {s_fdf.num_ports}-port network."
        )

    fix2_oriented = flip_network_ports(s_fix2) if flip_fix2_ports else s_fix2

    fix1_aligned = align_network_to_reference(s_fix1, s_fdf, auto_interpolate=auto_interpolate_freq)
    fix2_aligned = align_network_to_reference(fix2_oriented, s_fdf, auto_interpolate=auto_interpolate_freq)

    net_fdf = s_fdf.network
    net_fix1 = fix1_aligned.network
    net_fix2 = fix2_aligned.network

    # Convert S-parameters to wave transfer matrices (T-matrices)
    t_fdf = net_fdf.t
    t_fix1 = net_fix1.t
    t_fix2 = net_fix2.t

    n_freq = len(net_fdf.f)
    t_dut = np.zeros_like(t_fdf)

    for i in range(n_freq):
        try:
            inv_fix1 = np.linalg.inv(t_fix1[i])
        except np.linalg.LinAlgError:
            inv_fix1 = np.linalg.pinv(t_fix1[i])

        try:
            inv_fix2 = np.linalg.inv(t_fix2[i])
        except np.linalg.LinAlgError:
            inv_fix2 = np.linalg.pinv(t_fix2[i])

        t_dut[i] = inv_fix1 @ t_fdf[i] @ inv_fix2

    net_dut = net_fdf.copy()
    net_dut.t = t_dut
    net_dut.name = "DUT_Deembedded"

    return TouchstoneData(net_dut)


class SParameterDeembeddingModule(BaseModule):
    """
    Module wrapper exposing direct FIX1-DUT-FIX2 S-parameter de-embedding to the GUI and Web apps.
    """

    def __init__(self):
        meta_file = Path(__file__).parent / "metadata.yaml"
        if not meta_file.is_file() and getattr(sys, "frozen", False):
            meta_file = Path(sys._MEIPASS) / "modules" / "s_parameter_deembedding" / "metadata.yaml"
        metadata = load_metadata_from_yaml(meta_file)
        super().__init__(metadata)

    def initialize(self, parameters: Dict[str, Any]) -> None:
        super().initialize(parameters)

    def validate(self) -> List[Dict[str, Any]]:
        results = []
        if not self.parameters.get("sparam_fdf"):
            results.append({
                "severity": "error",
                "name": "Missing FIX1-DUT-FIX2",
                "message": "FIX1-DUT-FIX2 total measurement Touchstone file is required.",
            })
        if not self.parameters.get("sparam_fix1"):
            results.append({
                "severity": "error",
                "name": "Missing FIX1",
                "message": "FIX1 fixture Touchstone file is required.",
            })
        if not self.parameters.get("sparam_fix2"):
            results.append({
                "severity": "error",
                "name": "Missing FIX2",
                "message": "FIX2 fixture Touchstone file is required.",
            })
        return results

    def execute(self, progress_callback: Optional[Any] = None) -> Dict[str, Any]:
        workflow_steps = [
            ("load", "Load Touchstone"),
            ("validate", "Validate Datasets"),
            ("align", "Align Grids & Z0"),
            ("t_matrix", "Convert to T-Matrices"),
            ("deembed", "De-embed FIX1 & FIX2"),
            ("compare", "Generate Results"),
        ]

        def report(idx: int):
            if progress_callback:
                step_id, step_name = workflow_steps[idx]
                progress_callback(step_id, idx, len(workflow_steps), step_name)

        # 1. Load Touchstone files
        report(0)
        s_fdf = load_touchstone(self.parameters["sparam_fdf"])
        s_fix1 = load_touchstone(self.parameters["sparam_fix1"])
        s_fix2 = load_touchstone(self.parameters["sparam_fix2"])

        flip_fix2 = bool(self.parameters.get("flip_fix2_ports", False))
        auto_interp = bool(self.parameters.get("auto_interpolate_freq", True))

        # 2. Validate Datasets (port counts and even-port requirement)
        report(1)
        if s_fdf.num_ports % 2 != 0:
            raise ValueError(f"FIX1-DUT-FIX2 must have an even number of ports, got {s_fdf.num_ports}.")
        if s_fix1.num_ports != s_fdf.num_ports or s_fix2.num_ports != s_fdf.num_ports:
            raise ValueError(
                f"Port count mismatch: FIX1-DUT-FIX2={s_fdf.num_ports}, "
                f"FIX1={s_fix1.num_ports}, FIX2={s_fix2.num_ports}."
            )

        # 3. Align Grids & Z0
        report(2)
        fix2_oriented = flip_network_ports(s_fix2) if flip_fix2 else s_fix2
        fix1_aligned = align_network_to_reference(s_fix1, s_fdf, auto_interpolate=auto_interp)
        fix2_aligned = align_network_to_reference(fix2_oriented, s_fdf, auto_interpolate=auto_interp)

        # 4. Convert to T-Matrices
        report(3)
        net_fdf = s_fdf.network
        t_fdf = net_fdf.t
        t_fix1 = fix1_aligned.network.t
        t_fix2 = fix2_aligned.network.t

        # 5. De-embed FIX1 & FIX2
        report(4)
        n_freq = len(net_fdf.f)
        t_dut = np.zeros_like(t_fdf)
        for i in range(n_freq):
            try:
                inv_fix1 = np.linalg.inv(t_fix1[i])
            except np.linalg.LinAlgError:
                inv_fix1 = np.linalg.pinv(t_fix1[i])

            try:
                inv_fix2 = np.linalg.inv(t_fix2[i])
            except np.linalg.LinAlgError:
                inv_fix2 = np.linalg.pinv(t_fix2[i])

            t_dut[i] = inv_fix1 @ t_fdf[i] @ inv_fix2

        net_dut = net_fdf.copy()
        net_dut.t = t_dut
        net_dut.name = "DUT_Deembedded"
        s_dut_deembedded = TouchstoneData(net_dut)

        # 6. Generate Results
        report(5)

        self.results = {
            "s_side1": fix1_aligned,
            "s_side2": fix2_aligned,
            "s_dut_deembedded": s_dut_deembedded,
            "s_fdf": s_fdf,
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
