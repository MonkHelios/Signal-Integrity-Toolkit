# 07_TESTING_AND_VALIDATION.md

# Testing and Validation Specification

Version: 1.0

## Purpose

Define the testing strategy for every engineering module and ensure numerical correctness against trusted references.

---

# Objectives

- Verify engineering correctness
- Prevent regressions
- Compare against MATLAB when applicable
- Ensure repeatable results

---

# Test Pyramid

1. Unit Tests
2. Integration Tests
3. Regression Tests
4. MATLAB Comparison Tests
5. User Acceptance Tests

---

# Unit Tests

Validate individual functions.

Examples:
- Touchstone parser
- Frequency interpolation
- Vector fitting helpers
- Time gate calculations

---

# Integration Tests

Validate complete module workflows.

Examples:
- Load → Validate → Execute → Export

---

# MATLAB Comparison

Where MATLAB references exist:

- Compare outputs numerically
- Record tolerances
- Document known differences

Primary reference:

IEEEP370-Matlab-Example/
IEEEP370Example.mlx

Focus initially on:
Improved Algorithm for Extracting Error Boxes

---

# Golden Datasets

Maintain version-controlled reference datasets.

Include:
- Fixture
- Fixture-DUT-Fixture
- Expected outputs

Never overwrite golden datasets without review.

---

# Numerical Tolerances

Define per algorithm.

Record:
- Absolute tolerance
- Relative tolerance
- Frequency range

---

# Validation Checks

Common checks:

- Frequency grid
- Port count
- Passivity
- Reciprocity
- Causality

Modules may add additional engineering validation.

---

# Regression Testing

Every bug fix should include a regression test.

Regression suite shall run before releases.

---

# Performance Testing

Measure:
- Execution time
- Memory usage
- Scalability

Performance must never compromise correctness.

---

# Continuous Integration

CI should run:

- Formatting
- Static analysis
- Unit tests
- Regression tests

---

# Test Reports

Record:

- Module
- Dataset
- Result
- MATLAB comparison
- Pass/Fail

---

# Acceptance Criteria

A module is complete when:

- Tests pass
- Documentation updated
- MATLAB comparison complete (if applicable)
- Engineering review completed

---

# Guiding Principle

Trust engineering results only after they have been independently validated against reference data and automated tests.
