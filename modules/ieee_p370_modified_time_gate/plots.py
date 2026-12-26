"""
Module plot generation helper for IEEE P370 Modified Time Gate.
"""

from typing import Dict, Any
import plotly.graph_objects as go
from core.plotting.engine import SIPlotter
from core.touchstone.io import TouchstoneData


def generate_module_plots(results: Dict[str, Any]) -> Dict[str, go.Figure]:
    """
    Generate interactive Plotly figures for Frequency S-parameters and Error plots.
    """
    figures = {}

    if "s_dut_deembedded" in results and "s_fdf" in results:
        s_deemb = results["s_dut_deembedded"]
        s_fdf = results["s_fdf"]

        fig_freq = SIPlotter.plot_sparameters({
            "De-embedded DUT": s_deemb,
            "Total FIX-DUT-FIX": s_fdf,
        }, title="S-Parameters: De-embedded DUT vs Total Measurement")

        figures["s_parameters"] = fig_freq

    return figures
