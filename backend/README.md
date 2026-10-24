See the repository root README. Start from this directory with `uvicorn app.main:app --reload --port 8000` after installing requirements.

## Authentication hardening work (in progress)

Protected `/api/*` routes now require a signed bearer token. Configure `SCHOOL_OS_AUTH_SECRET` with at least 32 random bytes and `SCHOOL_OS_BOOTSTRAP_SECRET` with a separate one-time bootstrap secret. Create accounts through `POST /api/auth/bootstrap`, then log in through `POST /api/auth/login`; revoke a session through `POST /api/auth/logout`. Passwords are stored as scrypt hashes and sessions are revocable and expire. The bootstrap endpoint must be disabled at the deployment edge after account provisioning by removing `SCHOOL_OS_BOOTSTRAP_SECRET`.

Example PowerShell secret setup (for local testing only):

```powershell
$env:SCHOOL_OS_AUTH_SECRET = [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(48))
$env:SCHOOL_OS_BOOTSTRAP_SECRET = [Convert]::ToBase64String([Security.Cryptography.RandomNumberGenerator]::GetBytes(32))
```

Authentication integration is still in progress: the existing UI preview is not a login experience, and the legacy API tests need to be migrated to authenticated clients before the full regression suite can pass. Do not use real student data or expose this build publicly.
