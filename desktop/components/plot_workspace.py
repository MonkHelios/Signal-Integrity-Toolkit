"""
PySide6 Plot Workspace Component.

Central tabbed workspace for rendering interactive Plotly charts, tables, logs,
engineering notes, and validation reports using QWebEngineView as specified in
docs/02_GUI_SPECIFICATION.md.
"""

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QTabWidget,
    QTextBrowser,
    QLabel,
)
from PySide6.QtCore import Qt
from PySide6.QtWebEngineWidgets import QWebEngineView
from typing import Dict, Any, List, Optional
import plotly.graph_objects as go

from core.plotting.engine import SIPlotter
from core.validation.framework import ValidationResult


class PlotWorkspace(QWidget):
    """
    Main central workspace displaying interactive engineering tabs:
    Frequency, Time, Error, Validation, Engineering Notes, Logs.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)

        self.tab_widget = QTabWidget(self)
        self.tab_widget.setDocumentMode(True)

        # Tab 1: Frequency Domain Plots (QWebEngineView with JS engine for Plotly)
        self.freq_view = QWebEngineView(self)
        self.tab_widget.addTab(self.freq_view, "Frequency")

        # Tab 2: Time Domain / TDR Plots
        self.time_view = QWebEngineView(self)
        self.tab_widget.addTab(self.time_view, "Time")

        # Tab 3: Error Plots
        self.error_view = QWebEngineView(self)
        self.tab_widget.addTab(self.error_view, "Error")

        # Tab 4: Validation Panel
        self.val_browser = QTextBrowser(self)
        self.tab_widget.addTab(self.val_browser, "Validation")

        # Tab 5: Engineering Notes
        self.notes_browser = QTextBrowser(self)
        self.tab_widget.addTab(self.notes_browser, "Engineering Notes")

        # Tab 6: Logs
        self.logs_browser = QTextBrowser(self)
        self.tab_widget.addTab(self.logs_browser, "Logs")

        layout.addWidget(self.tab_widget)
        self.display_welcome_message()

    def display_welcome_message(self):
        welcome_html = """
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; padding: 30px; color: #212529; background-color: #ffffff; }
                h2 { color: #0d6efd; margin-bottom: 10px; }
                hr { border: 0; height: 1px; background: #e9ecef; margin-bottom: 20px; }
                li { margin-bottom: 8px; font-size: 14px; }
                .card { background-color: #f8f9fa; border-left: 4px solid #0d6efd; padding: 15px; border-radius: 4px; }
            </style>
        </head>
        <body>
            <h2>IEEE P370 & Signal Integrity Toolkit</h2>
            <p>Welcome to the Signal Integrity Engineering Workbench.</p>
            <hr/>
            <div class="card">
                <b>Workflow Progression:</b>
                <ol>
                    <li>Select <b>Analysis Mode</b> (Single Ended or Differential).</li>
                    <li>Select an <b>Engineering Module</b> (IEEE P370 Modified Time Gate or S-Parameter De-embedding).</li>
                    <li>Upload Touchstone files under <b>IEEE370 2X THRU</b> or <b>S-parameter de-embedding</b> (.s2p / .sNp).</li>
                    <li>Run dataset passivity, reciprocity, and grid compatibility validation.</li>
                    <li>Configure parameters and execute de-embedding to view DUT frequency &amp; TDR impedance responses.</li>
                </ol>
            </div>
        </body>
        </html>
        """
        self.freq_view.setHtml(welcome_html)
        self.time_view.setHtml("<h3 style='font-family: Arial; color: #6c757d; padding: 20px;'>Time Domain / TDR Workspace Ready.</h3>")
        self.error_view.setHtml("<h3 style='font-family: Arial; color: #6c757d; padding: 20px;'>Error Plot Workspace Ready.</h3>")
        self.notes_browser.setHtml("<p>Engineering notes will update as the algorithm progresses.</p>")
        self.val_browser.setHtml("<p>Run validation to view passivity, reciprocity, and grid quality results.</p>")
        self.logs_browser.setHtml("<p>Application session started.</p>")

    def render_plotly_figure(self, fig: go.Figure, tab_name: str = "Frequency"):
        html_content = fig.to_html(include_plotlyjs="cdn", full_html=True)

        if tab_name == "Frequency":
            self.freq_view.setHtml(html_content)
            self.tab_widget.setCurrentWidget(self.freq_view)
        elif tab_name == "Time":
            self.time_view.setHtml(html_content)
            self.tab_widget.setCurrentWidget(self.time_view)
        elif tab_name == "Error":
            self.error_view.setHtml(html_content)
            self.tab_widget.setCurrentWidget(self.error_view)

    def render_validation_results(self, results: List[ValidationResult]):
        html = """
        <div style="font-family: Arial, sans-serif; padding: 20px;">
            <h3>Engineering Validation Report</h3>
            <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse; width: 100%;">
                <tr style="background-color: #f8f9fa;">
                    <th>Check</th>
                    <th>Status</th>
                    <th>Details</th>
                    <th>Suggested Fix</th>
                </tr>
        """
        for r in results:
            color = "#198754" if r.status == "PASS" else ("#ffc107" if r.status == "WARNING" else "#dc3545")
            badge = f"<span style='background-color: {color}; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;'>{r.status}</span>"
            fix_str = r.suggested_fix or "None"
            html += f"""
                <tr>
                    <td><b>{r.check_name}</b></td>
                    <td>{badge}</td>
                    <td>{r.details}</td>
                    <td>{fix_str}</td>
                </tr>
            """
        html += "</table></div>"
        self.val_browser.setHtml(html)
        self.tab_widget.setCurrentWidget(self.val_browser)

    def render_engineering_notes(self, notes: List[str]):
        html = "<div style='font-family: Arial, sans-serif; padding: 20px;'><h3>Engineering Notes & Assumptions</h3><ul>"
        for note in notes:
            html += f"<li style='margin-bottom: 8px;'>{note}</li>"
        html += "</ul></div>"
        self.notes_browser.setHtml(html)

    def append_log(self, text: str):
        current = self.logs_browser.toPlainText()
        self.logs_browser.setPlainText(current + "\n" + text if current else text)

    def select_tab(self, tab_name: str):
        mapping = {
            "Frequency": self.freq_view,
            "Time": self.time_view,
            "Error": self.error_view,
            "Validation": self.val_browser,
            "Notes": self.notes_browser,
            "Engineering Notes": self.notes_browser,
            "Logs": self.logs_browser,
        }
        if tab_name in mapping:
            self.tab_widget.setCurrentWidget(mapping[tab_name])

