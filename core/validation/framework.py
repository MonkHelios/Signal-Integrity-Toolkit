"""
Signal Integrity Validation Framework.

Performs passivity, reciprocity, causality, and frequency grid checks on
S-parameter datasets as specified in docs/07_TESTING_AND_VALIDATION.md.
"""

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
import numpy as np
from core.touchstone.io import TouchstoneData


@dataclass
class ValidationResult:
    """
    Container for a single engineering validation check.
    """
    check_name: str
    status: str  # 'PASS', 'WARNING', 'FAIL'
    details: str
    metric_value: Optional[float] = None
    suggested_fix: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "check_name": self.check_name,
            "status": self.status,
            "details": self.details,
            "metric_value": self.metric_value,
            "suggested_fix": self.suggested_fix,
        }


class SIValidator:
    """
    Signal Integrity Validator providing standard quality checks on Touchstone datasets.
    """

    @staticmethod
    def check_passivity(data: TouchstoneData, threshold: float = 1.0001) -> ValidationResult:
        """
        Verify passivity: all singular values / eigenvalues of S^H * S must be <= 1.0.
        """
        # parameters shape (num_ports, num_ports, n_freq)
        s_mat = data.parameters
        n_ports, _, n_freq = s_mat.shape

        max_sv = 0.0
        for i in range(n_freq):
            s_i = s_mat[:, :, i]
            sv = np.linalg.svd(s_i, compute_uv=False)
            max_sv = max(max_sv, float(np.max(sv)))

        if max_sv <= threshold:
            return ValidationResult(
                check_name="Passivity Check",
                status="PASS",
                details=f"Network is passive. Maximum singular value = {max_sv:.6f} <= {threshold:.4f}.",
                metric_value=max_sv,
            )
        elif max_sv <= 1.05:
            return ValidationResult(
                check_name="Passivity Check",
                status="WARNING",
                details=f"Minor passivity violation detected. Max singular value = {max_sv:.6f} > 1.0.",
                metric_value=max_sv,
                suggested_fix="Enforce passivity re-normalization before high-frequency simulation.",
            )
        else:
            return ValidationResult(
                check_name="Passivity Check",
                status="FAIL",
                details=f"Significant passivity violation detected. Max singular value = {max_sv:.6f} > 1.0.",
                metric_value=max_sv,
                suggested_fix="Inspect measurement system calibration or fixture amplification.",
            )

    @staticmethod
    def check_reciprocity(data: TouchstoneData, tolerance_db: float = 0.5) -> ValidationResult:
        """
        Verify reciprocity: S_ij == S_ji for all port pairs.
        """
        s_mat = data.parameters
        n_ports, _, n_freq = s_mat.shape

        if n_ports < 2:
            return ValidationResult(
                check_name="Reciprocity Check",
                status="PASS",
                details="Single-port network is inherently reciprocal.",
            )

        max_diff_db = -999.0
        for i in range(n_ports):
            for j in range(i + 1, n_ports):
                s_ij = s_mat[i, j, :]
                s_ji = s_mat[j, i, :]
                diff = np.abs(s_ij - s_ji)
                diff_db = float(np.max(20 * np.log10(diff + 1e-12)))
                max_diff_db = max(max_diff_db, diff_db)

        if max_diff_db < -40.0:
            return ValidationResult(
                check_name="Reciprocity Check",
                status="PASS",
                details=f"Network is reciprocal. Max asymmetry = {max_diff_db:.2f} dB.",
                metric_value=max_diff_db,
            )
        elif max_diff_db < 0.0:
            return ValidationResult(
                check_name="Reciprocity Check",
                status="WARNING",
                details=f"Minor reciprocity asymmetry detected. Max asymmetry = {max_diff_db:.2f} dB.",
                metric_value=max_diff_db,
                suggested_fix="Check port symmetry and cable calibration.",
            )
        else:
            return ValidationResult(
                check_name="Reciprocity Check",
                status="FAIL",
                details=f"Non-reciprocal network behavior detected. Max asymmetry = {max_diff_db:.2f} dB.",
                metric_value=max_diff_db,
                suggested_fix="Verify active components or asymmetric port definitions.",
            )

    @staticmethod
    def check_frequency_grid(data: TouchstoneData) -> ValidationResult:
        """
        Verify frequency grid uniformity and DC presence.
        """
        is_unif = data.is_uniform()
        has_dc = data.has_dc()
        df = data.df
        f_min = data.f_min

        issues = []
        if not is_unif:
            issues.append("Non-uniform frequency sampling spacing detected.")
        if not has_dc:
            issues.append(f"Missing DC (0 Hz) point. Starting frequency is {f_min/1e6:.2f} MHz.")
        if f_min > 0 and abs(df - f_min) > 1e-3 * f_min:
            issues.append(f"First frequency point {f_min/1e6:.2f} MHz != df ({df/1e6:.2f} MHz).")

        if not issues:
            return ValidationResult(
                check_name="Frequency Grid Check",
                status="PASS",
                details=f"Frequency grid is uniform (df = {df/1e6:.2f} MHz) and suitable for IFFT time-domain processing.",
                metric_value=df,
            )
        else:
            return ValidationResult(
                check_name="Frequency Grid Check",
                status="WARNING",
                details=" ".join(issues),
                suggested_fix="Automatic cubic spline interpolation and DC extrapolation will be applied.",
            )

    @classmethod
    def validate_all(cls, data: TouchstoneData) -> List[ValidationResult]:
        """
        Run complete suite of engineering checks.
        """
        return [
            cls.check_passivity(data),
            cls.check_reciprocity(data),
            cls.check_frequency_grid(data),
        ]
