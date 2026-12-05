# Phase 24 — Automated Test Coverage Baseline

**Branch:** `rebuild/clean-foundation`  
**Status:** Coverage measurement added to CI; baseline report pending.

## Changes
- Added the `coverage` test tool to the CI environment only; it is not a runtime dependency.
- CI runs the complete Django test suite under coverage for the `apps` and `config` packages.
- Migration files are excluded from the measurement.
- CI prints a per-file and total coverage report to establish a factual baseline before selecting a minimum coverage gate.

## Rationale
A coverage percentage should not be guessed. The baseline will identify modules that need focused tests; a minimum threshold can be introduced only after the current measurement and remediation plan are reviewed.

## Verification
PostgreSQL 16 CI result and coverage baseline are pending.
