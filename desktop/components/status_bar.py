"""
PySide6 Status Bar Component.

Bottom status bar displaying active project, mode, selected module, and readiness
state as specified in docs/02_GUI_SPECIFICATION.md.
"""

from PySide6.QtWidgets import QStatusBar, QLabel
from typing import Optional


class SIStatusBar(QStatusBar):
    """
    Status bar displaying application state and active engineering session parameters.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.project_label = QLabel("Project: Untitled", self)
        self.mode_label = QLabel("Mode: Single Ended", self)
        self.module_label = QLabel("Module: None Selected", self)
        self.status_label = QLabel("Ready", self)

        self.addWidget(self.project_label, 1)
        self.addWidget(self.mode_label, 1)
        self.addWidget(self.module_label, 1)
        self.addPermanentWidget(self.status_label, 2)

    def update_status(
        self,
        project_name: str = "Untitled",
        analysis_mode: str = "single_ended",
        module_name: Optional[str] = None,
        status_text: str = "Ready",
    ):
        self.project_label.setText(f"Project: {project_name}")
        self.mode_label.setText(f"Mode: {analysis_mode.replace('_', ' ').title()}")
        self.module_label.setText(f"Module: {module_name or 'None Selected'}")
        self.status_label.setText(status_text)
