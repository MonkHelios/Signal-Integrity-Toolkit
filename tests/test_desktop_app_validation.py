"""
Automated Desktop Application Validation Test (Version 5).

Validates the Desktop App UI workflows end-to-end:
1. IEEE370 2X THRU workflow using reference Touchstone files:
   - 2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p
   - 2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p
   - 2X-De-embed-validation_DUT_noDC.s2p
2. S-parameter de-embedding workflow using FIX1-DUT-FIX2, FIX1, and FIX2 .s2p files.

Verifies Version 5 features:
- Stage sequence: 1. Mode -> 2. Module -> 3. Upload -> 4. Validation -> 5. Configure -> 6. Run -> 7. Results
- Upload sections explicitly titled 'IEEE370 2X THRU' and 'S-parameter de-embedding'
- Mutual-exclusion toggle between upload sections synced with module selection and workflow panel
- File delete ('✕') functionality, tab switching, validation, execution, and < -40 dB accuracy
"""

import os
import tempfile
from pathlib import Path
import numpy as np
import pytest

# Force Qt offscreen platform for headless test execution
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from desktop.main import SIDesktopApp


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


def test_desktop_app_version5_2xthru_workflow_validation(qapp):
    base_dir = Path(__file__).resolve().parent.parent
    matlab_dir = base_dir / "IEEEP370-Matlab-Example"

    f_2xthru = matlab_dir / "2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p"
    f_fdf = matlab_dir / "2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p"
    f_dut = matlab_dir / "2X-De-embed-validation_DUT_noDC.s2p"

    assert f_2xthru.is_file(), f"Validation file missing: {f_2xthru}"
    assert f_fdf.is_file(), f"Validation file missing: {f_fdf}"
    assert f_dut.is_file(), f"Validation file missing: {f_dut}"

    app = SIDesktopApp()

    # 1. Verify Pipeline Ribbon height constraint (48px fixed / ~5-8% height)
    assert app.ribbon.height() == 48 or app.ribbon.maximumHeight() == 48

    # Verify both modules are discovered
    mod_ids = [m.id for m in app.available_modules]
    assert "ieee_p370_modified_time_gate" in mod_ids
    assert "s_parameter_deembedding" in mod_ids

    # 2. Stage 1: Mode -> Continue to Module Selection
    assert app.session.workflow_stage == "mode"
    app._on_continue_requested("mode")
    assert app.session.workflow_stage == "module"

    # 3. Stage 2: Module Selection -> Continue to Touchstone Upload
    assert app.session.selected_module_id == "ieee_p370_modified_time_gate"
    app._on_continue_requested("module")
    assert app.session.workflow_stage == "upload"

    # Verify both upload sections exist with exact required titles
    assert app.param_pane.group_2xthru is not None
    assert app.param_pane.group_sparam is not None
    assert app.param_pane.group_2xthru.title() == "IEEE370 2X THRU"
    assert app.param_pane.group_sparam.title() == "S-parameter de-embedding"
    assert app.param_pane.group_2xthru.isChecked() is True
    assert app.param_pane.group_sparam.isChecked() is False

    # 4. Stage 3: Upload Touchstone Files -> Continue to Validation
    app.session.file_paths["fixture"] = str(f_2xthru)
    app.session.file_paths["fixture_dut_fixture"] = str(f_fdf)
    app.session.file_paths["reference"] = str(f_dut)

    # Test file deletion functionality
    app.param_pane._remove_file("reference")
    assert "reference" not in app.session.file_paths
    app.session.file_paths["reference"] = str(f_dut)

    app._on_continue_requested("upload")
    assert app.session.workflow_stage == "validation"

    # 5. Stage 4: Validation -> Continue to Configuration
    app._on_continue_requested("validation")
    assert app.session.workflow_stage == "configure"

    # 6. Stage 5: Configure -> Execute Algorithm
    app._on_continue_requested("configure")
    assert app.session.workflow_stage == "run"
    assert app.session.results is not None
    assert "s_dut_deembedded" in app.session.results
    assert app.param_pane.export_btn is not None
    assert app.param_pane.export_btn.isEnabled() is True
    assert ".s2p" in app.param_pane.export_btn.text()

    # 7. Stage 6: Run -> Review Results
    app._on_continue_requested("run")
    assert app.session.workflow_stage == "results"
    assert app.param_pane.export_btn is not None
    assert app.param_pane.export_btn.isEnabled() is True


