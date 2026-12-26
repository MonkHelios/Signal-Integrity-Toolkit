"""
Desktop Main Application Entrypoint (PySide6 - Version 5).

Assembles the permanent layout defined in docs/02_GUI_SPECIFICATION.md:
Header -> Pipeline Ribbon -> (Parameter Pane | Plot Workspace | Engineering Workflow) -> Status Bar
Integrates backend modules:
- IEEE P370 Modified Time Gate (IEEE370 2X THRU)
- S-Parameter De-embedding (FIX1-DUT-FIX2 with known FIX1 & FIX2)
"""

import sys
import time
from pathlib import Path
from typing import List
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QSplitter,
    QMenuBar,
    QMenu,
    QMessageBox,
    QFileDialog,
)
from PySide6.QtCore import Qt

# Ensure root directory is in sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.modules.discovery import registry
from core.projects.manager import AnalysisSession, ProjectManager
from core.touchstone.io import load_touchstone, TouchstoneData
from core.validation.framework import SIValidator, ValidationResult
from core.plotting.engine import SIPlotter
from desktop.components.pipeline_ribbon import PipelineRibbon
from desktop.components.parameter_pane import ParameterPane
from desktop.components.workflow_panel import EngineeringWorkflowPanel
from desktop.components.plot_workspace import PlotWorkspace
from desktop.components.status_bar import SIStatusBar


