# Phase 25 — Dependency Vulnerability Monitoring

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47494491312.

## Changes
- CI installs `pip-audit` as a CI-only tool and audits the resolved Python requirements.
- Added Dependabot weekly update checks for Python dependencies and GitHub Actions.
- Updated the workflow to current major versions of Checkout and Setup Python actions to avoid the deprecated Node 20 action runtime.
- Dependency audit failures will fail CI and must be reviewed before merging.
- The first audit identified five advisories affecting Django REST Framework 3.16.1 (PYSEC-2026-3827, PYSEC-2026-3828, CVE-2026-114138, CVE-2026-114136, CVE-2026-114137). The compatible requirement was raised to `djangorestframework>=3.18.2,<3.19`, the reported fixed version for all five advisories.

## Verification
The first audit run **47494332666** found five Django REST Framework 3.16.1 advisories. The dependency was upgraded to **3.18.2**. GitHub Actions run **47494491312** then passed `pip-audit -r requirements.txt` with **No known vulnerabilities found**, passed Django production checks, and passed all **106 tests** (`Ran 106 tests`, `OK`). The original audit failure is retained in Actions history as evidence that the scanner caught the vulnerable release. A clean audit covers the resolved package set in CI only; it is not a substitute for application security review or a production vulnerability assessment.
