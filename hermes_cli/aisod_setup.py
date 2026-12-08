"""AISOD 3A first-run model choices: offline first, then AISOD free, then the user's own key.

Upstream's first run offers a Nous welcome trial and Nous Portal.  AISOD 3A replaces that menu
with three routes an AISOD user understands (see AISOD.md):

* **Offline on this computer**: a model running locally (Ollama if it is already running,
  otherwise the built-in llama.cpp "Local models" download).  Free, private, no internet.
* **AISOD free (online)**: the AISOD Portal, an OpenAI-compatible endpoint with a free key.
* **My own API key**: OpenRouter, Anthropic or OpenAI (every other provider stays reachable
  through ``aisod3a model``).

Everything here reuses upstream's provider flows; only the menu and its wording are AISOD's.
"""

from __future__ import annotations

import json
import os
import secrets
import threading
import urllib.error
import urllib.parse
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from hermes_cli import aisod_brand as brand

OLLAMA_URL = "http://localhost:11434"


def portal_url() -> str:
    return (os.environ.get("AISOD_PORTAL_URL") or brand.PORTAL_URL).rstrip("/")


def portal_origin() -> str:
    """scheme://host of the portal: the only site allowed to hand AISOD 3A a key."""
    parts = urllib.parse.urlsplit(portal_url())
    return f"{parts.scheme}://{parts.netloc}"


def portal_api_base() -> str:
    return (os.environ.get("AISOD_PORTAL_API_BASE") or brand.PORTAL_API_BASE).rstrip("/")


def _get_json(url: str, *, key: str = "", timeout: float = 3.0):
    """GET *url* and parse JSON; ``None`` when unreachable or not JSON."""
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {key}"} if key else {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:  # noqa: S310 (fixed http/https URLs)
            return json.loads(resp.read().decode("utf-8", "replace"))
    except (urllib.error.URLError, OSError, ValueError):
        return None


def ollama_models() -> list[str] | None:
    """Models of a running Ollama server; ``None`` when Ollama is not running."""
    data = _get_json(f"{OLLAMA_URL}/api/tags", timeout=1.5)
    if not isinstance(data, dict):
        return None
    return [m.get("name", "") for m in data.get("models") or [] if m.get("name")]


def portal_open() -> bool:
    """Whether the AISOD Portal answers on its API (200, or 401/403 without a key)."""
    req = urllib.request.Request(f"{portal_api_base()}/models")
    try:
        with urllib.request.urlopen(req, timeout=4.0):  # noqa: S310
            return True
    except urllib.error.HTTPError as exc:
        return exc.code in {401, 403}
    except (urllib.error.URLError, OSError):
        return False


def save_endpoint(config: dict, base_url: str, api_key: str, model_name: str, display_name: str) -> None:
    """Make an OpenAI-compatible endpoint the default model, the way ``aisod3a model`` →
    Custom endpoint saves it (key in .env, a ``custom_providers`` row for the menu)."""
    from hermes_cli.auth import _save_model_choice
    from hermes_cli.config import read_raw_config
    from hermes_cli.main_provider_setup import _save_custom_provider
    from hermes_cli.model_setup_flows_common import _commit_model_config, _load_config_model_section

    key_env = ""
    if api_key:
        from hermes_cli.config_secret_refs import endpoint_api_key_env, known_endpoint_key_env, store_secret
        key_env = known_endpoint_key_env(read_raw_config(), base_url) or endpoint_api_key_env(base_url)
        store_secret(key_env, api_key, base_url)
    _save_model_choice(model_name)
    cfg, model = _load_config_model_section()
    for stale in ("api_key", "api", "key_env", "api_key_env", "api_mode"):
        model.pop(stale, None)
    model["provider"] = "custom"
    model["base_url"] = base_url
    if key_env:
        model["api_key"] = f"${{{key_env}}}"
    _commit_model_config(cfg)
    config["model"] = dict(model)
    _save_custom_provider(base_url, api_key, model_name, name=display_name, key_env=key_env)


def _sync_model(config: dict) -> None:
    """Copy the saved model section into the wizard's dict so its final save keeps it."""
    from hermes_cli.model_setup_flows_common import _load_config_model_section

    _cfg, model = _load_config_model_section()
    config["model"] = dict(model)


