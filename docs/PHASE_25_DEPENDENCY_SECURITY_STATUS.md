# Phase 25 — Dependency Vulnerability Monitoring

**Branch:** `rebuild/clean-foundation`  
**Status:** Dependency audit and Dependabot configuration committed; CI verification pending.

## Changes
- CI installs `pip-audit` as a CI-only tool and audits the resolved Python requirements.
- Added Dependabot weekly update checks for Python dependencies and GitHub Actions.
- Updated the workflow to current major versions of Checkout and Setup Python actions to avoid the deprecated Node 20 action runtime.
- Dependency audit failures will fail CI and must be reviewed before merging.

## Verification
CI result is pending. A clean audit covers the resolved package set in CI only; it is not a substitute for application security review or a production vulnerability assessment.
