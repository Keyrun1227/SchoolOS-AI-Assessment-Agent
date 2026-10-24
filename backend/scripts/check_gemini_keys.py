"""Check both independent Gemini keys against their explicitly configured models.

Run from the project root: python backend/scripts/check_gemini_keys.py
Keys are read from the root .env (preferred for this checker) or process environment.
The checker never prints credentials or raw provider error payloads.
"""
from __future__ import annotations
import json, os, urllib.error, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT / ".env"
try:
    from dotenv import load_dotenv
    load_dotenv(ENV_PATH, override=True)
except ImportError:
    pass

TIMEOUT = 12

def env_value(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()

def request_json(url: str, body: dict | None = None, api_key: str | None = None) -> dict:
    data = json.dumps(body).encode() if body is not None else None
    headers={"Content-Type":"application/json", "Accept":"application/json"}
    if api_key: headers["x-goog-api-key"]=api_key
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        return json.loads(response.read(400000).decode("utf-8"))

def generate_url(model: str) -> str:
    return f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

def _safe_provider_error(exc: urllib.error.HTTPError) -> str:
    """Return bounded provider error metadata without echoing credentials or raw bodies."""
    code = ""
    try:
        payload = json.loads(exc.read(12000).decode("utf-8", errors="replace"))
        err = payload.get("error", {}) if isinstance(payload, dict) else {}
        code = str(err.get("status") or err.get("code") or "")[:60]
        message = str(err.get("message") or "")
        message = message.replace("\n", " ").replace("\r", " ")
        for key_name in ("GEMINI_API_KEY", "SCOUT_GEMINI_API_KEY"):
            secret = os.getenv(key_name, "").strip()
            if secret: message = message.replace(secret, "[redacted]")
        message = " ".join(message.split())[:160]
    except (ValueError, UnicodeDecodeError, AttributeError):
        message = ""
    if exc.code in (401, 403): kind = "authentication/permission failure"
    elif exc.code == 429: kind = "quota/rate-limit failure"
    elif exc.code == 404: kind = "model/endpoint not found or unsupported"
    elif exc.code >= 500: kind = "provider-side error"
    elif exc.code == 400: kind = "request rejected by provider"
    else: kind = "HTTP/provider error"
    parts = [kind, f"HTTP {exc.code}"]
    if code: parts.append(f"code={code}")
    if message: parts.append(f"detail={message}")
    return "; ".join(parts)

def probe(model: str, key: str) -> tuple[bool, str]:
    payload = {"contents":[{"role":"user","parts":[{"text":"Reply with exactly OK"}]}], "generationConfig":{"thinkingConfig":{"thinkingLevel":"minimal"},"maxOutputTokens":256}}
    try:
        result = request_json(generate_url(model), payload, api_key=key)
        feedback = result.get("promptFeedback") or {}
        candidates = result.get("candidates") or []
        if not candidates:
            block = str(feedback.get("blockReason") or "").strip()
            if block: return False, f"safety/blocking response; blockReason={block}; HTTP 200"
            ratings = feedback.get("safetyRatings") or []
            if ratings:
                categories = ",".join(str(r.get("category", ""))[:36] for r in ratings if isinstance(r, dict) and r.get("blocked"))[:100]
                if categories: return False, f"safety/blocking response; blockedCategories={categories}; HTTP 200"
            return False, "HTTP 200 but no candidates; provider returned no candidate content"
        candidate = candidates[0] if isinstance(candidates[0], dict) else {}
        content = candidate.get("content") or {}
        parts = content.get("parts") or []
        text = "".join(part.get("text", "") for part in parts if isinstance(part, dict) and not part.get("thought", False)).strip()
        finish = str(candidate.get("finishReason") or "").strip()
        if not text:
            block = str(feedback.get("blockReason") or "").strip()
            if block: return False, f"safety/blocking response; blockReason={block}; HTTP 200"
            if finish and finish not in ("STOP", "FINISH_REASON_UNSPECIFIED"):
                return False, f"empty-content response; finishReason={finish}; HTTP 200"
            return False, f"HTTP 200 but no usable non-thought text; finishReason={finish or 'not supplied'}; response parsing/provider output issue"
        return True, f"usable text received; HTTP 200; finishReason={finish or 'not supplied'}"
    except urllib.error.HTTPError as exc:
        return False, _safe_provider_error(exc)
    except TimeoutError:
        return False, "network timeout"
    except urllib.error.URLError as exc:
        reason = exc.reason
        if isinstance(reason, TimeoutError): return False, "network timeout"
        if isinstance(reason, OSError) and getattr(reason, "errno", None) in (-2, 8, 11001): return False, "DNS lookup failure"
        return False, "network connection failure"
    except OSError:
        return False, "network/socket failure"
    except (ValueError, json.JSONDecodeError):
        return False, "JSON response parsing failure"

def available_models(key: str) -> list[str]:
    try:
        data = request_json("https://generativelanguage.googleapis.com/v1beta/models", api_key=key)
        result=[]
        for item in data.get("models", []):
            methods=item.get("supportedGenerationMethods", [])
            name=item.get("name", "").removeprefix("models/")
            if name and "generateContent" in methods:
                result.append(name)
        # Prefer current flash models, then other provider-supported generation models.
        preferred=["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash", "gemini-3.5-flash", "gemini-2.5-flash-lite", "gemini-2.5-flash"]
        return [m for m in preferred if m in result] + [m for m in result if m not in preferred]
    except urllib.error.HTTPError as exc:
        if exc.code in (401,403): return []
        return []
    except (urllib.error.URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError):
        return []

def check(label: str, key_name: str, model_name: str) -> bool:
    key=env_value(key_name)
    model=env_value(model_name, "gemini-3.5-flash-lite") or "gemini-3.5-flash-lite"
    print(f"{label} ({key_name}): ", end="", flush=True)
    if not key:
        print("NOT CONFIGURED — no key found in root .env or environment.")
        print(f"  Action: add {key_name} to the root .env and run START-SCHOOLOS.bat again.")
        return False
    ok, reason=probe(model,key)
    if ok:
        print(f"CONNECTED — live Gemini response received with {model}; key hidden.")
        return True
    print(f"Configured model {model}: {reason}.")
    if "model/endpoint not found or unsupported" in reason or "HTTP 404" in reason or "model unavailable for this key/API project" in reason:
        candidates=available_models(key)
        if not candidates:
            print("  Could not list models. Check that the key belongs to a project with Gemini API access.")
        else:
            print("  Models available to this key (no automatic substitution): " + ", ".join(candidates[:12]))
            print(f"  If you want to change models, explicitly set {model_name} in the local .env after confirming the intended model.")
    elif reason == "key rejected or API permission denied":
        print("  Check the key value, API enablement, project restrictions and allowed APIs.")
    elif reason == "quota/rate limit reached":
        print("  The key reached a quota/rate limit; this does not prove the key is invalid.")
    else:
        print("  Review the bounded diagnosis above, check provider status/network if relevant, and retry. No key or raw provider response was printed.")
    print(f"  {label}: NOT CONNECTED — feature is not confirmed ready.")
    return False

if __name__ == "__main__":
    print("SchoolOS AI — live Gemini startup check")
    print("Each feature uses its own key. This sends one tiny test prompt per configured key; secrets stay hidden.\n")
    paper_ok=check("Question-paper generation", "GEMINI_API_KEY", "GEMINI_MODEL")
    scout_ok=check("Scout agent", "SCOUT_GEMINI_API_KEY", "SCOUT_GEMINI_MODEL")
    print("\nAI readiness summary")
    print("  Paper generation: " + ("READY — key and live model call verified" if paper_ok else "NOT READY — see diagnostic above"))
    print("  Scout: " + ("READY — separate key and live model call verified" if scout_ok else "NOT READY — see diagnostic above"))
    print("Note: connectivity was tested now; this cannot guarantee future provider uptime.")
    raise SystemExit(0 if paper_ok and scout_ok else 1)