# --- browser sign-in -----------------------------------------------------------------------


def _listener(state: str, origin: str, got: dict, done: threading.Event) -> ThreadingHTTPServer:
    """A one-time listener on 127.0.0.1 that accepts the key the portal's /connect page posts.
    It answers only the portal's origin, only with the matching one-time *state*."""

    class Handler(BaseHTTPRequestHandler):
        # Browsers open spare connections and may hold one while asking the person for
        # permission: never let an idle connection block the listener.
        timeout = 10

        def _cors(self) -> None:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            # Chrome asks a local server whether a public site may reach it.
            self.send_header("Access-Control-Allow-Private-Network", "true")
            self.send_header("Access-Control-Allow-Local-Network", "true")
            self.send_header("Vary", "Origin")

        def _reply(self, code: int, body: dict) -> None:
            data = json.dumps(body).encode()
            self.send_response(code)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_OPTIONS(self) -> None:  # noqa: N802 (http.server naming)
            self.send_response(204)
            self._cors()
            self.end_headers()

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/callback" or self.headers.get("Origin", origin) != origin:
                self._reply(403, {"ok": False})
                return
            length = int(self.headers.get("Content-Length") or 0)
            if length <= 0 or length > 4096:
                self._reply(400, {"ok": False})
                return
            try:
                data = json.loads(self.rfile.read(length))
            except ValueError:
                self._reply(400, {"ok": False})
                return
            key = str(data.get("key", "")) if isinstance(data, dict) else ""
            sent = str(data.get("state", "")) if isinstance(data, dict) else ""
            if not secrets.compare_digest(sent, state) or not key.startswith("aisod-"):
                self._reply(403, {"ok": False})
                return
            got["key"] = key
            self._reply(200, {"ok": True})
            done.set()

        def log_message(self, *_args) -> None:  # keep the terminal quiet
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.daemon_threads = True
    return server


def browser_sign_in(timeout: float = 600.0, *, open_browser=None) -> str:
    """Sign in on the AISOD Portal in the browser; the portal hands back a new key.

    Returns the key, or ``""`` when the person presses Ctrl+C or time runs out (they can then
    paste a key instead).  The listener lives only for this call."""
    from hermes_cli.setup import _info

    state = secrets.token_urlsafe(24)
    got: dict = {}
    done = threading.Event()
    server = _listener(state, portal_origin(), got, done)
    port = server.server_address[1]
    threading.Thread(target=server.serve_forever, daemon=True).start()
    import platform

    device = (platform.node() or "this computer")[:40]
    url = f"{portal_origin()}/connect?" + urllib.parse.urlencode({"port": port, "state": state, "device": device})
    _info("Your browser is opening the AISOD Portal. Sign in (free) and click Connect.",
          f"If it does not open, visit: {url}",
          "Waiting… (press Ctrl+C to paste a key instead)")
    try:
        (open_browser or _open_browser)(url)
        waited = 0.0
        while not done.is_set() and waited < timeout:
            done.wait(0.5)
            waited += 0.5
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
    return got.get("key", "")


def _open_browser(url: str) -> None:
    try:
        import webbrowser

        webbrowser.open(url)
    except Exception:
        pass


# --- the three routes ----------------------------------------------------------------------


def setup_offline(config: dict) -> None:
    """Offline: use a running Ollama, else download a local model with the built-in engine."""
    from hermes_cli.setup import _info, print_header, print_success, print_warning, prompt_choice

    print_header("Offline on this computer", gap=True)
    _info("The model runs on this computer: free, private, and it works without internet.")
    models = ollama_models()
    if models:
        print_success(f"Ollama is running with {len(models)} model(s).")
        labels = [*models, "Download a model with AISOD 3A instead"]
        pick = prompt_choice(f"Which model should {brand.PRODUCT_NAME} use?", labels, 0)
        if pick < len(models):
            save_endpoint(config, f"{OLLAMA_URL}/v1", "", models[pick], "Ollama (this computer)")
            print_success(f"Default model set to: {models[pick]} (Ollama, offline)")
            return
    elif models is not None:
        _info("Ollama is running but has no models yet; AISOD 3A can download one for you.")

    from hermes_cli.model_setup_flows_local import _model_flow_local, local_models_available

    if not local_models_available():
        print_warning(f"{brand.PRODUCT_NAME} cannot install a local engine on this machine.")
        _info("Install Ollama from https://ollama.com, run `ollama pull qwen3:4b`,",
              f"then run `{brand.CLI_COMMAND} setup` again.")
        return
    _info("Pick a model sized for this computer. It downloads once (about 1-5 GB);",
          "after that no internet is needed.")
    _model_flow_local(config)
    _sync_model(config)


