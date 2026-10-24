import importlib.util
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_gemini_keys.py"
SPEC = importlib.util.spec_from_file_location("schoolos_gemini_checker", SCRIPT)
checker = importlib.util.module_from_spec(SPEC)
assert SPEC and SPEC.loader
SPEC.loader.exec_module(checker)


def test_checker_reports_missing_key_without_network(monkeypatch, capsys, tmp_path):
    monkeypatch.setattr(checker, "ENV_PATH", tmp_path / ".env")
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert checker.check("Paper", "GEMINI_API_KEY", "GEMINI_MODEL") is False
    output = capsys.readouterr().out
    assert "NOT CONFIGURED" in output
    assert "GEMINI_API_KEY" in output


def test_checker_never_auto_substitutes_paper_model(monkeypatch, capsys, tmp_path):
    env_file = tmp_path / ".env"
    original = 'GEMINI_API_KEY="paper-secret"\nSCOUT_GEMINI_API_KEY="scout-secret"\n'
    env_file.write_text(original, encoding="utf-8")
    monkeypatch.setattr(checker, "ENV_PATH", env_file)
    monkeypatch.setenv("GEMINI_API_KEY", "paper-secret")
    monkeypatch.setattr(checker, "probe", lambda model, key: (False, "model unavailable for this key/API project"))
    monkeypatch.setattr(checker, "available_models", lambda key: ["gemini-3.5-flash-lite", "gemini-3.6-flash"])
    assert checker.check("Paper", "GEMINI_API_KEY", "GEMINI_MODEL") is False
    output = capsys.readouterr().out
    assert "no automatic substitution" in output
    assert "paper-secret" not in output and "scout-secret" not in output
    assert env_file.read_text(encoding="utf-8") == original


def test_checker_does_not_share_or_auto_substitute_scout_model(monkeypatch, capsys, tmp_path):
    env_file = tmp_path / ".env"
    original = 'GEMINI_API_KEY="paper-secret"\nSCOUT_GEMINI_API_KEY="scout-secret"\n'
    env_file.write_text(original, encoding="utf-8")
    monkeypatch.setattr(checker, "ENV_PATH", env_file)
    monkeypatch.setenv("SCOUT_GEMINI_API_KEY", "scout-secret")
    monkeypatch.setattr(checker, "probe", lambda model, key: (False, "model unavailable for this key/API project"))
    monkeypatch.setattr(checker, "available_models", lambda key: ["gemini-3.5-flash-lite", "gemini-3.6-flash"])
    assert checker.check("Scout", "SCOUT_GEMINI_API_KEY", "SCOUT_GEMINI_MODEL") is False
    output = capsys.readouterr().out
    assert "SCOUT_GEMINI_MODEL" in output
    assert env_file.read_text(encoding="utf-8") == original
    assert "scout-secret" not in output


def test_probe_reports_blocked_empty_response_without_raw_payload(monkeypatch):
    monkeypatch.setattr(checker, "request_json", lambda *args, **kwargs: {"promptFeedback":{"blockReason":"SAFETY"},"candidates":[]})
    ok, reason = checker.probe("gemini-test", "test-key-not-real")
    assert not ok
    assert "safety/blocking response" in reason
    assert "blockReason=SAFETY" in reason
    assert "test-key-not-real" not in reason


def test_probe_reports_usable_text(monkeypatch):
    monkeypatch.setattr(checker, "request_json", lambda *args, **kwargs: {"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":"OK"}]}}]})
    ok, reason = checker.probe("gemini-test", "test-key-not-real")
    assert ok
    assert "usable text received" in reason
    assert "HTTP 200" in reason


def test_probe_distinguishes_http_auth_failure(monkeypatch):
    def fail(*args, **kwargs):
        import urllib.error
        raise urllib.error.HTTPError("https://example.invalid", 403, "Forbidden", {}, None)
    monkeypatch.setattr(checker, "request_json", fail)
    ok, reason = checker.probe("gemini-test", "test-key-not-real")
    assert not ok
    assert "authentication/permission failure" in reason
    assert "HTTP 403" in reason


def test_probe_classifies_quota_and_model_errors(monkeypatch):
    import urllib.error
    def http_error(status):
        def fail(*args, **kwargs):
            raise urllib.error.HTTPError("https://example.invalid", status, "provider error", {}, None)
        return fail
    monkeypatch.setattr(checker, "request_json", http_error(429))
    ok, reason = checker.probe("gemini-test", "test-key-not-real")
    assert not ok and "quota/rate-limit failure" in reason
    monkeypatch.setattr(checker, "request_json", http_error(404))
    ok, reason = checker.probe("gemini-test", "test-key-not-real")
    assert not ok and "model/endpoint not found" in reason


def test_probe_classifies_timeout(monkeypatch):
    def timeout(*args, **kwargs):
        raise TimeoutError("local test timeout")
    monkeypatch.setattr(checker, "request_json", timeout)
    ok, reason = checker.probe("gemini-test", "test-key-not-real")
    assert not ok and reason == "network timeout"


def test_probe_ignores_internal_thought_parts_when_no_user_text(monkeypatch):
    monkeypatch.setattr(checker, "request_json", lambda *args, **kwargs: {"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":"internal reasoning","thought":True}]}}]})
    ok, reason = checker.probe("gemini-test", "test-key-not-real")
    assert not ok
    assert "no usable non-thought text" in reason
    assert "internal reasoning" not in reason


def test_checker_lists_available_models_for_http_404(monkeypatch, capsys, tmp_path):
    import urllib.error
    env_file = tmp_path / ".env"
    env_file.write_text('GEMINI_API_KEY="test-key-not-real"\n', encoding="utf-8")
    monkeypatch.setattr(checker, "ENV_PATH", env_file)
    monkeypatch.setenv("GEMINI_API_KEY", "test-key-not-real")
    monkeypatch.setattr(checker, "probe", lambda model, key: (False, "model/endpoint not found or unsupported; HTTP 404"))
    monkeypatch.setattr(checker, "available_models", lambda key: ["gemini-3.5-flash-lite"])
    assert checker.check("Paper", "GEMINI_API_KEY", "GEMINI_MODEL") is False
    output = capsys.readouterr().out
    assert "Models available to this key" in output
    assert "test-key-not-real" not in output


def test_probe_uses_minimal_thinking_and_enough_tokens(monkeypatch):
    captured = {}
    def fake_request(url, body=None, api_key=None):
        captured["body"] = body
        return {"candidates":[{"finishReason":"STOP","content":{"parts":[{"text":"OK"}]}}]}
    monkeypatch.setattr(checker, "request_json", fake_request)
    ok, reason = checker.probe("gemini-3.5-flash-lite", "test-key-not-real")
    assert ok and "usable text received" in reason
    config = captured["body"]["generationConfig"]
    assert config["thinkingConfig"]["thinkingLevel"] == "minimal"
    assert config["maxOutputTokens"] == 256
