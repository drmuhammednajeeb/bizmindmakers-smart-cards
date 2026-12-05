# Phase 26 — Invitation Lifecycle and Authorization Tests

**Branch:** `rebuild/clean-foundation`  
**Status:** Invitation lifecycle security tests committed; PostgreSQL CI and coverage delta pending.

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
CI result and updated coverage are pending.
