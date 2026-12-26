"""
PySide6 Pipeline Ribbon Component.

Displays the permanent high-level workflow ribbon as specified in docs/02_GUI_SPECIFICATION.md.
Stages: Mode -> Upload -> Validation -> Module -> Configure -> Run -> Results
"""

from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QFrame, QSizePolicy
from PySide6.QtCore import Signal, Qt
from typing import List


class PipelineRibbon(QWidget):
    """
    Pipeline Ribbon showing permanent workflow progress.
    Emits stage_selected signal when a user clicks a completed or current stage.
    """
    stage_selected = Signal(str)

    STAGES = [
        ("mode", "1. Mode"),
        ("module", "2. Module"),
        ("upload", "3. Upload"),
        ("validation", "4. Validation"),
        ("configure", "5. Configure"),
        ("run", "6. Run"),
        ("results", "7. Results"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_stage = "mode"
        self.completed_stages: List[str] = []
        self.buttons = {}
        self.setFixedHeight(48)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(4)

        container_frame = QFrame(self)
        container_frame.setFixedHeight(42)
        container_frame.setStyleSheet("""
            QFrame {
                background-color: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 6px;
            }
        """)
        frame_layout = QHBoxLayout(container_frame)
        frame_layout.setContentsMargins(4, 2, 4, 2)

        for idx, (stage_id, stage_name) in enumerate(self.STAGES):
            btn = QPushButton(stage_name, self)
            btn.setFlat(True)
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, s=stage_id: self._on_stage_clicked(s))
            self.buttons[stage_id] = btn
            frame_layout.addWidget(btn)

            if idx < len(self.STAGES) - 1:
                sep = QLabel("─", self)
                sep.setStyleSheet("color: #adb5bd; font-weight: bold;")
                frame_layout.addWidget(sep)

        layout.addWidget(container_frame)
        self.update_ribbon("mode", [])

    def update_ribbon(self, current_stage: str, completed_stages: List[str]):
        self.current_stage = current_stage
        self.completed_stages = completed_stages

        for stage_id, stage_name in self.STAGES:
            btn = self.buttons[stage_id]
            if stage_id == self.current_stage:
                btn.setText(f"● {stage_name}")
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #0d6efd;
                        color: white;
                        font-weight: bold;
                        border-radius: 4px;
                        padding: 4px 10px;
                    }
                """)
                btn.setEnabled(True)
            elif stage_id in self.completed_stages:
                btn.setText(f"✓ {stage_name}")
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: #e8f5e9;
                        color: #2e7d32;
                        font-weight: bold;
                        border-radius: 4px;
                        padding: 4px 10px;
                    }
                """)
                btn.setEnabled(True)
            else:
                btn.setText(f"○ {stage_name}")
                btn.setStyleSheet("""
                    QPushButton {
                        background-color: transparent;
                        color: #6c757d;
                        border-radius: 4px;
                        padding: 4px 10px;
                    }
                """)
                btn.setEnabled(False)

    def _on_stage_clicked(self, stage_id: str):
        if stage_id in self.completed_stages or stage_id == self.current_stage:
            self.stage_selected.emit(stage_id)
