# 05_DEVELOPMENT_RULES.md

# Development Rules

Version: 1.0

## Purpose

These rules ensure every contribution remains modular, readable and suitable for long-term engineering software.

---

# General Principles

- Engineering correctness before optimization.
- Readability before cleverness.
- Reuse before duplication.
- Metadata before hard-coded UI.
- One responsibility per file.

---

# Repository Rules

- Never place engineering calculations in GUI code.
- Never import GUI libraries into backend modules.
- Shared functionality belongs in `core/`.
- Module-specific functionality belongs in `modules/`.

---

# Coding Standards

- Python 3.12+
- Type hints on public APIs.
- Docstrings for public classes/functions.
- Descriptive names.
- Small focused functions.

---

# Module Rules

Each module must contain:

- metadata.yaml
- algorithm.py
- validators.py (optional)
- plots.py (optional)
- exports.py (optional)
- tests/

---

# Metadata Rules

GUI-visible content shall originate from metadata whenever practical:

- Parameters
- Workflow
- Tooltips
- Engineering notes
- Plot definitions

Avoid hard-coded UI.

---

# Testing Rules

Every new feature should include:

- Unit tests
- Numerical validation
- Regression tests where appropriate

When a MATLAB reference exists, compare outputs against it.

---

# Documentation Rules

Every module shall document:

- Engineering purpose
- Inputs
- Outputs
- Assumptions
- Limitations

---

# Error Handling

Errors should explain:

- What failed
- Why
- Suggested corrective action

Unexpected exceptions should be logged.

---

# Version Control

Keep commits focused.

Suggested commit types:

- feat
- fix
- docs
- refactor
- test
- chore

---

# Review Checklist

Before merging:

- No duplicated logic
- No GUI code in backend
- Tests pass
- Documentation updated
- Metadata validated

---

# Performance

Do not optimize prematurely.

Prioritize:

1. Correctness
2. Maintainability
3. Performance

---

# Future Compatibility

Design changes should preserve backward compatibility where practical.

Prefer extending metadata over changing APIs.

---

# Guiding Principle

Every contribution should make the project easier to understand, easier to extend, and easier to trust.
