"""
Settings package initializer.
"""

from core.settings.manager import (
    AppSettings,
    UISettings,
    PlotSettings,
    NumericalTolerances,
    SettingsManager,
    settings_manager,
)

__all__ = [
    "AppSettings",
    "UISettings",
    "PlotSettings",
    "NumericalTolerances",
    "SettingsManager",
    "settings_manager",
]
