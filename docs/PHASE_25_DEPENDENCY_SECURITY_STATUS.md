# Phase 25 — Dependency Vulnerability Monitoring

**Branch:** `rebuild/clean-foundation`  
**Status:** Vulnerability findings addressed; final CI verification pending.

## Changes
- CI installs `pip-audit` as a CI-only tool and audits the resolved Python requirements.
- Added Dependabot weekly update checks for Python dependencies and GitHub Actions.
- Updated the workflow to current major versions of Checkout and Setup Python actions to avoid the deprecated Node 20 action runtime.
- Dependency audit failures will fail CI and must be reviewed before merging.
- The first audit identified five advisories affecting Django REST Framework 3.16.1 (PYSEC-2026-3827, PYSEC-2026-3828, CVE-2026-114138, CVE-2026-114136, CVE-2026-114137). The compatible requirement was raised to `djangorestframework>=3.18.2,<3.19`, the reported fixed version for all five advisories.

## Verification
A clean audit of the updated dependency set is required in the next CI run. The original audit failure is retained in Actions history as evidence that the scanner caught the vulnerable DRF release. A clean audit covers the resolved package set in CI only; it is not a substitute for application security review or a production vulnerability assessment.
