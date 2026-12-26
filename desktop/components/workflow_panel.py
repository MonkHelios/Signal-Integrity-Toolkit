"""
PySide6 Engineering Workflow Panel Component.

Displays step-by-step engineering algorithm progress as specified in
docs/02_GUI_SPECIFICATION.md and docs/03_UI_COMPONENT_SPECIFICATION.md.
Supports in-place label updates to prevent text overlap.
"""

from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QGroupBox, QFrame
from PySide6.QtCore import Qt
from typing import List, Dict, Any, Optional

from core.metadata.schema import WorkflowStep


class EngineeringWorkflowPanel(QWidget):
    """
    Panel showing step-by-step algorithm progression.
    States: Completed (✓), Active (►), Pending (□).
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.steps: List[WorkflowStep] = []
        self.active_step_id: Optional[str] = None
        self.completed_step_ids: List[str] = []
        self.label_map: Dict[str, QLabel] = {}
        self.placeholder_label: Optional[QLabel] = None
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        group = QGroupBox("ENGINEERING WORKFLOW", self)
        group.setStyleSheet("QGroupBox { font-weight: bold; font-size: 13px; color: #212529; }")

        self.group_layout = QVBoxLayout(group)
        self.group_layout.setContentsMargins(10, 15, 10, 10)
        self.group_layout.setSpacing(8)

        layout.addWidget(group)
        self.update_steps([], None, [])

    def _rebuild_labels(self):
        # Remove all widgets synchronously
        while self.group_layout.count():
            item = self.group_layout.takeAt(0)
            w = item.widget()
            if w:
                w.setParent(None)
                w.deleteLater()

        self.label_map.clear()

        if not self.steps:
            self.placeholder_label = QLabel("Select an engineering module to view workflow steps.", self)
            self.placeholder_label.setWordWrap(True)
            self.placeholder_label.setStyleSheet("color: #6c757d; font-style: italic;")
            self.group_layout.addWidget(self.placeholder_label)
        else:
            self.placeholder_label = None
            for step in self.steps:
                lbl = QLabel(self)
                lbl.setWordWrap(True)
                self.label_map[step.id] = lbl
                self.group_layout.addWidget(lbl)

        self.group_layout.addStretch()

    def update_steps(
        self,
        steps: List[WorkflowStep],
        active_step_id: Optional[str],
        completed_step_ids: List[str],
    ):
        step_ids = [s.id for s in steps]
        current_ids = list(self.label_map.keys())

        if step_ids != current_ids:
            self.steps = steps
            self._rebuild_labels()

        self.active_step_id = active_step_id
        self.completed_step_ids = completed_step_ids

        for step in self.steps:
            lbl = self.label_map.get(step.id)
            if not lbl:
                continue

            if step.id in self.completed_step_ids:
                lbl.setText(f"✓  {step.name}")
                lbl.setStyleSheet("color: #198754; font-weight: bold; font-size: 12px; background-color: transparent; padding: 2px 4px;")
            elif step.id == self.active_step_id:
                lbl.setText(f"►  {step.name}")
                lbl.setStyleSheet("color: #0d6efd; font-weight: bold; font-size: 12px; background-color: #e7f1ff; padding: 2px 4px; border-radius: 3px;")
            else:
                lbl.setText(f"□  {step.name}")
                lbl.setStyleSheet("color: #6c757d; font-size: 12px; background-color: transparent; padding: 2px 4px;")
