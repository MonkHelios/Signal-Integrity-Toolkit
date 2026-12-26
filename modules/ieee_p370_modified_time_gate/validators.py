"""
Module-specific validation helpers for IEEE P370 Modified Time Gate.
"""

from typing import Dict, Any, List
from core.touchstone.io import TouchstoneData


def validate_ieee_p370_inputs(s_2xthru: TouchstoneData, s_fdf: TouchstoneData) -> List[Dict[str, Any]]:
    """
    Verify port counts and frequency vector compatibility between 2X-Thru and FIX-DUT-FIX datasets.
    """
    issues = []

    if s_2xthru.num_ports != 2:
        issues.append({
            "severity": "error",
            "name": "Invalid Port Count",
            "message": f"2X-Thru fixture must be a 2-port network (got {s_2xthru.num_ports} ports).",
        })

    if s_fdf.num_ports != 2:
        issues.append({
            "severity": "error",
            "name": "Invalid Port Count",
            "message": f"FIX-DUT-FIX must be a 2-port network (got {s_fdf.num_ports} ports).",
        })

    if s_2xthru.f_max < s_fdf.f_max * 0.9:
        issues.append({
            "severity": "warning",
            "name": "Frequency Mismatch",
            "message": "2X-Thru maximum frequency is lower than FIX-DUT-FIX measurement frequency.",
            "fix": "S-parameters will be interpolated across the overlapping frequency band.",
        })

    return issues
