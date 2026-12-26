# 00_PROJECT_OVERVIEW.md

# IEEE P370 & Signal Integrity Toolkit

**Version:** 1.0  
**Status:** Project Definition Document  
**Document Type:** Software Requirements & Project Overview

---

# 1. Project Vision

## Purpose

The purpose of this project is to develop a professional-grade Signal Integrity (SI) engineering toolkit capable of reproducing and extending the IEEE P370 de-embedding methodology while serving as a modular platform for future Signal Integrity analysis algorithms.

Unlike a direct MATLAB clone or script converter, this project aims to become a complete engineering workbench that is:

- Modular
- Extensible
- Educational
- Transparent
- Production quality

The MATLAB implementation shall be treated as an engineering reference rather than a software template.

---

# 2. Long-Term Vision

The long-term objective is to create an open and extensible Signal Integrity platform that supports the complete engineering workflow involved in high-speed channel analysis.

Initially, the project will focus on IEEE P370.

Over time it should evolve into a comprehensive Signal Integrity suite supporting topics including:

- IEEE P370
- De-embedding
- Error Box Extraction
- Time Gating
- TDR
- TDT
- Impedance Profile
- Peeling Algorithms
- Mixed Mode Conversion
- S-Parameter Analysis
- Channel Compliance
- COM Analysis
- Equalization
- Eye Diagram Analysis
- Reflection Analysis
- Signal Integrity Utilities

The software architecture should never assume IEEE P370 is the only capability.

---

# 3. Project Goals

The project has five primary goals.

## Goal 1

Accurately reproduce IEEE P370 algorithms in Python.

The Python implementation should produce numerical results comparable to the MATLAB implementation whenever possible.

---

## Goal 2

Provide a clean engineering interface.

The software should expose the engineering methodology rather than hiding it behind a black-box interface.

Users should understand:

- what the software is doing
- why it is doing it
- where they are in the engineering workflow

---

## Goal 3

Maintain a shared backend.

Desktop and Web applications must use exactly the same engineering libraries.

There must never be duplicate implementations of algorithms.

---

## Goal 4

Support long-term extensibility.

Future engineering algorithms should be added by creating new modules rather than modifying existing code.

---

## Goal 5

Prioritize maintainability.

The code should remain understandable by Signal Integrity engineers for many years.

Human readability is more important than code compactness.

---

# 4. Target Users

The intended audience includes:

- Signal Integrity Engineers
- PCB Design Engineers
- High-Speed Digital Designers
- RF Engineers
- Hardware Validation Engineers
- Research Engineers
- Graduate Students
- University Laboratories
- Engineering Consultants

The software should not assume programming expertise.

Users should primarily think in engineering terms rather than software concepts.

---

# 5. Design Philosophy

The software shall follow several guiding principles.

## Engineering First

Engineering accuracy always takes priority over user interface features.

---

## Transparency

The application should never hide engineering operations.

Intermediate results should be visible whenever practical.

---

## Educational

The application should help engineers understand the algorithms being used.

It should function both as an engineering tool and as a learning platform.

---

## Modular

Every engineering capability should exist as an independent module.

Modules should not depend heavily on one another.

---

## Maintainable

Every implementation should be understandable by a human engineer.

The software should remain maintainable even without AI assistance.

---

# 6. Supported Platforms

The project shall provide two user interfaces.

## Desktop Application

Framework:

- PySide6 (Qt)

Target Platforms:

- Windows
- Linux
- macOS (future)

---

## Web Application

Framework:

- Streamlit

The web application shall reuse exactly the same backend libraries as the desktop application.

---

# 7. Technology Stack

## Programming Language

Python 3.12+

---

## Scientific Libraries

- NumPy
- SciPy
- scikit-rf

---

## Plotting

Primary:

- Plotly

Optional:

- Matplotlib

---

## Desktop GUI

PySide6

---

## Web GUI

Streamlit

---

## Testing

pytest

---

## Documentation

Markdown

---

# 8. Repository Philosophy

The repository should resemble an engineering software project rather than a collection of scripts.

Every folder should have a clearly defined responsibility.

Algorithms should exist only once.

GUI code should remain lightweight.

Engineering calculations belong only in the backend.

---

# 9. High-Level Architecture

