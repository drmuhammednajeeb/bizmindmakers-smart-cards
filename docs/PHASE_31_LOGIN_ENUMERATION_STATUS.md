# Phase 31 — Login Account-Enumeration Protection

**Branch:** `rebuild/clean-foundation`  
**Status:** Generic login failure response and regression test committed; PostgreSQL CI verification pending.

## Security change
- Unverified accounts now receive the same HTTP status and error text as unknown accounts or incorrect passwords.
- The login endpoint no longer confirms that an email address has a registered but unverified account.
- The dashboard already provides a separate resend-verification workflow, so legitimate users retain a recovery path.

## Tests
- Compares the unverified-account response with the unknown-account response.
- Confirms both return the same generic message and HTTP 400.

## Verification
CI result and coverage delta are pending.
