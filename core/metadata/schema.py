"""
Metadata Schema Specifications for Engineering Modules.

This module defines the data contracts and models for module metadata, parameters,
workflows, plot definitions, validation rules, and engineering documentation as specified
in docs/11_METADATA_SCHEMA.md.
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional, Union


@dataclass
class ParameterMetadata:
    """
    Metadata definition for a module input parameter.
    """
    id: str
    label: str
    type: str  # e.g., 'touchstone', 'float', 'int', 'boolean', 'choice'
    required: bool = True
    default: Optional[Any] = None
    tooltip: Optional[str] = None
    validator: Optional[str] = None
    options: List[Any] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "label": self.label,
            "type": self.type,
            "required": self.required,
            "default": self.default,
            "tooltip": self.tooltip,
            "validator": self.validator,
            "options": self.options,
        }


@dataclass
class WorkflowStep:
    """
    Metadata definition for an engineering workflow stage.
    """
    id: str
    name: str
    description: str = ""

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
        }


@dataclass
class PlotDefinition:
    """
    Metadata definition for a plot tab / plot view.
    """
    id: str
    title: str
    tab: str = "Frequency"  # 'Frequency', 'Time', 'Smith', 'Tables'
    category: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "tab": self.tab,
            "category": self.category,
        }


@dataclass
class ModuleMetadata:
    """
    Root metadata container describing an engineering module.
    """
    id: str
    name: str
    version: str
    category: str
    description: str
    author: str = "SI Team"
    analysis_modes: List[str] = field(default_factory=lambda: ["single_ended", "differential"])
    workflow: List[WorkflowStep] = field(default_factory=list)
    parameters: List[ParameterMetadata] = field(default_factory=list)
    plots: List[PlotDefinition] = field(default_factory=list)
    validation: List[str] = field(default_factory=lambda: ["passivity", "reciprocity", "causality"])
    exports: List[str] = field(default_factory=lambda: ["s2p", "csv", "png"])
    tooltips: Dict[str, str] = field(default_factory=dict)
    engineering_notes: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "version": self.version,
            "category": self.category,
            "description": self.description,
            "author": self.author,
            "analysis_modes": self.analysis_modes,
            "workflow": [step.to_dict() for step in self.workflow],
            "parameters": [p.to_dict() for p in self.parameters],
            "plots": [plot.to_dict() for plot in self.plots],
            "validation": self.validation,
            "exports": self.exports,
            "tooltips": self.tooltips,
            "engineering_notes": self.engineering_notes,
        }