The project consists of five major layers.

```

Desktop GUI

↓

Web GUI

↓

Engineering Modules

↓

Core Engineering Library

↓

Scientific Python Libraries

```

The user interfaces should never implement engineering calculations directly.

---

# 10. User Workflow

Every analysis should follow the same high-level workflow.

```

Analysis Mode

↓

Upload Files

↓

Validation

↓

Select Module

↓

Configure

↓

Run

↓

Review Results

↓

Export

```

The user explicitly advances between stages.

The application should never automatically progress.

---

# 11. Engineering Workflow

Every engineering module shall expose its internal workflow.

Example:

IEEE P370 Modified Time Gate

```

Load Data

↓

Validate

↓

Estimate Delay

↓

Rational Fit

↓

Continuous-Time Model

↓

Apply Infinite Gate

↓

Generate Error Boxes

↓

De-embed DUT

↓

Compare Results

```

This workflow should remain visible throughout execution.

---

# 12. First-Time User Experience

The application should be immediately usable without requiring documentation.

First-time users should receive lightweight guidance directly within the workspace.

Guidance should disappear automatically after the first successful project.

The application should avoid intrusive tutorials.

---

# 13. Information Tooltips

Engineering terminology should include concise contextual explanations.

Examples:

- Modified Time Gate
- Mixed Mode
- Peeling
- Reciprocity
- Passivity
- Causality

Each tooltip should explain the concept in one or two sentences.

The purpose is to refresh engineering knowledge rather than teach complete theory.

---

# 14. Long-Term Module Categories

The project is expected to expand considerably.

Modules will generally belong to one of the following categories.

## Frequency Domain

Examples:

- S-Parameter Viewer
- Overlay S-Parameters
- Mixed Mode Conversion
- IEEE P370
- Return Loss
- Insertion Loss
- COM
- Channel Compliance

---

## Time Domain

Examples:

- TDR
- TDT
- Time Gating
- Impedance Profile
- Reflection Analysis
- Peeling Algorithms

---

## Validation

Examples:

- Passivity
- Reciprocity
- Causality
- Frequency Grid Validation

---

## Utilities

Examples:

- Port Renumbering
- Renormalization
- Interpolation
- File Conversion

---

# 15. Modularity Requirements

Every engineering capability should be implemented as an independent module.

A module should encapsulate:

- Parameters
- Workflow
- Engineering logic
- Plot generation
- Export capability
- Documentation

Adding a new engineering capability should require creating a new module rather than modifying existing ones.

---

# 16. Scope of Initial Development

The initial project focuses on reproducing the IEEE P370 de-embedding methodology.

The first production-quality implementation will target the improved de-embedding algorithm based on continuous-time gating described in the MATLAB reference implementation.

Subsequent modules will build upon the same architecture.

---

# 17. Non-Goals

The project is not intended to:

- Clone MATLAB.
- Replicate MATLAB's user interface.
- Translate MATLAB code line-by-line.
- Become dependent on proprietary MATLAB functionality.
- Prioritize software novelty over engineering correctness.

---

# 18. Success Criteria

The project will be considered successful if it satisfies the following criteria.

## Engineering

- Numerical agreement with MATLAB reference implementations.
- Stable engineering algorithms.
- Reproducible results.

---

## Software

- Shared backend.
- Modular architecture.
- Clean user interface.
- Comprehensive testing.

---

## User Experience

- Engineers understand where they are in the workflow.
- Engineering terminology is clearly explained.
- Intermediate results remain accessible.
- Users never feel that the software behaves like a black box.

---

Repository Documentation

Refer to the documentation set for detailed implementation guidance.

This document intentionally avoids implementation details.

---

# 19. Future Growth

The architecture should remain valid as the project expands into a complete Signal Integrity engineering platform.

Future additions should not require redesigning the application architecture.

The software should scale naturally from a small IEEE P370 toolkit into a comprehensive engineering workbench.

---

# 20. Guiding Principle

Every architectural decision should answer the following question:

> **"Will this design still make sense if twenty additional Signal Integrity algorithms are added over the next five years?"**

If the answer is **no**, the design should be reconsidered.

The project values long-term maintainability, engineering transparency, and modularity over short-term implementation speed.