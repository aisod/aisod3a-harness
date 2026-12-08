"""AISOD 3A first-run menu (hermes_cli/aisod_setup.py) and wizard text branding."""

from __future__ import annotations

import urllib.error

import pytest

from hermes_cli import aisod_brand, aisod_setup, setup_quick


def test_first_run_menu_is_aisod_only():
    keys = [key for key, _label in setup_quick._POWER_ROWS]
    assert keys == ["imported", "offline", "aisod", "own"]
    labels = " ".join(label for _key, label in setup_quick._POWER_ROWS)
    assert "Nous" not in labels
    assert "Offline" in labels and "AISOD free" in labels
    assert set(setup_quick._POWER_FLOWS) == set(keys)


def test_first_run_rows_offer_offline_first(monkeypatch):
    monkeypatch.setattr("hermes_cli.welcome_trial.claim_blocker", lambda **_kw: None)
    rows = setup_quick.first_run_power_rows({}, imported_from="")
    assert [key for key, _label in rows] == ["offline", "aisod", "own"]


def test_own_key_menu_lists_openrouter_anthropic_openai():
    assert [pid for pid, _label in aisod_setup.OWN_KEY_PROVIDERS] == ["openrouter", "anthropic", "openai-api"]


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Run `hermes setup agent` later.", "Run `aisod3a setup agent` later."),
        ("You already have Hermes configured.", "You already have AISOD 3A configured."),
        ("How do you want to power Hermes?", "How do you want to power AISOD 3A?"),
        ("Welcome to Hermes Agent.", "Welcome to AISOD 3A."),
        ("Run 'hermes setup' at any time", "Run 'aisod3a setup' at any time"),
        ("Start: hermes", "Start: aisod3a"),
        # Paths, env vars, package names and Hermes Cloud are left alone.
        ("Logs in ~/.hermes/logs", "Logs in ~/.hermes/logs"),
        ("HERMES_HOME and hermes-agent", "HERMES_HOME and hermes-agent"),
        ("Hermes Cloud", "Hermes Cloud"),
        ("https://portal.example.com/hermes x", "https://portal.example.com/hermes x"),
    ],
)
def test_brand_text(text, expected):
    assert aisod_brand.brand_text(text) == expected


def test_brand_box_line_keeps_the_border_in_place():
    line = "│             ☤ Hermes Agent Setup Wizard                │"
    branded = aisod_brand.brand_box_line(line)
    assert "AISOD 3A Setup Wizard" in branded and "☤" not in branded
    assert len(branded) == len(line) and branded.endswith("│")


def test_wizard_print_helpers_brand_their_text(capsys):
    from hermes_cli.cli_output import print_info, print_warning

    print_info("Run `hermes model` to switch.")
    print_warning("Hermes cannot chat yet.")
    out = capsys.readouterr().out
    assert "aisod3a model" in out and "AISOD 3A cannot chat yet." in out
    assert "hermes" not in out.replace("aisod3a", "")


def test_ollama_models_none_when_not_running(monkeypatch):
    def refuse(*_a, **_kw):
        raise urllib.error.URLError("refused")

    monkeypatch.setattr(aisod_setup.urllib.request, "urlopen", refuse)
    assert aisod_setup.ollama_models() is None
    assert aisod_setup.portal_open() is False


def test_offline_uses_running_ollama(monkeypatch):
    saved = {}
    monkeypatch.setattr(aisod_setup, "ollama_models", lambda: ["qwen3:4b", "llama3.2:3b"])
    monkeypatch.setattr("hermes_cli.setup.prompt_choice", lambda *_a, **_kw: 1)
    monkeypatch.setattr(aisod_setup, "save_endpoint",
                        lambda config, url, key, model, name: saved.update(url=url, key=key, model=model, name=name))
    aisod_setup.setup_offline({})
    assert saved == {"url": "http://localhost:11434/v1", "key": "", "model": "llama3.2:3b",
                     "name": "Ollama (this computer)"}


def test_portal_closed_falls_back_to_another_route(monkeypatch):
    ran = []
    monkeypatch.setattr(aisod_setup, "portal_open", lambda: False)
    monkeypatch.setattr("hermes_cli.setup.prompt_choice", lambda *_a, **_kw: 1)  # second row: own key
    monkeypatch.setitem(aisod_setup.POWER_FLOWS, "own", lambda config: ran.append("own"))
    aisod_setup.setup_aisod_portal({})
    assert ran == ["own"]


