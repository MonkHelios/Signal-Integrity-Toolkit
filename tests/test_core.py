"""
Unit Tests for Phase 1 Core Services.

Validates Metadata Framework, Module Registry, Settings Manager, Project Manager,
Logging Service, Touchstone IO, Validation Framework, and Plotting Framework.
"""

import pytest
import numpy as np
from pathlib import Path
import tempfile
import yaml

from core.metadata.schema import ModuleMetadata, ParameterMetadata, WorkflowStep, PlotDefinition
from core.metadata.loader import load_metadata_from_dict, load_metadata_from_yaml
from core.modules.discovery import ModuleRegistry
from core.logging.logger import SILoggerService
from core.settings.manager import SettingsManager, AppSettings
from core.projects.manager import AnalysisSession, ProjectManager
from core.touchstone.io import TouchstoneData, create_touchstone_data, load_touchstone
from core.validation.framework import SIValidator
from core.plotting.engine import SIPlotter


def test_metadata_schema_and_loader():
    data = {
        "id": "test_module",
        "name": "Test Module",
        "version": "1.0",
        "category": "Frequency Domain",
        "description": "Test module description",
        "parameters": [
            {"id": "fixture", "label": "Fixture", "type": "touchstone", "required": True}
        ],
        "workflow": [
            {"id": "step1", "name": "Step 1", "description": "Desc"}
        ],
        "plots": [
            {"id": "s_params", "title": "S Parameters", "tab": "Frequency"}
        ]
    }

    meta = load_metadata_from_dict(data)
    assert meta.id == "test_module"
    assert meta.name == "Test Module"
    assert len(meta.parameters) == 1
    assert meta.parameters[0].id == "fixture"
    assert len(meta.workflow) == 1
    assert len(meta.plots) == 1


def test_touchstone_io():
    freqs = np.linspace(1e9, 10e9, 10)
    s_params = np.zeros((2, 2, 10), dtype=complex)
    s_params[0, 1, :] = 0.5 * np.exp(-1j * freqs / 1e9)
    s_params[1, 0, :] = 0.5 * np.exp(-1j * freqs / 1e9)

    ts = create_touchstone_data(s_params, freqs, z0=50.0, name="Test2Port")
    assert ts.num_ports == 2
    assert ts.n_points == 10
    assert ts.is_uniform() == True
    assert ts.has_dc() == False

    with tempfile.TemporaryDirectory() as tmpdir:
        out_path = Path(tmpdir) / "test.s2p"
        ts.write_touchstone(out_path)
        assert out_path.is_file()

        loaded_ts = load_touchstone(out_path)
        assert loaded_ts.num_ports == 2
        assert loaded_ts.n_points == 10


def test_validation_framework():
    freqs = np.linspace(0, 10e9, 11)
    s_params = np.zeros((2, 2, 11), dtype=complex)
    s_params[0, 1, :] = 0.8
    s_params[1, 0, :] = 0.8

    ts = create_touchstone_data(s_params, freqs, z0=50.0)

    passivity_res = SIValidator.check_passivity(ts)
    assert passivity_res.status == "PASS"

    reciprocity_res = SIValidator.check_reciprocity(ts)
    assert reciprocity_res.status == "PASS"

    grid_res = SIValidator.check_frequency_grid(ts)
    assert grid_res.status == "PASS"


def test_settings_manager():
    with tempfile.TemporaryDirectory() as tmpdir:
        cfg_file = Path(tmpdir) / "settings.json"
        sm = SettingsManager(config_path=cfg_file)
        assert sm.settings.ui.theme == "light"

        sm.update({"ui": {"theme": "dark"}})
        assert sm.settings.ui.theme == "dark"

        sm2 = SettingsManager(config_path=cfg_file)
        assert sm2.settings.ui.theme == "dark"


def test_project_manager():
    session = AnalysisSession(
        project_id="proj_001",
        project_name="Deembed Test Project",
        analysis_mode="single_ended",
    )

    with tempfile.TemporaryDirectory() as tmpdir:
        proj_file = Path(tmpdir) / "test.siproj"
        saved_file = ProjectManager.save_project(session, proj_file)
        assert saved_file.is_file()

        loaded_session = ProjectManager.load_project(saved_file)
        assert loaded_session.project_id == "proj_001"
        assert loaded_session.project_name == "Deembed Test Project"


def test_plotting_framework():
    freqs = np.linspace(1e9, 10e9, 10)
    s_params = np.zeros((2, 2, 10), dtype=complex)
    s_params[0, 1, :] = 0.5

    ts = create_touchstone_data(s_params, freqs)
    fig = SIPlotter.plot_sparameters({"DUT": ts})
    assert fig is not None
    assert len(fig.data) > 0
