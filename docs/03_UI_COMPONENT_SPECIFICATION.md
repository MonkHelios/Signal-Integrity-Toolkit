# 03_UI_COMPONENT_SPECIFICATION.md

# UI Component Specification
Version: 1.0

## Purpose

This document defines reusable GUI components. It specifies component behavior and interfaces, not engineering algorithms.

All frontends (PySide6 and Streamlit) should implement these components consistently.

---

# Design Principles

- Metadata-driven UI
- Reusable components
- Stateless where practical
- Backend-independent
- Consistent behavior

---

# Component: Pipeline Ribbon

Purpose:
Display the application's high-level workflow.

Stages:
- Mode
- Upload
- Validation
- Module
- Configure
- Run
- Results

Inputs:
- Current stage
- Completed stages

Outputs:
- Stage selected event

Rules:
- Never auto-advance.
- Allow navigation to completed stages.

---

# Component: Parameter Pane

Purpose:
Render parameters from module metadata.

Inputs:
- Parameter schema
- Current values

Outputs:
- Validated parameter object
- Continue event

Features:
- Dynamic controls
- Required/optional indicators
- Inline validation
- Reset defaults

---

# Component: File Upload

Purpose:
Load Touchstone files.

Supported:
- Fixture
- Fixture-DUT-Fixture
- DUT (future)
- Reference (optional)

Validation:
- Extension
- Port count
- Frequency grid

---

# Component: Module Selector

Purpose:
Display available modules grouped by category.

Categories:
- Frequency Domain
- Time Domain
- Validation
- Utilities

Data Source:
Module metadata.

---

# Component: Engineering Workflow Panel

Purpose:
Display algorithm progress.

Inputs:
Workflow metadata.

States:
- Pending
- Active
- Complete
- Error

Rules:
Reflect engineering steps, not software tasks.

---

# Component: Plot Workspace

Purpose:
Display engineering results.

Tabs:
- Frequency
- Time
- Smith
- Error
- Tables
- Logs

Rules:
Tabs generated from module metadata.

---

# Component: Plot Toolbar

Controls:
- Zoom
- Pan
- Crosshair
- Measure
- Export PNG
- Export CSV
- Reset

Shared across all plots.

---

# Component: Engineering Notes

Purpose:
Explain the current engineering step.

Source:
Module metadata.

Updates:
Automatic as workflow advances.

---

# Component: Validation Panel

Purpose:
Display validation checks.

Checks:
- Frequency
- Ports
- Passivity
- Reciprocity
- Causality

Display:
Severity, message, suggested action.

---

# Component: Results Summary

Display:
- Algorithm executed
- Runtime
- Outputs
- Export options

---

# Component: Tooltip

Purpose:
Explain engineering terminology.

Length:
One or two sentences.

Never provide long tutorials.

---

# Component: Progress View

Purpose:
Display long-running algorithm progress.

Must report engineering stages instead of percentages whenever possible.

---

# Component: Notifications

Levels:
- Information
- Warning
- Error

Notifications should be concise and actionable.

---

# Component: Status Bar

Display:
- Current project
- Selected module
- Loaded files
- Ready/Busy state

---

# Component: Export Dialog

Supported formats:
- Touchstone
- CSV
- PNG

Future:
- PDF
- HTML reports

---

# Component Relationships

Pipeline Ribbon
        ↓
Parameter Pane
        ↓
Validation
        ↓
Module Execution
        ↓
Engineering Workflow
        ↓
Plot Workspace
        ↓
Results & Export

---

# Metadata Dependency

All dynamic UI shall be generated from module metadata whenever possible.

The GUI must avoid hard-coded engineering workflows, parameter lists, plot tabs and tooltips.

---

# Future Components

- Plugin Browser
- Project Explorer
- Session Manager
- Batch Processing
- Recent Projects
- Workspace Layout Manager

---

# Guiding Principle

Every UI component should be reusable by any engineering module without requiring modification of the component implementation.
