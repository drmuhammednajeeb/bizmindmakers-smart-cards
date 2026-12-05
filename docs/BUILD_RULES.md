# Build and Verification Rules

1. Work only on `rebuild/clean-foundation` until a reviewed pull request is explicitly approved.
2. Never force-push, delete branches, or rewrite history as part of routine development.
3. Never copy prototype code into the rebuild without reviewing its security, dependencies, and tests.
4. Every feature must include tests for its normal behavior and relevant failure/authorization paths.
5. CI is the source of truth for runtime checks. File creation is not proof of a working application.
6. Pin dependency versions and review security advisories before release.
7. Keep secrets, local environment files, customer records, and real personal data out of Git.
8. Use migrations for every schema change; review generated migrations before committing.
9. Public APIs must use explicit serializers and must never expose model objects wholesale.
10. Do not deploy to Vercel until all release gates in the README are checked and approved.