def test_portal_urls_follow_env(monkeypatch):
    monkeypatch.setenv("AISOD_PORTAL_URL", "https://portal.example.test/")
    monkeypatch.setenv("AISOD_PORTAL_API_BASE", "https://portal.example.test/v1/")
    assert aisod_setup.portal_url() == "https://portal.example.test"
    assert aisod_setup.portal_api_base() == "https://portal.example.test/v1"


def test_setup_does_not_offer_upstream_metrics(monkeypatch):
    from hermes_cli import setup

    asked = []
    monkeypatch.setattr("hermes_cli.observability.shared_metrics_consent.offer_consent_if_undecided",
                        lambda config: asked.append(True))
    monkeypatch.setattr("hermes_cli.observability.shared_metrics_events.record_setup_completed",
                        lambda **_kw: None)
    setup._record_setup_completed({"model": {"provider": "custom"}})
    assert asked == []


def test_nous_guest_is_off_by_default(monkeypatch):
    from hermes_cli import anon_auth

    monkeypatch.setattr("hermes_cli.config.load_config_readonly", lambda: {})
    assert anon_auth.guest_allowed() is False
    monkeypatch.setattr("hermes_cli.config.load_config_readonly", lambda: {"nous": {"guest": True}})
    assert anon_auth.guest_allowed() is True


def _post(url: str, body: dict, origin: str) -> int:
    import json as _json
    import urllib.error as _ue
    import urllib.request as _ur

    req = _ur.Request(url, data=_json.dumps(body).encode(), method="POST",
                      headers={"Content-Type": "application/json", "Origin": origin})
    try:
        with _ur.urlopen(req, timeout=5) as r:
            return r.status
    except _ue.HTTPError as e:
        return e.code


def test_browser_sign_in_receives_the_key_from_the_portal(monkeypatch):
    import urllib.parse as _up

    monkeypatch.setenv("AISOD_PORTAL_URL", "https://portal.example.test/portal")
    seen = {}

    def fake_browser(url):
        q = dict(_up.parse_qsl(_up.urlsplit(url).query))
        base = f"http://127.0.0.1:{q['port']}/callback"
        # wrong state, wrong origin and a non-AISOD key are all refused
        seen["bad_state"] = _post(base, {"state": "x" * 32, "key": "aisod-abc"}, "https://portal.example.test")
        seen["bad_origin"] = _post(base, {"state": q["state"], "key": "aisod-abc"}, "https://evil.example")
        seen["bad_key"] = _post(base, {"state": q["state"], "key": "sk-abc"}, "https://portal.example.test")
        seen["ok"] = _post(base, {"state": q["state"], "key": "aisod-abc"}, "https://portal.example.test")
        seen["url"] = url

    assert aisod_setup.browser_sign_in(timeout=5, open_browser=fake_browser) == "aisod-abc"
    assert seen["url"].startswith("https://portal.example.test/connect?")
    assert (seen["bad_state"], seen["bad_origin"], seen["bad_key"], seen["ok"]) == (403, 403, 403, 200)


def test_browser_sign_in_times_out_empty(monkeypatch):
    assert aisod_setup.browser_sign_in(timeout=0.5, open_browser=lambda url: None) == ""


def test_an_idle_connection_does_not_block_sign_in(monkeypatch):
    import socket
    import urllib.parse as _up

    monkeypatch.setenv("AISOD_PORTAL_URL", "https://portal.example.test/portal")
    held = []

    def fake_browser(url):
        q = dict(_up.parse_qsl(_up.urlsplit(url).query))
        idle = socket.create_connection(("127.0.0.1", int(q["port"])))  # like a browser's spare connection
        held.append(idle)
        _post(f"http://127.0.0.1:{q['port']}/callback", {"state": q["state"], "key": "aisod-xyz"}, "https://portal.example.test")

    assert aisod_setup.browser_sign_in(timeout=5, open_browser=fake_browser) == "aisod-xyz"
    held[0].close()


def test_listener_answers_the_browser_preflight(monkeypatch):
    import threading as _t
    import urllib.request as _ur

    server = aisod_setup._listener("s" * 32, "https://portal.example.test", {}, _t.Event())
    _t.Thread(target=server.serve_forever, daemon=True).start()
    try:
        req = _ur.Request(f"http://127.0.0.1:{server.server_address[1]}/callback", method="OPTIONS", headers={
            "Origin": "https://portal.example.test", "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Private-Network": "true"})
        with _ur.urlopen(req, timeout=5) as r:
            assert r.status == 204
            assert r.headers["Access-Control-Allow-Origin"] == "https://portal.example.test"
            assert r.headers["Access-Control-Allow-Private-Network"] == "true"
    finally:
        server.shutdown()
        server.server_close()
