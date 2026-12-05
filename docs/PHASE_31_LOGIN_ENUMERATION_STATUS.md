# Phase 31 — Login Account-Enumeration Protection

**Branch:** `rebuild/clean-foundation`  
**Status:** Verified by GitHub Actions run 47514168197 on PostgreSQL 16; CodeQL run 47514168131 also passed.

## Security change
- Unverified accounts now receive the same HTTP status and error text as unknown accounts or incorrect passwords.
- The login endpoint no longer confirms that an email address has a registered but unverified account.
- The dashboard already provides a separate resend-verification workflow, so legitimate users retain a recovery path.

## Tests
- Compares the unverified-account response with the unknown-account response.
- Confirms both return the same generic message and HTTP 400.

## Verification
All **137 tests passed** (`Ran 137 tests`, `OK`). Application-code coverage remains **95%** (1,321 statements; 61 missed), above the enforced 90% minimum. The generic login response is verified against an unknown email.
