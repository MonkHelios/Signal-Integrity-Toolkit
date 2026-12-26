# 01_SOFTWARE_ARCHITECTURE.md

# Software Architecture Specification

Version: 1.0

## Purpose

This document defines the overall software architecture of the IEEE P370 & Signal Integrity Toolkit.

The architecture shall support long-term modular growth while keeping engineering algorithms independent of the user interface.

---

# Layered Architecture

```text
Desktop (PySide6)
          │
Web (Streamlit)
          │
GUI Controller Layer
          │
Module Layer
          │
Core Services
          │
Engineering Algorithms
          │
Scientific Libraries
(NumPy, SciPy, scikit-rf)
```

Only the GUI layer interacts with the user.

Only the engineering layer performs calculations.

---

# Repository Layout

```text
project/

docs/

core/
    touchstone/
    plotting/
    validation/
    vector_fitting/
    exports/
    logging/
    projects/
    utilities/

modules/
    ieee_p370_modified_time_gate/
    tdr/
    tdt/
    peeling/

desktop/

web/

tests/
```

---

# Core Services

Reusable services include:

- Touchstone loading
- Frequency interpolation
- Vector fitting
- Plot generation
- Validation
- Logging
- Project persistence
- Export framework

Engineering modules must reuse these services rather than reimplement them.

---

# Module Discovery

Modules are discovered automatically.

Each module contains:

- metadata.yaml
- algorithm.py

The application scans the modules directory at startup.

---

# Data Flow

```text
User

↓

GUI

↓

Module

↓

Core Services

↓

Algorithm

↓

Results

↓

Plots / Export
```

---

# Data Model

Primary engineering object:

AnalysisSession

Contains:

- analysis mode
- loaded files
- module
- parameters
- workflow state
- results

---

# Backend API

Each module exposes:

- initialize()
- validate()
- execute()
- get_results()
- export()

---

# Frontend Responsibilities

The frontend shall:

- Render metadata
- Collect parameters
- Display workflow
- Display plots
- Trigger execution

The frontend shall not perform engineering calculations.

---

# Logging

Separate logs:

- Application
- Engineering
- Errors

Logs should support debugging and reproducibility.

---

# Configuration

Global settings include:

- Theme
- Default directories
- Plot preferences
- Numerical tolerances

Configuration should be independent of projects.

---

# Project Files

Projects should save:

- Loaded files
- Selected module
- Parameters
- Results (optional)
- Session metadata

---

# Plugin Architecture

Future third-party modules should be installable by adding a new module folder containing:

- metadata.yaml
- algorithm.py

No GUI changes should be required.

---

# Error Handling

Engineering errors should include:

- Cause
- Suggested action
- Technical details

Unexpected exceptions should be logged.

---

# Performance

Correctness is the highest priority.

Optimize only after numerical validation.

---

# Testing Integration

All modules must support automated testing.

The architecture should enable unit, regression and MATLAB comparison tests.

---

# Guiding Principles

- One implementation of every algorithm.
- No GUI logic inside engineering code.
- Metadata drives the interface.
- Reusable services over duplicated code.
- Human-readable architecture over clever abstractions.
