# Interim 0.4.3 patch notes

## Fixes
- Authentication success now applies the authenticated account role to the original demo UI using its `setRole()` function. Previously the role selector was hidden and only its value was set, so the demo's in-memory role remained `principal` and every account saw the principal workspace.
- Startup restores the saved account role after validating `/api/auth/me`.
- A failed login/session validation clears a stale browser token before presenting the sign-in panel.

## Scope and remaining verification
- Original demo HTML and packaged SQLite data are retained.
- This patch addresses role selection and stale-token handling in the frontend bridge. It does not certify full end-to-end acceptance. After launching, verify each role and the Principal > Teachers view in the browser. If the API still reports `Authentication required`, inspect the failed request's URL/status and backend terminal; this patch cannot correct a backend secret/database path mismatch on the user's machine.
