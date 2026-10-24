# SchoolOS AI — Scout agent setup

Scout is a backend Gemini-powered product guide. Its agent instructions define the product scope, verified workflows, language behaviour, conversation continuity, approved navigation actions and privacy boundaries. The model is not given browser-side secrets or arbitrary URL/code execution.

## Separate backend secrets

- `SCOUT_GEMINI_API_KEY`: Scout chat only.
- `SCOUT_GEMINI_MODEL`: optional Scout model; defaults independently to `gemini-2.5-flash`; the local startup checker can auto-select a model available to the Scout key.
- `GEMINI_API_KEY`: question-paper generation and existing backend AI workflows.
- `GEMINI_MODEL`: paper-generation model configuration.

Do not reuse one key as the other. Set both keys only in the backend environment (local root `.env` or Render backend environment). Never use `NEXT_PUBLIC_` for API keys.

## Check both credentials locally

From the repository root, run `START-SCHOOLOS.bat` to be prompted for missing keys and have both integrations tested automatically. To rerun the check manually, configure fresh keys in `.env` and run:

```powershell
python backend/scripts/check_gemini_keys.py
```

This sends a tiny independent request for each configured key, never prints secrets, and reports configuration/connectivity separately. If the configured model is unavailable, it tests models accessible to that key and saves a compatible model name to the corresponding `GEMINI_MODEL` or `SCOUT_GEMINI_MODEL` setting. It exits non-zero if either integration remains unverified. Do not put keys in command-line arguments or commit `.env`.

## Render configuration

Add `SCOUT_GEMINI_API_KEY`, `SCOUT_GEMINI_MODEL` (optional), `GEMINI_API_KEY`, and `GEMINI_MODEL` (optional) to the **backend** Render service. The frontend needs `NEXT_PUBLIC_API_BASE_URL` pointing to the deployed backend and `NEXT_PUBLIC_SCHOOLOS_CONTACT_EMAIL=schoolosai.education@gmail.com` for the existing contact mailto draft. The contact form opens the visitor's email app; it does not send a server-side message.

If a key has been pasted into a chat, issue, screenshot or source-control location, revoke/rotate it before using it again.
