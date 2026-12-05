# Phase 16 — Customer Dashboard Member Management

**Branch:** `rebuild/clean-foundation`  
**Status:** Dashboard integration and tests committed; PostgreSQL CI verification pending.

## Changes
- Added an active-member directory to the customer dashboard for Owners and Admins.
- Owners can change roles across the supported membership hierarchy, subject to the API's last-owner protection.
- Admins can manage Editor and Viewer memberships only; they cannot manage Owners or Admins.
- The current user's own membership controls are hidden to prevent self-demotion/removal.
- Member removal uses the existing soft-deactivation API; membership history is preserved.
- All mutations continue to be enforced server-side by the existing organization-scoped API.
- Added dashboard rendering assertions for the member-management panel.

## Verification
The API already has role-hierarchy, cross-tenant, self-protection, and last-owner tests. Dashboard integration is checked by the backend test suite; CI result is pending.
