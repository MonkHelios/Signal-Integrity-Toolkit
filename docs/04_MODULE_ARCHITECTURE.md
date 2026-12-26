# 04_MODULE_ARCHITECTURE.md

# Module Architecture Specification

Version: 1.0

## Purpose

This document defines the contract that every engineering module must follow.
The GUI shall be metadata-driven. A module declares its capabilities through
metadata and implements only engineering logic in Python.

---

# Module Layout

```text
module_name/
├── metadata.yaml
├── algorithm.py
├── validators.py
├── plots.py
├── exports.py
├── tests/
├── docs/
└── assets/
```

## Responsibilities

metadata.yaml
- Declares module identity
- Parameters
- Workflow
- Tooltips
- Engineering notes
- Plot definitions
- Validation rules
- Export formats

algorithm.py
- Pure engineering implementation
- No GUI code

validators.py
- Input validation
- Engineering checks

plots.py
- Plot generation
- Shared plotting helpers

exports.py
- Touchstone
- CSV
- PNG
- PDF (future)

---

# Metadata Schema

```yaml
id: ieee_p370_modified_time_gate
name: IEEE P370 Modified Time Gate
category: Frequency Domain
description: Continuous-time error-box extraction

analysis_modes:
  - single_ended
  - differential

parameters:
  - fixture
  - fixture_dut_fixture
  - reference

workflow:
  - Load Touchstone
  - Validate
  - Estimate Delay
  - Rational Fit
  - Continuous-Time Model
  - Generate Error Boxes
  - De-embed DUT
  - Compare Results

plots:
  - S Parameters
  - Error
  - Smith
  - Tables

exports:
  - s2p
  - csv
  - png
```

---

# Module Lifecycle

1. Register
2. Load metadata
3. Render parameters
4. Validate input
5. Execute algorithm
6. Generate plots
7. Export results

---

# Parameter Model

Each parameter contains:

- id
- label
- type
- required
- default
- tooltip
- validator

---

# Workflow Model

Each workflow step contains

- id
- display name
- description
- progress state

The Engineering Workflow panel shall be generated directly from metadata.

---

# Plot Model

Each plot defines

- id
- title
- category
- renderer
- export support

The Plot Workspace automatically creates tabs from this list.

---

# Validation

Each module may register:

- File validation
- Frequency validation
- Port validation
- Engineering validation

Validation messages should include:

- Severity
- Message
- Suggested fix

---

# Backend Contract

Every module exposes:

- initialize()
- validate()
- execute()
- results()
- export()

The GUI must never call internal helper functions directly.

---

# Design Rules

- No GUI imports inside engineering code.
- No duplicated algorithms.
- One responsibility per file.
- Shared utilities belong in the core library.

---

# Future Compatibility

Future modules such as:

- Peeling
- TDR
- TDT
- COM
- Eye Diagram
- Mixed Mode

shall follow exactly the same contract without requiring GUI redesign.

---

# Guiding Principle

A new engineering module should be installable by adding one folder containing
metadata and engineering code. The application should discover it automatically
and build the user interface from its metadata without modifying existing
modules.
