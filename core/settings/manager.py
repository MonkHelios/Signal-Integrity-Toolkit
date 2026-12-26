"""
Global User Settings Manager.

Manages application configuration, user preferences, default directories,
plot settings, theme options, and numerical tolerances as specified in
docs/01_SOFTWARE_ARCHITECTURE.md.
"""

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, Any, Optional
import json


@dataclass
class UISettings:
    theme: str = "light"  # 'light', 'dark'
    show_first_time_guidance: bool = True
    font_size: int = 12
    enable_tooltips: bool = True


@dataclass
class PlotSettings:
    default_renderer: str = "plotly"  # 'plotly', 'matplotlib'
    show_grid: bool = True
    line_width: float = 1.5
    default_freq_unit: str = "GHz"  # 'Hz', 'kHz', 'MHz', 'GHz'
    default_magnitude_unit: str = "dB"
    default_time_unit: str = "ns"  # 'ps', 'ns', 'us'


@dataclass
class NumericalTolerances:
    passivity_threshold: float = 1.0
    reciprocity_tolerance_db: float = 0.1
    rational_fit_tolerance_db: float = -500.0
    zero_padding_factor: int = 4


@dataclass
class AppSettings:
    ui: UISettings = field(default_factory=UISettings)
    plot: PlotSettings = field(default_factory=PlotSettings)
    tolerances: NumericalTolerances = field(default_factory=NumericalTolerances)
    default_data_dir: str = str(Path.home() / "Documents" / "SignalIntegrity")

    def to_dict(self) -> Dict[str, Any]:
        return {
            "ui": asdict(self.ui),
            "plot": asdict(self.plot),
            "tolerances": asdict(self.tolerances),
            "default_data_dir": self.default_data_dir,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AppSettings":
        ui_data = data.get("ui", {})
        plot_data = data.get("plot", {})
        tol_data = data.get("tolerances", {})

        return cls(
            ui=UISettings(**ui_data) if isinstance(ui_data, dict) else UISettings(),
            plot=PlotSettings(**plot_data) if isinstance(plot_data, dict) else PlotSettings(),
            tolerances=NumericalTolerances(**tol_data) if isinstance(tol_data, dict) else NumericalTolerances(),
            default_data_dir=data.get("default_data_dir", str(Path.home() / "Documents" / "SignalIntegrity")),
        )


class SettingsManager:
    """
    Manages persistent global application settings stored in user's configuration path.
    """

    def __init__(self, config_path: Optional[Path] = None):
        if config_path is None:
            config_path = Path.home() / ".si_toolkit" / "settings.json"

        self.config_path = Path(config_path)
        self.settings: AppSettings = AppSettings()
        self.load()

    def load(self) -> AppSettings:
        if self.config_path.is_file():
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.settings = AppSettings.from_dict(data)
            except Exception as e:
                print(f"Warning: Failed to load settings from {self.config_path}: {e}")
                self.settings = AppSettings()
        else:
            self.settings = AppSettings()
            self.save()

        return self.settings

    def save(self) -> None:
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, "w", encoding="utf-8") as f:
            json.dump(self.settings.to_dict(), f, indent=2)

    def update(self, new_settings_dict: Dict[str, Any]) -> None:
        current_dict = self.settings.to_dict()
        for k, v in new_settings_dict.items():
            if k in current_dict and isinstance(v, dict):
                current_dict[k].update(v)
            else:
                current_dict[k] = v

        self.settings = AppSettings.from_dict(current_dict)
        self.save()


# Global settings manager instance
settings_manager = SettingsManager()
