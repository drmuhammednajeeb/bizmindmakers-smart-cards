# Phase 12 — Organization Member Invitations

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47490459636.

## Implemented
- Owner and Admin can invite organization members by email as ADMIN, EDITOR, or VIEWER; only OWNER may invite another ADMIN.
- Invitation tokens are cryptographically random and only SHA-256 hashes are stored in the database.
- Invitation links return to the same-origin dashboard flow and expire after seven days.
- Acceptance requires an authenticated, email-verified account matching the invited email.
- Acceptance creates a membership or reactivates an existing inactive membership.
- Owners/Admins can list pending invitations and revoke them; Admins cannot revoke another Admin invitation.
- Expired invitations are not accepted; expired pending rows are marked revoked before replacement.
- Invitation creation, acceptance, and revocation are written to the organization audit log.
- No membership is created merely by opening an invitation URL.

## API routes
- `POST /api/v1/organizations/{organization_id}/invitations/`
- `GET /api/v1/organizations/{organization_id}/invitations/`
- `DELETE /api/v1/organizations/{organization_id}/invitations/{invitation_id}/`
- `POST /api/v1/organizations/invitations/accept/`

## Verification
GitHub Actions run **47490459636** passed on commit `59b0d104a3903bf9f6cc8eb89923bffebc3b222a` using PostgreSQL 16. All **86 tests** passed (`Ran 86 tests`, `OK`), including token hashing, role restrictions, email match and verification, expiry, duplicate active membership, listing, revocation, and acceptance.