def test_desktop_app_version5_sparameter_deembedding_workflow(qapp):
    """Validate complete end-to-end S-parameter de-embedding workflow inside SIDesktopApp."""
    base_dir = Path(__file__).resolve().parent.parent
    matlab_dir = base_dir / "IEEEP370-Matlab-Example"

    f_2xthru = matlab_dir / "2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p"
    f_fdf = matlab_dir / "2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p"
    f_dut = matlab_dir / "2X-De-embed-validation_DUT_noDC.s2p"

    # Generate real FIX1 and FIX2 .s2p files from the validated 2X-Thru error boxes
    from core.touchstone.io import load_touchstone
    from modules.ieee_p370_modified_time_gate.algorithm import ieee_p370_2xthru_modified_time_gate

    s_side1, s_side2 = ieee_p370_2xthru_modified_time_gate(load_touchstone(f_2xthru), use_continuous_time_gating=True)
    s_dut_ref = load_touchstone(f_dut)

    with tempfile.TemporaryDirectory() as tmpdir:
        p_fix1 = Path(tmpdir) / "FIX1.s2p"
        p_fix2 = Path(tmpdir) / "FIX2.s2p"
        s_side1.write_touchstone(p_fix1)
        s_side2.write_touchstone(p_fix2)

        app = SIDesktopApp()

        # Advance Mode -> Module -> Upload
        app._on_continue_requested("mode")
        app._on_continue_requested("module")
        assert app.session.workflow_stage == "upload"

        # Activate 'S-parameter de-embedding' upload section directly in Stage 3
        app.param_pane.group_sparam.setChecked(True)
        assert app.session.selected_module_id == "s_parameter_deembedding"
        assert app.param_pane.group_sparam.isChecked() is True
        assert app.param_pane.group_2xthru.isChecked() is False

        # Engineering workflow panel should reflect the 6 S-parameter de-embedding steps
        assert len(app.workflow_panel.steps) == 6
        assert app.workflow_panel.steps[4].name == "De-embed FIX1 & FIX2"

        # Upload FIX1-DUT-FIX2, FIX1, FIX2, and optional Reference DUT
        app.session.file_paths["sparam_fdf"] = str(f_fdf)
        app.session.file_paths["sparam_fix1"] = str(p_fix1)
        app.session.file_paths["sparam_fix2"] = str(p_fix2)
        app.session.file_paths["sparam_reference"] = str(f_dut)
        app._sync_ui()

        # Verify delete ('✕') works for S-parameter upload slots
        app.param_pane._remove_file("sparam_reference")
        assert "sparam_reference" not in app.session.file_paths
        app.session.file_paths["sparam_reference"] = str(f_dut)
        app._sync_ui()

        # Stage 3 Upload -> Stage 4 Validation
        app._on_continue_requested("upload")
        assert app.session.workflow_stage == "validation"
        assert app.workspace.tab_widget.currentWidget() is app.workspace.val_browser

        # Stage 4 Validation -> Stage 5 Configure
        app._on_continue_requested("validation")
        assert app.session.workflow_stage == "configure"

        # Stage 5 Configure -> Stage 6 Run
        app._on_continue_requested("configure")
        assert app.session.workflow_stage == "run"
        assert app.workspace.tab_widget.currentWidget() is app.workspace.freq_view
        assert "s_dut_deembedded" in app.session.results

        # Verify numerical accuracy against Reference DUT (S11 & S22 mean < -40 dB, S21 max < -50 dB)
        s_deemb = app.session.results["s_dut_deembedded"]
        s11_mean_err_db = float(np.mean(20.0 * np.log10(np.abs(s_deemb.parameters[0, 0, :] - s_dut_ref.parameters[0, 0, :]) + 1e-12)))
        s22_mean_err_db = float(np.mean(20.0 * np.log10(np.abs(s_deemb.parameters[1, 1, :] - s_dut_ref.parameters[1, 1, :]) + 1e-12)))
        s21_max_err_db = float(np.max(20.0 * np.log10(np.abs(s_deemb.parameters[1, 0, :] - s_dut_ref.parameters[1, 0, :]) + 1e-12)))
        assert s11_mean_err_db < -40.0
        assert s22_mean_err_db < -40.0
        assert s21_max_err_db < -50.0

        # Stage 6 Run -> Stage 7 Results (Time tab TDR Impedance)
        assert app.param_pane.export_btn is not None
        assert app.param_pane.export_btn.isEnabled() is True
        app._on_continue_requested("run")
        assert app.session.workflow_stage == "results"
        assert app.workspace.tab_widget.currentWidget() is app.workspace.time_view
        assert app.param_pane.export_btn is not None
        assert ".s2p" in app.param_pane.export_btn.text()

        # Verify exporting the de-embedded DUT produces a valid reloadable .s2p file
        exported_path = Path(tmpdir) / "exported_dut.s2p"
        s_deemb.write_touchstone(exported_path)
        assert exported_path.is_file()
        reloaded = load_touchstone(exported_path)
        assert reloaded.num_ports == s_deemb.num_ports
        assert len(reloaded.frequencies) == len(s_deemb.frequencies)
