"""
Loader and validator for module metadata files.

Parses metadata.yaml files or metadata dictionaries and converts them into
validated ModuleMetadata dataclass instances.
"""

from pathlib import Path
from typing import Dict, Any, Union
import yaml

from core.metadata.schema import (
    ModuleMetadata,
    ParameterMetadata,
    WorkflowStep,
    PlotDefinition,
)


def load_metadata_from_dict(data: Dict[str, Any]) -> ModuleMetadata:
    """
    Parse a dictionary containing module metadata into a ModuleMetadata instance.

    Args:
        data: Raw dictionary parsed from YAML or JSON.

    Returns:
        ModuleMetadata instance.

    Raises:
        ValueError: If required metadata fields are missing.
    """
    required_fields = ["id", "name", "version", "category", "description"]
    missing = [f for f in required_fields if f not in data]
    if missing:
        raise ValueError(f"Metadata dictionary missing required fields: {missing}")

    # Parse parameters
    raw_params = data.get("parameters", [])
    parameters = []
    for p in raw_params:
        if isinstance(p, str):
            parameters.append(
                ParameterMetadata(
                    id=p,
                    label=p.replace("_", " ").title(),
                    type="touchstone" if "fixture" in p or "touchstone" in p or "dut" in p or "reference" in p else "string",
                    required=True if p != "reference" else False,
                )
            )
        elif isinstance(p, dict):
            parameters.append(
                ParameterMetadata(
                    id=p["id"],
                    label=p.get("label", p["id"].replace("_", " ").title()),
                    type=p.get("type", "string"),
                    required=p.get("required", True),
                    default=p.get("default"),
                    tooltip=p.get("tooltip"),
                    validator=p.get("validator"),
                    options=p.get("options", []),
                )
            )

    # Parse workflow steps
    raw_workflow = data.get("workflow", [])
    workflow = []
    for idx, step in enumerate(raw_workflow):
        if isinstance(step, str):
            workflow.append(WorkflowStep(id=f"step_{idx+1}", name=step, description=""))
        elif isinstance(step, dict):
            workflow.append(
                WorkflowStep(
                    id=step.get("id", f"step_{idx+1}"),
                    name=step.get("name", step.get("id", "")),
                    description=step.get("description", ""),
                )
            )

    # Parse plot definitions
    raw_plots = data.get("plots", [])
    plots = []
    for p in raw_plots:
        if isinstance(p, str):
            plots.append(
                PlotDefinition(
                    id=p.lower().replace(" ", "_"),
                    title=p,
                    tab="Time" if "tdr" in p.lower() or "time" in p.lower() else "Frequency",
                )
            )
        elif isinstance(p, dict):
            plots.append(
                PlotDefinition(
                    id=p["id"],
                    title=p.get("title", p["id"].replace("_", " ").title()),
                    tab=p.get("tab", "Frequency"),
                    category=p.get("category"),
                )
            )

    return ModuleMetadata(
        id=data["id"],
        name=data["name"],
        version=str(data["version"]),
        category=data["category"],
        description=data["description"],
        author=data.get("author", "SI Team"),
        analysis_modes=data.get("analysis_modes", ["single_ended", "differential"]),
        workflow=workflow,
        parameters=parameters,
        plots=plots,
        validation=data.get("validation", ["passivity", "reciprocity", "causality"]),
        exports=data.get("exports", ["s2p", "csv", "png"]),
        tooltips=data.get("tooltips", {}),
        engineering_notes=data.get("engineering_notes", []),
    )


def load_metadata_from_yaml(file_path: Union[str, Path]) -> ModuleMetadata:
    """
    Load and parse a metadata.yaml file into a ModuleMetadata instance.

    Args:
        file_path: Path to the metadata.yaml file.

    Returns:
        ModuleMetadata instance.
    """
    path = Path(file_path)
    if not path.is_file():
        raise FileNotFoundError(f"Metadata file not found: {path.absolute()}")

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    if not isinstance(data, dict):
        raise ValueError(f"Invalid YAML structure in {path.absolute()}")

    return load_metadata_from_dict(data)
