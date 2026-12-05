# Phase 26 — Invitation Lifecycle and Authorization Tests

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47511718410 on PostgreSQL 16; CodeQL run 47511718423 also passed.

## Tests added
- Duplicate active invitations return HTTP 409 without sending a second email.
- SMTP failure removes the un-delivered invitation and returns HTTP 503.
- Administrators cannot revoke another administrator's invitation.
- Invalid invitation tokens are rejected.
- An already-active member cannot consume an invitation to change their role.
- A previously inactive membership is safely reactivated with the role carried by the accepted invitation.

## Quality objective
Exercise invitation failure paths, role boundaries, and membership reactivation. No production behavior or schema is changed in this phase.

## Verification
All **125 tests passed** (`Ran 125 tests`, `OK`). Application-code coverage increased from **94% to 95%** (1,260 statements; 62 missed), remaining above the enforced 90% minimum. No production code or database schema was changed in this phase.