def setup_aisod_portal(config: dict) -> None:
    """AISOD free (online): a free AISOD Portal key on the portal's OpenAI-compatible API."""
    from hermes_cli.secret_prompt import masked_secret_prompt
    from hermes_cli.setup import _info, print_header, print_success, print_warning, prompt_choice

    print_header("AISOD free (online)", gap=True)
    if not portal_open():
        print_warning("The AISOD Portal is not open yet.")
        _info(f"It will live at {portal_url()}. Until then, pick another way:")
        rows = [(k, label) for k, label in POWER_ROWS if k in {"offline", "own"}]
        pick = prompt_choice("Set up a model another way:", [label for _k, label in rows], 0)
        POWER_FLOWS[rows[pick][0]](config)
        return
    how = prompt_choice("How do you want to connect?",
                        ["Sign in with my browser (recommended, nothing to copy)", "Paste an AISOD key"], 0)
    key = browser_sign_in() if how == 0 else ""
    if key:
        print_success("Signed in. AISOD 3A received your key.")
    else:
        _info(f"Copy a key from {portal_url()} (free) and paste it here.")
        try:
            key = masked_secret_prompt("AISOD key: ").strip()
        except (KeyboardInterrupt, EOFError):
            _info("Cancelled.")
            return
    if not key:
        _info(f"No key entered. Run `{brand.CLI_COMMAND} setup` when you have one.")
        return
    data = _get_json(f"{portal_api_base()}/models", key=key, timeout=8.0) or {}
    ids = [m.get("id") for m in data.get("data") or [] if isinstance(m, dict) and m.get("id")]
    model_name = ids[0] if ids else brand.PORTAL_DEFAULT_MODEL
    save_endpoint(config, portal_api_base(), key, model_name, "AISOD free")
    print_success(f"AISOD free is ready. Model: {model_name}")


# Providers on the "My own API key" menu: (provider id, label).
OWN_KEY_PROVIDERS: tuple[tuple[str, str], ...] = (
    ("openrouter", "OpenRouter — one key for hundreds of models"),
    ("anthropic", "Anthropic (Claude)"),
    ("openai-api", "OpenAI API"),
)


def run_provider_flow(config: dict, provider_id: str) -> None:
    """Run upstream's own setup flow for *provider_id* (what ``aisod3a model`` runs for it)."""
    from hermes_cli import main as hmain

    flow = hmain._PROVIDER_MODEL_FLOWS.get(provider_id) or hmain._profile_model_setup_flow(provider_id)
    if flow is not None:
        flow(config, "", None)
    else:
        hmain._model_flow_api_key_provider(config, provider_id, "")


def setup_own_key(config: dict) -> None:
    from hermes_cli.setup import print_header, prompt_choice, setup_model_provider

    print_header("My own API key", gap=True)
    labels = [label for _pid, label in OWN_KEY_PROVIDERS] + ["Another provider (full list)…"]
    pick = prompt_choice("Which provider is your key from?", labels, 0)
    if pick < len(OWN_KEY_PROVIDERS):
        run_provider_flow(config, OWN_KEY_PROVIDERS[pick][0])
        _sync_model(config)
    else:
        setup_model_provider(config)


# "How do you want to power AISOD 3A?": (key, label), in menu order. ``imported`` only shows
# when an agent import brought a working model.
POWER_ROWS: tuple[tuple[str, str], ...] = (
    ("imported", "Keep my imported model ({label})"),
    ("offline", "Offline on this computer — free and private, no internet needed"),
    ("aisod", "AISOD free (online) — sign in with your browser, nothing to copy"),
    ("own", "My own API key — OpenRouter, Anthropic or OpenAI"),
)
POWER_FLOWS = {
    "imported": lambda config: None,
    "offline": lambda config: setup_offline(config),
    "aisod": lambda config: setup_aisod_portal(config),
    "own": lambda config: setup_own_key(config),
}
