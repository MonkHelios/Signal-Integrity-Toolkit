# 02_GUI_SPECIFICATION.md

# Graphical User Interface Specification

**Version:** 2.0  
**Status:** Design Specification

## Purpose

This document specifies the complete user experience for both the Desktop (PySide6) and Web (Streamlit) applications.

This document defines **what the user experiences**, not how it is implemented. Software architecture and reusable UI component implementation are specified elsewhere.

## Design Principles

- Engineering-first interface.
- Never behave like a black box.
- Guide, never force.
- Consistent Desktop and Web experience.
- Deliberate workflow progression using Continue buttons.
- Minimal but information-rich interface.

## Permanent Layout

```text
+==================================================================================================+
| IEEE P370 & Signal Integrity Toolkit                     Project ▼  Help  Settings               |
+==================================================================================================+

Pipeline Ribbon
Mode ─ Upload ─ Validation ─ Module ─ Configure ─ Run ─ Results

+--------------------------+---------------------------------------------+---------------------------+
| PARAMETERS               | MAIN WORKSPACE                              | ENGINEERING WORKFLOW      |
|                          |                                             |                           |
| Dynamic controls         | Plots, tables, logs, notes                  | Algorithm progress        |
+--------------------------+---------------------------------------------+---------------------------+
```

## Pipeline Ribbon

Always visible.

Stages:

1. Mode
2. Upload
3. Validation
4. Module
5. Configure
6. Run
7. Results

States:

- ✓ Completed
- ● Current
- ○ Pending

Users may revisit completed stages.

The application shall **never** automatically advance.

## Parameters Pane

Always the left pane.

Shows only parameters relevant to the current workflow stage.

### Stage 1

Analysis Mode

- Single Ended
- Differential

Then:

**▶ Continue**

### Stage 2

Touchstone Files

- Fixture
- Fixture-DUT-Fixture
- Reference *(Optional)*

Then:

**▶ Continue**

Reference shall remain optional unless required by a future module.

### Configure

Only module-specific parameters are shown.

No global engineering parameters should appear here.

## Main Workspace

Primary engineering display.

Possible content:

- S-parameters
- TDR
- TDT
- Smith Chart
- Error plots
- Comparison plots
- Tables
- Logs
- Engineering Notes

Use tabs instead of floating windows.

## Engineering Workflow Panel

Always visible.

Shows algorithm progress.

Example:

- ✓ Load Touchstone
- ✓ Validate
- ► Rational Fit
- □ Continuous-Time Model
- □ Generate Error Boxes
- □ De-embed DUT

This workflow should closely mirror the IEEE paper and MATLAB reference implementation.

## Continue Buttons

Every workflow stage ends with an explicit Continue or Execute button.

Never automatically proceed.

## Module Selection

Organize by engineering discipline.

Frequency Domain

- View S-Parameters
- Overlay S-Parameters
- IEEE P370 Self De-Embedding
- IEEE P370 Modified Time Gate

Time Domain

- TDR
- TDT
- Peeling
- Reflection Analysis

## Tooltips

Every engineering term may have an ⓘ button.

Tooltip length:

1–2 sentences.

Purpose:

Refresh engineering understanding, not provide tutorials.

## First-Time Guidance

Display a lightweight "Getting Started" card only until the first successful project.

No modal dialogs.

## Engineering Notes

Workspace shall display context-sensitive engineering notes explaining:

- current step
- engineering objective
- outputs
- reference algorithm

## Plot Navigation

Tabs:

- Frequency
- Time
- Smith
- Tables
- Logs

## Plot Toolbar

Consistent tools:

- Zoom
- Pan
- Crosshair
- Measure
- Export PNG
- Export CSV
- Reset View

## Validation View

Display explicit validation results.

Example:

- ✓ Passivity
- ✓ Reciprocity
- ✓ Causality

Warnings must never be hidden.

## Long Running Operations

Progress must display engineering stages instead of a generic percentage.

## Theme

Professional engineering appearance.

- Light theme by default.
- High contrast.
- Minimal accent colours.
- Consistent typography.

## Desktop/Web Consistency

Desktop and Streamlit should present nearly identical workflows.

## Accessibility

Support:

- Keyboard navigation
- High DPI
- Window resizing
- Scalable fonts

## Future Expansion

The GUI shall remain valid as additional Signal Integrity modules are added.

No redesign should be required.

## Non-Goals

The GUI shall not imitate MATLAB, ADS, HFSS or Cadence.

It shall establish its own engineering-first identity.

## Guiding Principle

At every moment the GUI should answer:

1. Where am I in the application?
2. Where am I in the engineering algorithm?
3. What happens next?

Implementation details for reusable UI components are intentionally excluded from this document and belong in `03_UI_COMPONENT_SPECIFICATION.md`.
