# 11_METADATA_SCHEMA.md

# Metadata Schema Specification

Version: 1.0

## Purpose

This document defines the metadata contract used by every engineering module.

The GUI, workflow, parameter rendering, engineering notes, validation panels,
and plot workspace shall be generated from metadata wherever practical.

---

# Philosophy

Engineering modules should describe themselves.

The application should build the user interface from those descriptions.

This minimizes GUI changes when new modules are added.

---

# Standard Module Layout

```text
module_name/

metadata.yaml

algorithm.py

validators.py

plots.py

exports.py
```

---

# Root Metadata Schema

```yaml
id:
name:
version:
category:
description:
author:
analysis_modes:
workflow:
parameters:
plots:
validation:
exports:
tooltips:
engineering_notes:
```

---

# Module Information

Required fields

```yaml
id: ieee_p370_modified_time_gate

name: IEEE P370 Modified Time Gate

version: 1.0

category: Frequency Domain

description: Continuous-time IEEE P370 error-box extraction.
```

---

# Analysis Modes

```yaml
analysis_modes:

- single_ended

- differential
```

---

# Parameters

Each parameter contains

```yaml
id:

label:

type:

required:

default:

tooltip:

validator:
```

Example

```yaml
parameters:

- id: fixture

label: Fixture Touchstone

type: touchstone

required: true

- id: reference

label: Reference

type: touchstone

required: false
```

---

# Workflow

```yaml
workflow:

- id: load

name: Load Touchstone

description: Read engineering datasets.

- id: rational_fit

name: Rational Fit

description: Generate continuous-time model.

- id: extract

name: Generate Error Boxes

description: Estimate fixture networks.
```

---

# Plot Definitions

```yaml
plots:

- id: s_parameters

title: S Parameters

tab: Frequency

- id: tdr

title: TDR

tab: Time
```

---

# Validation

```yaml
validation:

- passivity

- reciprocity

- causality
```

---

# Export Formats

```yaml
exports:

- s2p

- csv

- png
```

Future

```yaml
- pdf

- html
```

---

# Tooltips

```yaml
tooltips:

modified_time_gate:

Uses a continuous-time model to eliminate DFT windowing artefacts.
```

---

# Engineering Notes

```yaml
engineering_notes:

- Estimate propagation delay.

- Generate rational approximation.

- Construct continuous-time gate.

- Extract fixture error boxes.
```

---

# GUI Generation

The following shall be generated automatically from metadata

- Parameter pane

- Workflow panel

- Plot tabs

- Tooltips

- Engineering notes

- Export menu

---

# Validation Rules

Metadata should be validated before module loading.

Missing required fields should prevent module registration.

---

# Versioning

Every metadata file shall contain

```yaml
version:
```

Future schema changes should preserve backward compatibility whenever possible.

---

# Example

```yaml
id: ieee_p370_modified_time_gate

name: IEEE P370 Modified Time Gate

version: 1.0

category: Frequency Domain

analysis_modes:

- single_ended

- differential

parameters:

- id: fixture

type: touchstone

required: true

workflow:

- Load Touchstone

- Validate

- Rational Fit

- Continuous-Time Model

- Generate Error Boxes

plots:

- S Parameters

- Error

exports:

- s2p

- csv
```

---

# Guiding Principle

Metadata should completely describe an engineering module so that the GUI can
render workflows, parameters and documentation without requiring additional
application code.
