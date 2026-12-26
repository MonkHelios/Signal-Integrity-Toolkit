# 08_MATLAB_TRANSLATION_GUIDELINES.md

# MATLAB Translation Guidelines

Version: 1.0

## Purpose

Define the process for translating MATLAB IEEE P370 implementations into clean,
modular, idiomatic Python while preserving engineering correctness.

---

# Core Principle

MATLAB is the engineering reference, not the software architecture.

Do not perform line-by-line translation.

Reconstruct the mathematics using Python best practices.

---

# Current Scope

Primary source directory:

`IEEEP370-Matlab-Example/`

Primary reference file:

`IEEEP370Example.mlx`

Current implementation target:

**Improved Algorithm for Extracting Error Boxes**

This scope applies only to the IEEE P370 De-Embedding module.

Ignore unrelated examples unless a dependency requires them.

---

# Phase 0 (Mandatory)

Before writing Python:

1. Scan the entire `IEEEP370-Matlab-Example` directory.
2. Parse `IEEEP370Example.mlx`.
3. Locate every function called by the "Improved Algorithm for Extracting Error Boxes" section.
4. Recursively resolve helper-function dependencies.
5. Produce an Algorithm Dependency Report.
6. Wait for approval before implementation.

No implementation during Phase 0.

---

# Dependency Report

The report shall contain:

- Function name
- Source file
- Purpose
- Inputs
- Outputs
- Dependencies
- Python destination module

---

# Translation Rules

Prefer:

- NumPy
- SciPy
- scikit-rf

Avoid MATLAB-style programming patterns.

Do not preserve MATLAB variable names unless they improve engineering clarity.

---

# Architecture Rules

Engineering algorithms belong only inside:

`modules/<module>/algorithm.py`

Reusable functionality belongs in:

`core/`

Never mix GUI logic with engineering code.

---

# Numerical Behaviour

Preserve:

- Units
- Sign conventions
- Frequency ordering
- Complex arithmetic
- Numerical stability

Document intentional deviations.

---

# Validation

Every translated algorithm shall be compared against MATLAB using identical
datasets.

Record:

- Numerical tolerance
- Known differences
- Root cause of differences

---

# Documentation

Each translated function should include:

- Engineering objective
- Mathematical summary
- Inputs
- Outputs
- Assumptions
- References

---

# Current Priority

Implement only the improved continuous-time error-box extraction used by:

IEEEP3702xThru_ModifiedTimeGate

Future IEEE P370 algorithms should follow the same workflow.

---

# Non-Goals

Do not translate the entire MATLAB repository.

Do not copy MATLAB architecture.

Do not replicate MATLAB UI.

---

# Guiding Principle

Translate engineering intent, not MATLAB syntax.
