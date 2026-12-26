"""
Unit Tests for Phase 2 GUI Components (PySide6 & UI Layouts).
"""

import os
import sys
import pytest

# Force Qt offscreen platform for headless test execution
os.environ["QT_QPA_PLATFORM"] = "offscreen"

from PySide6.QtWidgets import QApplication
from desktop.components.pipeline_ribbon import PipelineRibbon
from desktop.components.parameter_pane import ParameterPane
from desktop.components.workflow_panel import EngineeringWorkflowPanel
from desktop.components.plot_workspace import PlotWorkspace
from desktop.components.status_bar import SIStatusBar
from desktop.main import SIDesktopApp


@pytest.fixture(scope="module")
def qapp():
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app


def test_pipeline_ribbon(qapp):
    ribbon = PipelineRibbon()
    assert len(ribbon.buttons) == 7
    assert ribbon.current_stage == "mode"

    ribbon.update_ribbon("upload", ["mode"])
    assert ribbon.current_stage == "upload"
    assert "mode" in ribbon.completed_stages


def test_parameter_pane(qapp):
    pane = ParameterPane()
    assert pane.current_stage == "mode"

    pane.set_stage("mode", "single_ended", {}, None, [])
    assert pane.analysis_mode == "single_ended"


def test_workflow_panel(qapp):
    panel = EngineeringWorkflowPanel()
    assert panel.steps == []


def test_plot_workspace(qapp):
    workspace = PlotWorkspace()
    assert workspace.tab_widget.count() == 6


def test_status_bar(qapp):
    sb = SIStatusBar()
    sb.update_status(project_name="TestProj", analysis_mode="differential")
    assert "TestProj" in sb.project_label.text()


def test_desktop_main_window(qapp):
    win = SIDesktopApp()
    assert win.windowTitle() == "IEEE P370 & Signal Integrity Toolkit"
    assert win.session.workflow_stage == "mode"
