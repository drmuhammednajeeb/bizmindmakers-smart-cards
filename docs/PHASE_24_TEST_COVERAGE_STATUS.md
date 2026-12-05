# Phase 24 — Automated Test Coverage Baseline

**Branch:** `rebuild/clean-foundation`  
**Status:** Completed and verified by GitHub Actions run 47511011998 on PostgreSQL 16.

## Changes
- Added the `coverage` test tool to the CI environment only; it is not a runtime dependency.
- CI runs the complete Django test suite under coverage for the `apps` and `config` packages.
- Migration files, test modules, and ASGI/WSGI process entrypoints are excluded from the measurement so the result reflects application code rather than test code or trivial startup wrappers.
- CI prints a per-file and total coverage report and fails if total application-code coverage drops below 90%.

## Rationale
A coverage percentage should not be guessed. The baseline will identify modules that need focused tests; a minimum threshold can be introduced only after the current measurement and remediation plan are reviewed.

## Verification
The first measurement included test modules in the denominator and was therefore not a valid application-coverage baseline. The CI command was corrected to exclude test modules and non-behavioral ASGI/WSGI entrypoints. The corrected run executed all **113 tests successfully** and measured **92% application-code coverage** (1,260 statements; 96 missed). Coverage excludes migrations, test modules, and ASGI/WSGI process entrypoints. CI now enforces a **90% minimum total coverage gate**. The lowest-coverage application module is `apps/cards/views.py` at 86%; it is a priority for additional targeted tests.
