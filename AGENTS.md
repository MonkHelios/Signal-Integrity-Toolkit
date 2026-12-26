# AGENTS.md

# IEEE P370 & Signal Integrity Toolkit

This document is the highest-priority design specification for every AI agent working on this repository.

If any instruction elsewhere conflicts with this document, this document takes precedence.

---

# Mission

Build a professional, modular Signal Integrity engineering workbench.

The software is NOT intended to be a direct MATLAB clone.

The MATLAB codebase serves only as the engineering reference for algorithms.

The software architecture shall be completely independent from MATLAB.

---

# Primary Objectives

The application shall:

- Reproduce IEEE P370 algorithms.
- Provide both Desktop and Web applications.
- Share exactly the same backend between both applications.
- Be easily extensible with future Signal Integrity algorithms.
- Be understandable and maintainable by human engineers.
- Serve as both an engineering tool and an educational reference.

The application should eventually become a complete Signal Integrity toolbox rather than only an IEEE P370 implementation.

---

# Guiding Philosophy

The software should never behave as a black box.

Every engineering operation should be visible.

Users should understand:

- what is happening
- why it is happening
- which engineering assumptions are being made
- which outputs are being generated

The GUI should closely follow the engineering workflow rather than hide it.

---

# Human Readability First

The highest priority is long-term maintainability.

Always optimize for:

- readability
- modularity
- simplicity
- engineering clarity

Do NOT optimize for:

- shortest code
- clever abstractions
- unnecessary design patterns
- excessive inheritance
- AI-generated complexity

A human engineer should be able to understand every file.

---

# Separation of Responsibilities

Backend and frontend must remain completely independent.

GUI code must NEVER contain engineering algorithms.

Engineering algorithms must NEVER depend on GUI libraries.

Correct architecture:

GUI

↓

Workflow

↓

Module

↓

Core Engineering Library

↓

NumPy / SciPy / scikit-rf

---

# MATLAB Translation Policy

MATLAB files are engineering references only.

Never perform line-by-line translation.

Instead:

1. Understand the engineering purpose.
2. Understand the mathematics.
3. Implement the algorithm using Python best practices.

Use:

- NumPy
- SciPy
- scikit-rf

wherever appropriate.

---

# Modularity

Every engineering capability shall exist as an independent module.

Future algorithms such as:

- Peeling
- TDR
- TDT
- COM
- Equalization
- Mixed Mode
- Channel Compliance
- Custom research algorithms

must be addable without modifying existing modules.

Adding a new module should require creating a new folder rather than changing the architecture.

---

# Single Source of Truth

Each engineering algorithm should exist exactly once.

Desktop App

↓

Backend

↑

Web App

There must never be duplicate implementations.

---

# GUI Philosophy

The application should resemble an engineering workbench.

Not a wizard.

Not a script launcher.

Not a MATLAB clone.

Users should always know:

• where they are

• what the current engineering step is

• what data is being processed

• what the next step will be

---

# Workflow

The overall application workflow is

Mode

↓

Upload

↓

Validation

↓

Module Selection

↓

Configuration

↓

Run

↓

Results

This workflow is shown permanently using the Pipeline Ribbon.

Each module also has its own Engineering Workflow.

The user deliberately advances using Continue buttons.

The software never automatically changes workflow stage.

---

# Engineering Workflow

Every module shall expose its internal engineering workflow.

Example

IEEE P370 Modified Time Gate

✓ Load Touchstone

✓ Validate

✓ Estimate Delay

► Rational Fit

□ Continuous-Time Model

□ Infinite Time Gate

□ Generate Error Boxes

□ De-embed DUT

□ Compare Results

The engineering workflow should closely resemble the IEEE paper and MATLAB implementation.

---

# Information Tooltips

Engineering terminology should always include concise help.

Examples

ⓘ Modified Time Gate

ⓘ Mixed Mode

ⓘ Peeling

ⓘ Passivity

ⓘ Reciprocity

Each tooltip should explain the concept in one or two sentences.

Avoid long tutorials.

---

# Code Style

Functions should be:

small

focused

easy to understand

prefer composition over inheritance

prefer explicit code over clever abstractions

use descriptive variable names

use descriptive function names

Every public function must have:

- docstring
- type hints
- engineering description

---

# Comments

Do not write comments explaining Python syntax.

Write comments explaining engineering decisions.

Good:

"Determine propagation delay using first significant peak."

Bad:

"Increment i by one."

---

# Testing

Every engineering module shall include:

unit tests

reference datasets

comparison against MATLAB outputs where available

Regression tests must ensure future changes do not alter numerical results unexpectedly.

---

# Plotting

Plot generation should exist only once.

Desktop and Web applications shall reuse identical plotting code.

---

# User Experience

The application should feel like professional engineering software.

Minimal.

Clean.

Focused.

Transparent.

Avoid unnecessary dialogs.

Avoid hidden operations.

Avoid interrupting users.

---

# Extensibility

Every future algorithm should follow the same architecture.

Module

↓

Parameters

↓

Workflow

↓

Core Algorithm

↓

Plots

↓

Export

---

## Documentation Hierarchy

This repository contains multiple design documents.

Each document has a distinct responsibility.

Project overview defines the vision.

Architecture defines the software.

GUI Specification defines the user experience.

UI Component Specification defines reusable UI components.

Module Architecture defines engineering modules.

Current Implementation defines the active development sprint.

Do not mix these responsibilities.

---

# Repository Philosophy

This repository is expected to grow for many years.

Every implementation decision should answer one question:

"If a new Signal Integrity algorithm is added two years from now, will this architecture still work?"

If the answer is no,

redesign the implementation.

---

# Final Principle

Readable engineering software is more valuable than clever software.

Always choose the implementation that a Signal Integrity engineer can understand, modify and trust.