class SIDesktopApp(QMainWindow):
    """
    Main PySide6 Window for the Signal Integrity Toolkit Desktop Application.
    """

    def __init__(self):
        super().__init__()
        self.setWindowTitle("IEEE P370 & Signal Integrity Toolkit")
        self.resize(1300, 850)

        if getattr(sys, "frozen", False):
            base_dir = Path(sys._MEIPASS)
        else:
            base_dir = Path(__file__).resolve().parent.parent

        matlab_dir = base_dir / "IEEEP370-Matlab-Example"

        # Pre-fill default 2X-Thru validation files if present
        f_2xthru = matlab_dir / "2X-De-embed-validation_2X_THRU_FIX_FIX_noDC.s2p"
        f_fdf = matlab_dir / "2X-De-embed-validation_FIX_DUT_FIX_noDC.s2p"
        f_dut = matlab_dir / "2X-De-embed-validation_DUT_noDC.s2p"

        loaded_files = {}
        if f_2xthru.is_file():
            loaded_files["fixture"] = str(f_2xthru)
        if f_fdf.is_file():
            loaded_files["fixture_dut_fixture"] = str(f_fdf)
        if f_dut.is_file():
            loaded_files["reference"] = str(f_dut)

        # Discover available modules
        modules_dir = base_dir / "modules"
        self.available_modules = registry.discover(modules_dir)

        default_module_id = "ieee_p370_modified_time_gate" if self.available_modules else None

        # Active session state
        self.session = AnalysisSession(
            project_id="proj_default",
            project_name="IEEE P370 Validation Project",
            analysis_mode="single_ended",
            file_paths=loaded_files,
            selected_module_id=default_module_id,
        )
        self._init_default_module_parameters(default_module_id)
        self.active_module_instance = None

        self._init_menu_bar()
        self._init_ui()
        self._sync_ui()

    def _init_default_module_parameters(self, module_id: str | None) -> None:
        if not module_id:
            return
        meta = registry.get_metadata(module_id)
        if not meta:
            return
        for p in meta.parameters:
            if p.type != "touchstone" and p.id not in self.session.parameters:
                self.session.parameters[p.id] = p.default

    def _active_reference_key(self) -> str:
        """Return the file_paths key for the optional reference DUT of the active module."""
        if self.session.selected_module_id == "s_parameter_deembedding":
            return "sparam_reference"
        return "reference"

    def _init_menu_bar(self):
        menu_bar = self.menuBar()

        file_menu = menu_bar.addMenu("&File")
        file_menu.addAction("&New Project", self._on_new_project)
        file_menu.addAction("&Open Project...", self._on_open_project)
        file_menu.addAction("&Save Project", self._on_save_project)
        file_menu.addSeparator()
        file_menu.addAction("Export De-embedded Touchstone (.sNp)...", self._on_export_touchstone)
        file_menu.addSeparator()
        file_menu.addAction("E&xit", self.close)

        help_menu = menu_bar.addMenu("&Help")
        help_menu.addAction("&About", self._on_about)

    def _init_ui(self):
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)

        # 1. Pipeline Ribbon (Top - Fixed Height 48px, ~5-8% height)
        self.ribbon = PipelineRibbon(self)
        self.ribbon.stage_selected.connect(self._on_ribbon_stage_selected)
        main_layout.addWidget(self.ribbon, 0)

        # 2. Main 3-Pane Splitter (Parameters | Workspace | Workflow)
        self.splitter = QSplitter(Qt.Horizontal, self)

        self.param_pane = ParameterPane(self)
        self.param_pane.parameters_changed.connect(self._on_parameters_changed)
        self.param_pane.continue_requested.connect(self._on_continue_requested)
        self.param_pane.export_requested.connect(self._on_export_touchstone)

        self.workspace = PlotWorkspace(self)
        self.workflow_panel = EngineeringWorkflowPanel(self)

        self.splitter.addWidget(self.param_pane)
        self.splitter.addWidget(self.workspace)
        self.splitter.addWidget(self.workflow_panel)

        # Set initial pane ratios (Parameters 20%, Workspace 60%, Workflow 20%)
        self.splitter.setSizes([280, 740, 260])
        main_layout.addWidget(self.splitter, 1)

        # 3. Status Bar (Bottom)
        self.status_bar = SIStatusBar(self)
        self.setStatusBar(self.status_bar)

    def _sync_ui(self):
        cur_meta = registry.get_metadata(self.session.selected_module_id) if self.session.selected_module_id else None

        deemb_ports = None
        if self.session.results and "s_dut_deembedded" in self.session.results:
            deemb_ports = self.session.results["s_dut_deembedded"].num_ports

        self.ribbon.update_ribbon(self.session.workflow_stage, self.session.completed_stages)
        self.param_pane.set_stage(
            stage=self.session.workflow_stage,
            analysis_mode=self.session.analysis_mode,
            loaded_files=self.session.file_paths,
            selected_module_id=self.session.selected_module_id,
            available_modules=self.available_modules,
            current_metadata=cur_meta,
            module_parameters=self.session.parameters,
            deembedded_num_ports=deemb_ports,
        )

        steps = cur_meta.workflow if cur_meta else []
        active_step_id = None
        completed_step_ids = []

        if steps:
            if self.session.workflow_stage in ["mode", "module", "upload"]:
                active_step_id = steps[0].id if len(steps) > 0 else None
                completed_step_ids = []
            elif self.session.workflow_stage == "validation":
                active_step_id = steps[1].id if len(steps) > 1 else steps[0].id
                completed_step_ids = [s.id for s in steps[:1]]
            elif self.session.workflow_stage == "configure":
                active_step_id = steps[2].id if len(steps) > 2 else steps[-1].id
                completed_step_ids = [s.id for s in steps[:2]]
            elif self.session.workflow_stage == "run":
                if self.session.results:
                    active_step_id = None
                    completed_step_ids = [s.id for s in steps]
                else:
                    active_step_id = steps[3].id if len(steps) > 3 else steps[-1].id
                    completed_step_ids = [s.id for s in steps[:3]]
            elif self.session.workflow_stage == "results":
                active_step_id = None
                completed_step_ids = [s.id for s in steps]

        self.workflow_panel.update_steps(steps, active_step_id, completed_step_ids)
        self.status_bar.update_status(
            project_name=self.session.project_name,
            analysis_mode=self.session.analysis_mode,
            module_name=cur_meta.name if cur_meta else None,
            status_text=f"Stage: {self.session.workflow_stage.title()}",
        )

    def _on_ribbon_stage_selected(self, stage_id: str):
        self.session.workflow_stage = stage_id
        self._sync_ui()

    def _on_parameters_changed(self, changes: dict):
        if "analysis_mode" in changes:
            self.session.analysis_mode = changes["analysis_mode"]
        if "loaded_files" in changes:
            self.session.file_paths = changes["loaded_files"]
            self.session.results = {}
        if "selected_module_id" in changes:
            new_mod_id = changes["selected_module_id"]
            if new_mod_id != self.session.selected_module_id:
                self.session.selected_module_id = new_mod_id
                self.session.results = {}
                self._init_default_module_parameters(new_mod_id)
        if "module_parameters" in changes:
            self.session.parameters.update(changes["module_parameters"])

        self._sync_ui()

    def _on_continue_requested(self, stage_id: str):
        stages = ["mode", "module", "upload", "validation", "configure", "run", "results"]

        # Stage specific handlers & tab switching
        if stage_id == "upload":
            self._run_validation()
            self.workspace.select_tab("Validation")
        elif stage_id == "configure":
            succeeded = self._execute_module()
            if not succeeded:
                return
            self.workspace.select_tab("Frequency")
        elif stage_id == "run":
            self._render_time_domain_results()
            self.workspace.select_tab("Time")

        if stage_id not in self.session.completed_stages:
            self.session.completed_stages.append(stage_id)

        idx = stages.index(stage_id)
        if idx < len(stages) - 1:
            self.session.workflow_stage = stages[idx + 1]

        self._sync_ui()

    def _run_validation(self):
        all_results: List[ValidationResult] = []

        if self.session.selected_module_id == "s_parameter_deembedding":
            targets = [
                ("FIX1-DUT-FIX2", "sparam_fdf"),
                ("FIX1", "sparam_fix1"),
                ("FIX2", "sparam_fix2"),
            ]
            loaded_ts = {}
            for label, key in targets:
                file_path = self.session.file_paths.get(key)
                if not file_path:
                    all_results.append(
                        ValidationResult(
                            check_name=f"[{label}] File Presence",
                            status="FAIL",
                            details=f"{label} Touchstone file is not uploaded.",
                            suggested_fix=f"Return to Stage 3 (Upload) and select the {label} .s2p file.",
                        )
                    )
                    continue

                try:
                    ts = load_touchstone(file_path)
                    loaded_ts[label] = ts
                    for res in SIValidator.validate_all(ts):
                        all_results.append(
                            ValidationResult(
                                check_name=f"[{label}] {res.check_name}",
                                status=res.status,
                                details=res.details,
                                metric_value=res.metric_value,
                                suggested_fix=res.suggested_fix,
                            )
                        )
                    self.workspace.append_log(f"Validated {label} dataset: {ts.name}")
                except Exception as e:
                    all_results.append(
                        ValidationResult(
                            check_name=f"[{label}] File Read",
                            status="FAIL",
                            details=f"Failed to parse {label}: {e}",
                            suggested_fix="Verify Touchstone file syntax.",
                        )
                    )
                    self.workspace.append_log(f"Validation error ({label}): {e}")

            # Cross-file compatibility check (port count & frequency range)
            if len(loaded_ts) == 3:
                fdf_ts = loaded_ts["FIX1-DUT-FIX2"]
                fix1_ts = loaded_ts["FIX1"]
                fix2_ts = loaded_ts["FIX2"]

                if fdf_ts.num_ports == fix1_ts.num_ports == fix2_ts.num_ports and fdf_ts.num_ports % 2 == 0:
                    all_results.append(
                        ValidationResult(
                            check_name="Port Compatibility Check",
                            status="PASS",
                            details=f"All 3 networks match ({fdf_ts.num_ports}-port Touchstone files).",
                        )
                    )
                else:
                    all_results.append(
                        ValidationResult(
                            check_name="Port Compatibility Check",
                            status="FAIL",
                            details=(
                                f"Port mismatch: FIX1-DUT-FIX2={fdf_ts.num_ports}, "
                                f"FIX1={fix1_ts.num_ports}, FIX2={fix2_ts.num_ports}."
                            ),
                            suggested_fix="Upload Touchstone files with identical even port counts.",
                        )
                    )

                same_f1 = len(fix1_ts.frequencies) == len(fdf_ts.frequencies) and np.allclose(
                    fix1_ts.frequencies, fdf_ts.frequencies, rtol=1e-6, atol=1.0
                )
                same_f2 = len(fix2_ts.frequencies) == len(fdf_ts.frequencies) and np.allclose(
                    fix2_ts.frequencies, fdf_ts.frequencies, rtol=1e-6, atol=1.0
                )
                if same_f1 and same_f2:
                    all_results.append(
                        ValidationResult(
                            check_name="Frequency Grid Alignment",
                            status="PASS",
                            details=f"All 3 files share an identical {fdf_ts.n_points}-point frequency grid.",
                        )
                    )
                else:
                    all_results.append(
                        ValidationResult(
                            check_name="Frequency Grid Alignment",
                            status="WARNING",
                            details="Frequency grids differ between FIX1-DUT-FIX2, FIX1, and FIX2.",
                            suggested_fix="Keep 'Auto-Interpolate Frequency Grid' enabled in Configure.",
                        )
                    )

            if all_results:
                self.workspace.render_validation_results(all_results)
        else:
            if "fixture" in self.session.file_paths:
                try:
                    ts = load_touchstone(self.session.file_paths["fixture"])
                    results = SIValidator.validate_all(ts)
                    self.workspace.render_validation_results(results)
                    self.workspace.append_log(f"Validated dataset: {ts.name}")
                except Exception as e:
                    self.workspace.append_log(f"Validation error: {e}")

    def _execute_module(self) -> bool:
        if not self.session.selected_module_id:
            QMessageBox.warning(self, "Module Selection Required", "Please select an engineering module first.")
            return False

        cls = registry.load_module_class(self.session.selected_module_id)
        if not cls:
            QMessageBox.critical(self, "Module Load Error", f"Could not load algorithm for {self.session.selected_module_id}")
            return False

        self.active_module_instance = cls()
        cur_meta = registry.get_metadata(self.session.selected_module_id)

        # Build execution parameters dynamically from module metadata
        params = {}
        if cur_meta:
            for p in cur_meta.parameters:
                if p.type == "touchstone":
                    if p.id in self.session.file_paths:
                        params[p.id] = self.session.file_paths[p.id]
                else:
                    params[p.id] = self.session.parameters.get(p.id, p.default)
        else:
            params = {
                "fixture": self.session.file_paths.get("fixture"),
                "fixture_dut_fixture": self.session.file_paths.get("fixture_dut_fixture"),
                "use_continuous_time_gating": True,
            }

        self.active_module_instance.initialize(params)
        val_issues = self.active_module_instance.validate()

        if any(issue["severity"] == "error" for issue in val_issues):
            err_msg = "\n".join(i["message"] for i in val_issues if i["severity"] == "error")
            QMessageBox.critical(self, "Execution Validation Error", err_msg)
            return False

        def on_algorithm_progress(step_id: str, step_index: int, total_steps: int, step_name: str):
            steps = cur_meta.workflow if cur_meta else []
            completed_ids = [s.id for s in steps[:step_index]]
            self.workflow_panel.update_steps(steps, active_step_id=step_id, completed_step_ids=completed_ids)
            self.workspace.append_log(f"[RUN] Step {step_index + 1}/{total_steps}: {step_name}...")
            QApplication.processEvents()
            time.sleep(0.2)

        self.workspace.append_log(f"Executing algorithm: {self.active_module_instance.metadata.name}...")
        try:
            results = self.active_module_instance.execute(progress_callback=on_algorithm_progress)
        except Exception as e:
            self.workspace.append_log(f"[ERROR] Execution failed: {e}")
            QMessageBox.critical(self, "Algorithm Execution Error", str(e))
            return False

        self.session.results = results

        steps = cur_meta.workflow if cur_meta else []
        self.workflow_panel.update_steps(steps, active_step_id=None, completed_step_ids=[s.id for s in steps])
        QApplication.processEvents()

        # Render Plots for Stage 6 (Run)
        fdf_label = (
            "FIX1-DUT-FIX2 Total Measurement"
            if self.session.selected_module_id == "s_parameter_deembedding"
            else "FIX-DUT-FIX Total Measurement"
        )
        if "s_fdf" in results:
            s_fdf = results["s_fdf"]
            fig_tdr_run = SIPlotter.plot_tdr_impedance(
                {fdf_label: s_fdf},
                title=f"TDR Impedance Profile Z11(t): {fdf_label}",
            )
            self.workspace.render_plotly_figure(fig_tdr_run, tab_name="Time")

        if "s_dut_deembedded" in results:
            s_deemb = results["s_dut_deembedded"]
            ref_path = self.session.file_paths.get(self._active_reference_key())

            if ref_path and Path(ref_path).is_file():
                s_ref = load_touchstone(ref_path)
                self._render_comparison_plots(s_deemb, s_ref)
            else:
                s_fdf = results["s_fdf"]
                fig_freq = SIPlotter.plot_sparameters(
                    {"De-embedded DUT": s_deemb, fdf_label: s_fdf},
                    title="S-Parameters: De-embedded DUT vs Total Measurement",
                )
                self.workspace.render_plotly_figure(fig_freq, tab_name="Frequency")

        # Render Engineering Notes & Logs
        notes = self.active_module_instance.metadata.engineering_notes
        self.workspace.render_engineering_notes(notes)
        self.workspace.append_log("De-embedding completed successfully.")
        return True

    def _render_time_domain_results(self):
        if not hasattr(self, "session") or not self.session.results:
            return

        results = self.session.results
        s_deemb = results.get("s_dut_deembedded")
        if not s_deemb:
            return

        ref_path = self.session.file_paths.get(self._active_reference_key())
        if ref_path and Path(ref_path).is_file():
            s_ref = load_touchstone(ref_path)
            fig_tdr_res = SIPlotter.plot_tdr_impedance(
                {
                    "Python De-embedded DUT": s_deemb,
                    "Reference Original DUT": s_ref,
                },
                title="TDR Impedance Profile Z11(t): Python De-embedded DUT vs Reference Original DUT",
            )
        else:
            fig_tdr_res = SIPlotter.plot_tdr_impedance(
                {"De-embedded DUT": s_deemb},
                title="TDR Impedance Profile Z11(t): De-embedded DUT",
            )

        self.workspace.render_plotly_figure(fig_tdr_res, tab_name="Time")

    def _render_comparison_plots(self, s_deemb: TouchstoneData, s_ref: TouchstoneData):
        freqs = s_deemb.frequencies / 1e9  # GHz
        s_deemb_mat = s_deemb.parameters
        s_ref_mat = s_ref.parameters

        port_names = [("S11", 0, 0), ("S12", 0, 1), ("S21", 1, 0), ("S22", 1, 1)]

        # 1. Frequency Qualitative Subplots
        fig_comp = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=("S11 Magnitude (dB)", "S12 Magnitude (dB)", "S21 Magnitude (dB)", "S22 Magnitude (dB)"),
        )

        # 2. Error Quantitative Subplots
        fig_err = make_subplots(
            rows=2,
            cols=2,
            subplot_titles=("S11 Absolute Error (dB)", "S12 Absolute Error (dB)", "S21 Absolute Error (dB)", "S22 Absolute Error (dB)"),
        )

        for name, r, c in port_names:
            row_idx = 1 if r == 0 else 2
            col_idx = 1 if c == 0 else 2
            show_leg = (r == 0 and c == 0)

            mag_deemb = 20 * np.log10(np.abs(s_deemb_mat[r, c, :]) + 1e-12)
            mag_ref = 20 * np.log10(np.abs(s_ref_mat[r, c, :]) + 1e-12)

            fig_comp.add_trace(
                go.Scatter(
                    x=freqs,
                    y=mag_deemb,
                    mode="lines",
                    name="Python De-embedded DUT",
                    line=dict(color="#1f77b4", width=2),
                    showlegend=show_leg,
                ),
                row=row_idx,
                col=col_idx,
            )

            fig_comp.add_trace(
                go.Scatter(
                    x=freqs,
                    y=mag_ref,
                    mode="lines",
                    name="Reference Original DUT",
                    line=dict(color="#ff7f0e", width=2, dash="dash"),
                    showlegend=show_leg,
                ),
                row=row_idx,
                col=col_idx,
            )

            diff = s_deemb_mat[r, c, :] - s_ref_mat[r, c, :]
            err_db = 20 * np.log10(np.abs(diff) + 1e-12)

            fig_err.add_trace(
                go.Scatter(
                    x=freqs,
                    y=err_db,
                    mode="lines",
                    name=f"{name} Error",
                    line=dict(color="#d62728", width=1.5),
                    showlegend=False,
                ),
                row=row_idx,
                col=col_idx,
            )

            fig_comp.update_xaxes(title_text="Frequency (GHz)", row=row_idx, col=col_idx)
            fig_comp.update_yaxes(title_text="Magnitude (dB)", row=row_idx, col=col_idx)

            fig_err.update_xaxes(title_text="Frequency (GHz)", row=row_idx, col=col_idx)
            fig_err.update_yaxes(title_text="Error (dB)", row=row_idx, col=col_idx)

        fig_comp.update_layout(
            title_text="Qualitative Results: Python De-embedded DUT vs Reference Original DUT",
            template="plotly_white",
            height=650,
            margin=dict(l=60, r=40, t=80, b=50),
        )

        fig_err.update_layout(
            title_text="Quantitative Results: Point-by-Point Absolute Error (dB)",
            template="plotly_white",
            height=650,
            margin=dict(l=60, r=40, t=80, b=50),
        )

        self.workspace.render_plotly_figure(fig_err, tab_name="Error")
        self.workspace.render_plotly_figure(fig_comp, tab_name="Frequency")

    def _on_export_touchstone(self):
        if not self.session.results or "s_dut_deembedded" not in self.session.results:
            QMessageBox.information(self, "No Results", "Please execute de-embedding before exporting Touchstone files.")
            return

        s_dut = self.session.results["s_dut_deembedded"]
        ext = f"s{s_dut.num_ports}p"
        default_name = f"DUT_deembedded.{ext}"
        file_filter = f"Touchstone Files (*.{ext});;All Touchstone Files (*.s1p *.s2p *.s4p *.s6p *.s8p);;All Files (*)"

        save_path, _ = QFileDialog.getSaveFileName(
            self, f"Export De-embedded DUT Touchstone File (.{ext})", default_name, file_filter
        )
        if save_path:
            saved = s_dut.write_touchstone(save_path)
            self.workspace.append_log(f"Exported de-embedded DUT Touchstone file to: {saved}")
            QMessageBox.information(self, "Export Successful", f"Saved de-embedded Touchstone file to:\n{saved}")

    def _on_new_project(self):
        self.session = AnalysisSession(
            project_id="proj_new",
            project_name="New Project",
            analysis_mode="single_ended",
            selected_module_id=self.available_modules[0].id if self.available_modules else None,
        )
        self._init_default_module_parameters(self.session.selected_module_id)
        self.workspace.display_welcome_message()
        self._sync_ui()

    def _on_open_project(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Open Project File", "", "Signal Integrity Project (*.siproj)"
        )
        if file_path:
            self.session = ProjectManager.load_project(Path(file_path))
            self._sync_ui()

    def _on_save_project(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save Project File", f"{self.session.project_name}.siproj", "Signal Integrity Project (*.siproj)"
        )
        if file_path:
            saved_path = ProjectManager.save_project(self.session, Path(file_path))
            QMessageBox.information(self, "Project Saved", f"Saved project file to:\n{saved_path}")

    def _on_about(self):
        QMessageBox.about(
            self,
            "About IEEE P370 Toolkit",
            "IEEE P370 & Signal Integrity Engineering Toolkit\nVersion 5.0.0\nShared Python Engineering Backend.",
        )


def main():
    app = QApplication(sys.argv)
    window = SIDesktopApp()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
