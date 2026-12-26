"""
PySide6 Parameter Pane Component (Version 5).

Left-side parameter pane displaying dynamic controls based on current workflow stage
and module metadata as specified in docs/02_GUI_SPECIFICATION.md.
Includes mutually exclusive upload sections for:
- 'IEEE370 2X THRU' (2X-Thru Fixture, FIX-DUT-FIX Total, Optional Reference)
- 'S-parameter de-embedding' (FIX1-DUT-FIX2, FIX1, FIX2, Optional Reference)
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QRadioButton,
    QCheckBox,
    QButtonGroup,
    QFileDialog,
    QComboBox,
    QFormLayout,
    QGroupBox,
    QFrame,
    QScrollArea,
)
from PySide6.QtCore import Signal, Qt
from typing import Dict, Any, Optional, List
from pathlib import Path

from core.metadata.schema import ModuleMetadata, ParameterMetadata


ACTIVE_GROUP_STYLE = """
    QGroupBox {
        font-weight: bold;
        font-size: 12px;
        color: #0d6efd;
        border: 1.5px solid #0d6efd;
        border-radius: 5px;
        margin-top: 10px;
        padding-top: 8px;
        background-color: #ffffff;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 8px;
        padding: 0 4px;
    }
"""

INACTIVE_GROUP_STYLE = """
    QGroupBox {
        font-weight: bold;
        font-size: 12px;
        color: #6c757d;
        border: 1px solid #ced4da;
        border-radius: 5px;
        margin-top: 10px;
        padding-top: 8px;
        background-color: #f8f9fa;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 8px;
        padding: 0 4px;
    }
