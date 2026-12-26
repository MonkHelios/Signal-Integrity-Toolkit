"""
Project Persistence and Session Management.

Manages AnalysisSession instances and project file operations (.siproj / JSON)
as specified in docs/01_SOFTWARE_ARCHITECTURE.md.
"""

from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Dict, Any, List, Optional
import json
import time


@dataclass
class AnalysisSession:
    """
    Primary engineering state container. Holds all user choices, file references,
    parameter configurations, workflow state, and computed results.
    """
    project_id: str
    project_name: str
    analysis_mode: str = "single_ended"  # 'single_ended', 'differential'
    selected_module_id: Optional[str] = None
    file_paths: Dict[str, str] = field(default_factory=dict)  # parameter_id -> file path
    parameters: Dict[str, Any] = field(default_factory=dict)
    workflow_stage: str = "mode"  # 'mode', 'upload', 'validation', 'module', 'configure', 'run', 'results'
    completed_stages: List[str] = field(default_factory=list)
    results: Dict[str, Any] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "project_id": self.project_id,
            "project_name": self.project_name,
            "analysis_mode": self.analysis_mode,
            "selected_module_id": self.selected_module_id,
            "file_paths": self.file_paths,
            "parameters": self.parameters,
            "workflow_stage": self.workflow_stage,
            "completed_stages": self.completed_stages,
            "results": self.results,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "AnalysisSession":
        return cls(
            project_id=data["project_id"],
            project_name=data["project_name"],
            analysis_mode=data.get("analysis_mode", "single_ended"),
            selected_module_id=data.get("selected_module_id"),
            file_paths=data.get("file_paths", {}),
            parameters=data.get("parameters", {}),
            workflow_stage=data.get("workflow_stage", "mode"),
            completed_stages=data.get("completed_stages", []),
            results=data.get("results", {}),
            created_at=data.get("created_at", time.time()),
            updated_at=data.get("updated_at", time.time()),
        )


class ProjectManager:
    """
    Handles saving and loading AnalysisSession project files (.siproj).
    """

    @staticmethod
    def save_project(session: AnalysisSession, target_file: Path) -> Path:
        target_file = Path(target_file)
        if target_file.suffix != ".siproj":
            target_file = target_file.with_suffix(".siproj")

        target_file.parent.mkdir(parents=True, exist_ok=True)
        session.updated_at = time.time()

        with open(target_file, "w", encoding="utf-8") as f:
            json.dump(session.to_dict(), f, indent=2)

        return target_file

    @staticmethod
    def load_project(source_file: Path) -> AnalysisSession:
        source_file = Path(source_file)
        if not source_file.is_file():
            raise FileNotFoundError(f"Project file not found: {source_file.absolute()}")

        with open(source_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        return AnalysisSession.from_dict(data)
