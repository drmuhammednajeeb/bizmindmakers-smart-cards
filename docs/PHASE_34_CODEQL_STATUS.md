# Phase 34 — CodeQL Static Application Security Testing

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by CodeQL run 47497119338 and Backend CI run 47497119334.

## Changes
- Added GitHub CodeQL analysis for Python.
- Runs on pushes to `main` and `rebuild/clean-foundation`, and weekly on schedule.
- Uses the `security-extended` and `security-and-quality` query suites.
- Grants only read access to repository contents/actions and write access to security events.
- This complements, rather than replaces, Django tests, dependency auditing, and manual security review.

## Verification
CodeQL run **47497119338** completed successfully and uploaded SARIF results. It scanned **54/54 Python files** and **2/2 GitHub Actions workflow files**. Backend CI run **47497119334** also passed on commit `0b81c40e11b1a25b1ce38ef928614ffa75346c90` using PostgreSQL 16; all **113 tests** passed and dependency auditing was clean.

The alert list itself still needs human triage in GitHub **Security → Code scanning**. This report does not claim that zero findings were produced.