"""


class ParameterPane(QWidget):
    """
    Dynamic Parameter Pane rendering controls based on the active workflow stage.
    Emits parameters_changed and continue_requested signals.
    """
    parameters_changed = Signal(dict)
    continue_requested = Signal(str)  # Current stage ID being completed
    export_requested = Signal()       # Trigger export of de-embedded DUT .sNp file

    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_stage = "mode"
        self.analysis_mode = "single_ended"
        self.loaded_files: Dict[str, str] = {}
        self.selected_module_id: Optional[str] = None
        self.module_parameters: Dict[str, Any] = {}
        self.available_modules: List[ModuleMetadata] = []
        self.current_metadata: Optional[ModuleMetadata] = None
        self.deembedded_num_ports: Optional[int] = None
        self.group_2xthru: Optional[QGroupBox] = None
        self.group_sparam: Optional[QGroupBox] = None
        self.export_btn: Optional[QPushButton] = None

        self._init_ui()

    def _init_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)

        # Header title
        self.title_label = QLabel("PARAMETERS", self)
        self.title_label.setStyleSheet("font-weight: bold; font-size: 14px; color: #212529;")
        main_layout.addWidget(self.title_label)

        # Scrollable content area for dynamic controls
        self.scroll_area = QScrollArea(self)
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFrameShape(QFrame.NoFrame)

        self.content_widget = QWidget(self.scroll_area)
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        self.scroll_area.setWidget(self.content_widget)

        main_layout.addWidget(self.scroll_area)

        # Continue / Execute button at bottom
        self.continue_btn = QPushButton("▶ Continue", self)
        self.continue_btn.setStyleSheet("""
            QPushButton {
                background-color: #198754;
                color: white;
                font-weight: bold;
                font-size: 13px;
                padding: 8px 16px;
                border-radius: 4px;
            }
            QPushButton:hover {
                background-color: #157347;
            }
        """)
        self.continue_btn.clicked.connect(self._on_continue_clicked)
        main_layout.addWidget(self.continue_btn)

    def set_stage(
        self,
        stage: str,
        analysis_mode: str,
        loaded_files: Dict[str, str],
        selected_module_id: Optional[str],
        available_modules: List[ModuleMetadata],
        current_metadata: Optional[ModuleMetadata] = None,
        module_parameters: Optional[Dict[str, Any]] = None,
        deembedded_num_ports: Optional[int] = None,
    ):
        self.current_stage = stage
        self.analysis_mode = analysis_mode
        self.loaded_files = loaded_files
        self.selected_module_id = selected_module_id
        self.available_modules = available_modules
        self.current_metadata = current_metadata
        self.deembedded_num_ports = deembedded_num_ports
        if module_parameters is not None:
            self.module_parameters = dict(module_parameters)

        self.group_2xthru = None
        self.group_sparam = None
        self.export_btn = None

        # Clear existing layout controls
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.setParent(None)
                w.deleteLater()

        if stage == "mode":
            self._render_mode_stage()
        elif stage == "module":
            self._render_module_stage()
        elif stage == "upload":
            self._render_upload_stage()
        elif stage == "validation":
            self._render_validation_stage()
        elif stage == "configure":
            self._render_configure_stage()
        elif stage == "run":
            self._render_run_stage()
        elif stage == "results":
            self._render_results_stage()

    def _render_mode_stage(self):
        group = QGroupBox("Analysis Mode", self)
        layout = QVBoxLayout(group)

        self.mode_btn_group = QButtonGroup(self)
        r1 = QRadioButton("Single Ended", self)
        r2 = QRadioButton("Differential", self)

        if self.analysis_mode == "single_ended":
            r1.setChecked(True)
        else:
            r2.setChecked(True)

        self.mode_btn_group.addButton(r1, 1)
        self.mode_btn_group.addButton(r2, 2)

        r1.toggled.connect(self._on_mode_toggled)

        layout.addWidget(r1)
        layout.addWidget(r2)
        self.content_layout.addWidget(group)
        self.content_layout.addStretch()

        self.continue_btn.setText("▶ Continue to Module Selection")

    def _render_module_stage(self):
        group = QGroupBox("Select Engineering Module", self)
        layout = QVBoxLayout(group)

        self.module_combo = QComboBox(self)
        for mod in self.available_modules:
            self.module_combo.addItem(f"{mod.name} ({mod.category})", mod.id)

        if self.selected_module_id:
            idx = self.module_combo.findData(self.selected_module_id)
            if idx >= 0:
                self.module_combo.setCurrentIndex(idx)
        elif self.available_modules:
            self.selected_module_id = self.available_modules[0].id
            self.parameters_changed.emit({"selected_module_id": self.selected_module_id})

        self.module_combo.currentIndexChanged.connect(self._on_module_selected)
        layout.addWidget(self.module_combo)

        if self.available_modules and self.module_combo.currentIndex() >= 0:
            desc = QLabel(self.available_modules[self.module_combo.currentIndex()].description, self)
            desc.setWordWrap(True)
            desc.setStyleSheet("color: #6c757d; font-style: italic; font-size: 11px;")
            layout.addWidget(desc)

        self.content_layout.addWidget(group)
        self.content_layout.addStretch()
        self.continue_btn.setText("▶ Continue to Touchstone Upload")

    def _render_upload_stage(self):
        is_sparam_active = (self.selected_module_id == "s_parameter_deembedding")
        is_2xthru_active = not is_sparam_active

        # ------------------------------------------------------------------
        # Section 1: IEEE370 2X THRU (renamed from Touchstone Files)
        # ------------------------------------------------------------------
        self.group_2xthru = QGroupBox("IEEE370 2X THRU", self)
        self.group_2xthru.setCheckable(True)
        self.group_2xthru.setChecked(is_2xthru_active)
        self.group_2xthru.setStyleSheet(ACTIVE_GROUP_STYLE if is_2xthru_active else INACTIVE_GROUP_STYLE)
        self.group_2xthru.toggled.connect(
            lambda checked: self._on_upload_section_toggled("ieee_p370_modified_time_gate", checked)
        )
        layout_2x = QVBoxLayout(self.group_2xthru)

        # 1. 2X-Thru Fixture File
        layout_2x.addWidget(QLabel("2X-Thru Fixture (*.s2p):"))
        layout_2x.addLayout(self._create_file_upload_row("fixture", "Select Fixture File..."))

        # 2. FIX-DUT-FIX File
        layout_2x.addWidget(QLabel("FIX-DUT-FIX Total (*.s2p):"))
        layout_2x.addLayout(self._create_file_upload_row("fixture_dut_fixture", "Select FIX-DUT-FIX File..."))

        # 3. Optional Reference File
        layout_2x.addWidget(QLabel("Reference File (Optional):"))
        layout_2x.addLayout(self._create_file_upload_row("reference", "Select Reference File..."))

        opt_info_2x = QLabel(
            "ⓘ Optional: Upload reference DUT file only if you have benchmark data and wish to compare tool performance.",
            self,
        )
        opt_info_2x.setWordWrap(True)
        opt_info_2x.setStyleSheet("color: #6c757d; font-size: 10px; font-style: italic; margin-top: 2px;")
        layout_2x.addWidget(opt_info_2x)

        self.content_layout.addWidget(self.group_2xthru)

        # ------------------------------------------------------------------
        # Section 2: S-parameter de-embedding (FIX1-DUT-FIX2 + FIX1 + FIX2)
        # ------------------------------------------------------------------
        self.group_sparam = QGroupBox("S-parameter de-embedding", self)
        self.group_sparam.setCheckable(True)
        self.group_sparam.setChecked(is_sparam_active)
        self.group_sparam.setStyleSheet(ACTIVE_GROUP_STYLE if is_sparam_active else INACTIVE_GROUP_STYLE)
        self.group_sparam.toggled.connect(
            lambda checked: self._on_upload_section_toggled("s_parameter_deembedding", checked)
        )
        layout_sp = QVBoxLayout(self.group_sparam)

        # 1. FIX1-DUT-FIX2 Total S-parameter
        layout_sp.addWidget(QLabel("FIX1-DUT-FIX2 (*.s2p):"))
        layout_sp.addLayout(self._create_file_upload_row("sparam_fdf", "Select FIX1-DUT-FIX2 File..."))

        # 2. FIX1 Fixture S-parameter
        layout_sp.addWidget(QLabel("FIX1 (*.s2p):"))
        layout_sp.addLayout(self._create_file_upload_row("sparam_fix1", "Select FIX1 File..."))

        # 3. FIX2 Fixture S-parameter
        layout_sp.addWidget(QLabel("FIX2 (*.s2p):"))
        layout_sp.addLayout(self._create_file_upload_row("sparam_fix2", "Select FIX2 File..."))

        # 4. Optional Reference DUT File
        layout_sp.addWidget(QLabel("Reference File (Optional):"))
        layout_sp.addLayout(self._create_file_upload_row("sparam_reference", "Select Reference File..."))

        opt_info_sp = QLabel(
            "ⓘ Optional: Upload reference DUT file only if you have benchmark data and wish to compare tool performance.",
            self,
        )
        opt_info_sp.setWordWrap(True)
        opt_info_sp.setStyleSheet("color: #6c757d; font-size: 10px; font-style: italic; margin-top: 2px;")
        layout_sp.addWidget(opt_info_sp)

        self.content_layout.addWidget(self.group_sparam)
        self.content_layout.addStretch()

        self.continue_btn.setText("▶ Continue to Validation")

    def _on_upload_section_toggled(self, module_id: str, checked: bool):
        """
        Keep 'IEEE370 2X THRU' and 'S-parameter de-embedding' mutually exclusive
        and synchronized with the selected engineering module.
        """
        if checked:
            if self.selected_module_id != module_id:
                self.selected_module_id = module_id
                self.parameters_changed.emit({"selected_module_id": module_id})
        else:
            # Prevent unchecking the currently active section without selecting the other
            if self.selected_module_id == module_id or (
                module_id == "ieee_p370_modified_time_gate" and self.selected_module_id != "s_parameter_deembedding"
            ):
                target_group = self.group_sparam if module_id == "s_parameter_deembedding" else self.group_2xthru
                if target_group is not None:
                    target_group.blockSignals(True)
                    target_group.setChecked(True)
                    target_group.blockSignals(False)

    def _create_file_upload_row(self, param_id: str, default_label: str) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.setSpacing(6)

        file_path = self.loaded_files.get(param_id, "")
        btn_text = Path(file_path).name if file_path else default_label

        file_btn = QPushButton(btn_text, self)
        file_btn.setToolTip(file_path or default_label)
        file_btn.clicked.connect(lambda: self._select_file(param_id))
        row.addWidget(file_btn, stretch=1)

        # X-shaped remove button
        remove_btn = QPushButton("✕", self)
        remove_btn.setFixedSize(26, 26)
        remove_btn.setToolTip("Remove uploaded file")
        remove_btn.setCursor(Qt.PointingHandCursor)
        remove_btn.setEnabled(bool(file_path))
        remove_btn.setStyleSheet("""
            QPushButton {
                color: #dc3545;
                border: 1px solid #dc3545;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12px;
                background-color: #ffffff;
            }
            QPushButton:hover {
                background-color: #dc3545;
                color: #ffffff;
            }
            QPushButton:disabled {
                color: #adb5bd;
                border: 1px solid #dee2e6;
                background-color: #f8f9fa;
            }
        """)
        remove_btn.clicked.connect(lambda: self._remove_file(param_id))
        row.addWidget(remove_btn)

        return row

    def _render_validation_stage(self):
        lbl = QLabel("Touchstone datasets loaded.\nReview validation checks in the Validation tab, then click Continue.", self)
        lbl.setWordWrap(True)
        self.content_layout.addWidget(lbl)
        self.content_layout.addStretch()
        self.continue_btn.setText("▶ Continue to Configuration")

    def _render_configure_stage(self):
        group = QGroupBox("Module Parameters", self)
        layout = QFormLayout(group)

        if self.current_metadata:
            for p in self.current_metadata.parameters:
                if p.type == "boolean":
                    chk = QCheckBox(self)
                    val = self.module_parameters.get(p.id, bool(p.default))
                    chk.setChecked(bool(val))
                    if p.tooltip:
                        chk.setToolTip(p.tooltip)
                    chk.toggled.connect(lambda state, pid=p.id: self._on_bool_param_toggled(pid, state))
                    lbl = QLabel(p.label, self)
                    if p.tooltip:
                        lbl.setToolTip(p.tooltip)
                    layout.addRow(lbl, chk)
                elif p.type == "touchstone":
                    val = self.loaded_files.get(p.id, "")
                    if val:
                        lbl = QLabel(Path(val).name, self)
                        lbl.setToolTip(val)
                        lbl.setStyleSheet("color: #198754; font-weight: bold;")
                    else:
                        lbl = QLabel("Not Uploaded", self)
                        lbl.setStyleSheet("color: #dc3545; font-weight: bold;")
                    layout.addRow(p.label, lbl)

        self.content_layout.addWidget(group)
        self.content_layout.addStretch()
        self.continue_btn.setText("⚡ Execute Algorithm")

    def _on_bool_param_toggled(self, param_id: str, checked: bool):
        self.module_parameters[param_id] = bool(checked)
        self.parameters_changed.emit({"module_parameters": dict(self.module_parameters)})

    def _create_export_dut_button(self) -> QPushButton:
        ext_label = f".s{self.deembedded_num_ports}p" if self.deembedded_num_ports else ".sNp"
        btn = QPushButton(f"💾 Export De-embedded DUT ({ext_label})", self)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setToolTip(f"Save the de-embedded DUT S-parameters to a Touchstone ({ext_label}) file")
        btn.setStyleSheet("""
            QPushButton {
                background-color: #0d6efd;
                color: white;
                font-weight: bold;
                font-size: 12px;
                padding: 8px 12px;
                border-radius: 4px;
                margin-top: 8px;
            }
            QPushButton:hover {
                background-color: #0b5ed7;
            }
            QPushButton:disabled {
                background-color: #adb5bd;
                color: #f8f9fa;
            }
        """)
        btn.setEnabled(self.deembedded_num_ports is not None)
        btn.clicked.connect(self.export_requested.emit)
        return btn

    def _render_run_stage(self):
        lbl = QLabel("Algorithm execution complete.\nClick Review Results to inspect DUT TDR impedance profile.", self)
        lbl.setWordWrap(True)
        self.content_layout.addWidget(lbl)

        if self.deembedded_num_ports is not None:
            self.export_btn = self._create_export_dut_button()
            self.content_layout.addWidget(self.export_btn)

        self.content_layout.addStretch()
        self.continue_btn.setText("▶ Review Results")

    def _render_results_stage(self):
        lbl = QLabel("De-embedding complete.\nReview frequency & time domain responses in Plot Workspace.", self)
        lbl.setWordWrap(True)
        self.content_layout.addWidget(lbl)

        self.export_btn = self._create_export_dut_button()
        self.content_layout.addWidget(self.export_btn)

        self.content_layout.addStretch()
        self.continue_btn.setText("✔ Stage Complete")

    def _on_mode_toggled(self, checked: bool):
        mode = "single_ended" if checked else "differential"
        self.analysis_mode = mode
        self.parameters_changed.emit({"analysis_mode": mode})

    def _select_file(self, param_id: str):
        file_path, _ = QFileDialog.getOpenFileName(
            self, f"Select Touchstone File for {param_id}", "", "Touchstone Files (*.s1p *.s2p *.s4p *.s8p *.ts);;All Files (*)"
        )
        if file_path:
            self.loaded_files[param_id] = file_path
            self.parameters_changed.emit({"loaded_files": self.loaded_files})

    def _remove_file(self, param_id: str):
        if param_id in self.loaded_files:
            del self.loaded_files[param_id]
            self.parameters_changed.emit({"loaded_files": self.loaded_files})

    def _on_module_selected(self, index: int):
        mod_id = self.module_combo.itemData(index)
        self.selected_module_id = mod_id
        self.parameters_changed.emit({"selected_module_id": mod_id})

    def _on_continue_clicked(self):
        self.continue_requested.emit(self.current_stage)
