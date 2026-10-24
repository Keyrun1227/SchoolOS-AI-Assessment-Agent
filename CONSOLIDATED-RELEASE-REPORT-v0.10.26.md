# SchoolOS AI — Consolidated Release v0.10.26

## Baseline and merge approach

This package uses the supplied first hosted GitHub repository ZIP as the structural baseline and carries forward the later v0.10.25 application source and release changes. Original-only `frontend/.env.local.example` has been retained. Historical implementation/release reports are preserved rather than overwritten. No Git history is included in a ZIP archive; use the existing Git clone/repository when committing this release.

## Checks run in this environment

- Backend automated tests: **78 passed** (`python -m pytest backend/tests -q`).
- Frontend source acceptance tests: **5 scripts passed** (`frontend/tests/*.test.cjs`).
- Basic credential-pattern scan: no obvious Google API key, OpenAI-style key, or PEM private-key patterns found in text files checked. This is not a complete secret audit.
- Frontend production build: **NOT VERIFIED**. `npm ci` timed out in this environment before dependencies were installed, so `npm run build` and full TypeScript typecheck could not be completed.
- Browser end-to-end verification: **NOT RUN**.
- Live Gemini calls: **NOT VERIFIED**; requires the owner's API keys and runtime configuration.

## Deployment caution

This package is not certified production-ready. Do not use real student data or expose it publicly until the frontend production build, browser workflows, authentication/account provisioning, CORS, and durable database persistence have been tested. The bundled SQLite database and an ephemeral host filesystem are not a substitute for verified persistent production storage.

## Next local verification

From `frontend/`, run `npm ci`, `npm run typecheck`, `npm run build`, then run the frontend test scripts. From the repository root, run `python -m pytest backend/tests -q`. Then manually verify login/roles, Scout, paper generation, saved papers, marks, games, robot greeting, and mobile layout against a test database before deployment.
