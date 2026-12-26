"""
Module exporter for IEEE P370 Modified Time Gate results.
"""

from pathlib import Path
from typing import Dict, Any
from core.touchstone.io import TouchstoneData


def export_results(results: Dict[str, Any], export_dir: Path, formats: list = ["s2p", "csv"]) -> Dict[str, Path]:
    """
    Export de-embedded DUT and fixture error boxes to requested formats.
    """
    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)
    exported_files = {}

    if "s_dut_deembedded" in results and "s2p" in formats:
        s_dut = results["s_dut_deembedded"]
        out_file = export_dir / "DUT_deembedded.s2p"
        s_dut.write_touchstone(out_file)
        exported_files["s_dut_deembedded"] = out_file

    if "s_side1" in results and "s2p" in formats:
        s_side1 = results["s_side1"]
        out_file = export_dir / "Fixture_Side1.s2p"
        s_side1.write_touchstone(out_file)
        exported_files["s_side1"] = out_file

    if "s_side2" in results and "s2p" in formats:
        s_side2 = results["s_side2"]
        out_file = export_dir / "Fixture_Side2.s2p"
        s_side2.write_touchstone(out_file)
        exported_files["s_side2"] = out_file

    return exported_files
