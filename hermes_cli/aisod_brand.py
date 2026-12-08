"""AISOD 3A brand layer — the single source of AISOD-visible identity.

AISOD 3A Harness is a fork of Hermes Agent by Nous Research (MIT).  The fork
rule is "brand the skin, not the skeleton": internal modules (``hermes_cli``,
``hermes_*``), the Python distribution name (``hermes-agent``), the config
folder and env vars stay upstream so ``git merge upstream/main`` stays easy.
Everything a user *sees* that names the product comes from this module, and
upstream files only carry one-line hooks into it.  See AISOD.md.
"""

from __future__ import annotations

import re
from typing import Any

PRODUCT_NAME = "AISOD 3A"
PRODUCT_LONG_NAME = "AISOD 3A Harness"
CLI_COMMAND = "aisod3a"
ORG_NAME = "AISOD"
COMPANY_LINE = "By AISOD Infrastructure PTY Ltd (aisod.tech)"
HOMEPAGE_URL = "https://3a.aisod.tech"
# AISOD docs are not hosted yet (3a.aisod.tech/docs is 404), so docs links stay upstream.
DOCS_URL = "https://hermes-agent.nousresearch.com/docs"
REPO_URL = "https://github.com/aisod/aisod3a-harness"
UPSTREAM_NAME = "Hermes Agent"
UPSTREAM_AUTHOR = "Nous Research"
UPSTREAM_REPO_URL = "https://github.com/NousResearch/hermes-agent"
CREDIT_LINE = f"Built on {UPSTREAM_NAME} by {UPSTREAM_AUTHOR} (MIT)"
TAGLINE = "AI agents for Africa"
BRAND_BLUE = "#0F92CF"  # AISOD ocean; the mark runs #4FE3DC (teal) to #4A3DF0 (indigo)

DESCRIPTION = f"{PRODUCT_NAME} - AI assistant with tool-calling capabilities ({CREDIT_LINE})"

# The AISOD Portal: free AISOD keys on an OpenAI-compatible API (see AISOD.md, "AISOD Portal").
# Overridable with AISOD_PORTAL_URL / AISOD_PORTAL_API_BASE until the portal has its final home.
# Live at aisod3a.online (Lovable project "AISOD Portal"). Use the final domain: clients drop the
# Authorization header when a redirect crosses hosts, so the old lovable.app URL would lose the key.
PORTAL_HOME = "https://aisod3a.online"
PORTAL_URL = f"{PORTAL_HOME}/portal"
PORTAL_API_BASE = f"{PORTAL_HOME}/api/public/v1"
PORTAL_DEFAULT_MODEL = "aisod/free"

# Upstream asks first-run users to send usage metrics to Nous Research. AISOD 3A users never
# signed up with Nous, so the setup wizard does not ask (shared metrics stay off).
OFFER_UPSTREAM_METRICS = False

# Upstream mints a Nous guest identity and claims a Nous welcome trial on a fresh machine (desktop
# first run, "Free, start now" in setup). AISOD 3A users get offline / AISOD free / own key instead,
# so the Nous guest is off unless config.yaml sets ``nous: {guest: true}``.
NOUS_GUEST_DEFAULT = False


# --- user-visible text of the setup/config wizards ---------------------------------------------
# Upstream prints "Hermes" and `hermes <cmd>` in its wizard output; the wizard's print helpers pass
# each line through brand_text() so the AISOD names show without editing every upstream string.
# Paths (~/.hermes, HERMES_HOME), package names (hermes-agent) and "Hermes Cloud" are left alone.
_NAME_RE = re.compile(r"\bHermes(?: Agent)?\b(?! Cloud)")
_CMD_RE = re.compile(r"(?<![\w./\\~-])hermes(?=(?: [a-z]| ?[`'\")]|$|[.,:;]))")


def brand_text(text: str) -> str:
    """``Hermes``/``Hermes Agent`` → ``AISOD 3A``; the ``hermes`` command → ``aisod3a``; ☤ → ◆."""
    if not isinstance(text, str) or ("ermes" not in text and "☤" not in text):
        return text
    text = _NAME_RE.sub(PRODUCT_NAME, text.replace("☤", "◆"))
    return _CMD_RE.sub(CLI_COMMAND, text)


def brand_box_line(line: str) -> str:
    """brand_text() for one ``│ … │`` banner row, re-padded so the right border stays put."""
    branded = brand_text(line)
    if branded == line or not (line.startswith("│") and line.endswith("│")):
        return branded
    inner = branded[1:-1].rstrip()
    width = len(line) - 2
    return "│" + (inner.ljust(width) if len(inner) <= width else inner[:width]) + "│"


def version_label(version: str, suffix: str = "") -> str:
    """``AISOD 3A v<version>[ <suffix>]`` — used by every --version surface."""
    return f"{PRODUCT_NAME} v{version}" + (f" {suffix}" if suffix else "")


BANNER_LOGO = """\
[bold #4FE3DC] █████╗  ██╗ ███████╗  ██████╗  ██████╗      ██████╗   █████╗ [/]
[bold #22B6C6]██╔══██╗ ██║ ██╔════╝ ██╔═══██╗ ██╔══██╗     ╚════██╗ ██╔══██╗[/]
[#0F92CF]███████║ ██║ ███████╗ ██║   ██║ ██║  ██║      █████╔╝ ███████║[/]
[#1D72DD]██╔══██║ ██║ ╚════██║ ██║   ██║ ██║  ██║      ╚═══██╗ ██╔══██║[/]
[#2F53E6]██║  ██║ ██║ ███████║ ╚██████╔╝ ██████╔╝     ██████╔╝ ██║  ██║[/]
[#4A3DF0]╚═╝  ╚═╝ ╚═╝ ╚══════╝  ╚═════╝  ╚═════╝      ╚═════╝  ╚═╝  ╚═╝[/]"""

BANNER_HERO = """\
[bold #4FE3DC]⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀▄▄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]
[bold #4FE3DC]⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀▄██▄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]
[bold #4FE3DC]⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀▄████▄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]
[bold #4FE3DC]⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀▀▀▀▀▀▀▀▀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]
[#22B6C6]⠀⠀⠀⠀⠀⠀⠀⠀⠀▄▄▄▄▄▄▄▄▄▄⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]
[#0F92CF]⠀⠀⠀⠀⠀⠀⠀⠀████████████⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]
[#0F92CF]⠀⠀⠀⠀⠀⠀⠀█████▀⠀⠀▀█████⠀⠀⠀⠀⠀⠀⠀⠀⠀[/]
[#1D72DD]⠀⠀⠀⠀⠀⠀█████▀⠀⠀⠀⠀▀█████⠀⠀⠀⠀⠀⠀⠀⠀[/]
[#2F53E6]⠀⠀⠀⠀▄▄▄▄▄▄⠀⠀⠀⠀⠀⠀⠀⠀▄▄▄▄▄▄⠀⠀⠀⠀⠀⠀[/]
[#2F53E6]⠀⠀⠀▄█████⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀█████▄⠀⠀⠀⠀⠀[/]
[#4A3DF0]⠀⠀▄█████⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀█████▄⠀⠀⠀⠀[/]
[#4A3DF0]⠀▀▀▀▀▀▀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀▀▀▀▀▀▀⠀⠀⠀[/]
[dim #8D97AB]⠀⠀⠀⠀AI⠀agents⠀for⠀Africa⠀⠀⠀⠀⠀⠀[/]
[dim #6B7385]⠀⠀⠀By⠀AISOD⠀Infrastructure⠀⠀⠀⠀[/]
[dim #6B7385]⠀⠀⠀⠀PTY⠀Ltd⠀·⠀aisod.tech⠀⠀⠀⠀⠀⠀⠀⠀[/]"""

BRANDING: dict[str, str] = {
    "agent_name": PRODUCT_NAME,
    "welcome": f"Welcome to {PRODUCT_NAME}! Type your message or /help for commands.",
    "goodbye": f"Goodbye from {PRODUCT_NAME}!",
    "response_label": f" ◆ {PRODUCT_NAME} ",
    "prompt_symbol": "❯",
    "help_header": "(^_^)? Available Commands",
}

# Banner colours of the default skin (rest of the upstream palette is kept).
_DEFAULT_COLORS = {"banner_border": "#1D72DD", "banner_title": "#4FE3DC",
                   "banner_accent": "#0F92CF", "banner_dim": "#8D97AB"}
_DEFAULT_LIGHT_COLORS = {"banner_border": "#00579F", "banner_title": "#017AA9",
                         "banner_accent": "#1DA4B2", "banner_dim": "#4F5A6E"}


def apply_skin_overrides(builtin_skins: dict[str, dict[str, Any]]) -> None:
    """Re-brand upstream's built-in skins in place.

    Every built-in that carried the stock "Hermes Agent" persona gets the AISOD
    3A persona (keeping its own help header); the ``default`` skin also gets the
    AISOD logo, hero and banner colours.  Themed skins (ares, poseidon, ...)
    keep their own personas.
    """
    for skin in builtin_skins.values():
        branding = skin.get("branding") or {}
        if branding.get("agent_name") == "Hermes Agent":
            skin["branding"] = {**BRANDING, "help_header": branding.get("help_header", BRANDING["help_header"])}
    default = builtin_skins.get("default")
    if default is not None:
        default["description"] = f"{PRODUCT_NAME} — AISOD teal to indigo"
        default["banner_logo"] = BANNER_LOGO
        default["banner_hero"] = BANNER_HERO
        default["colors"] = {**default.get("colors", {}), **_DEFAULT_COLORS}
        default["light_colors"] = {**default.get("light_colors", {}), **_DEFAULT_LIGHT_COLORS}


def user_agent(upstream_ua: str, version: str) -> str:
    """Append the AISOD 3A product token to an upstream User-Agent.

    The upstream token stays first: some providers allow-list or rate-limit on
    the ``HermesAgent/`` prefix, so replacing it could break requests.  RFC 9110
    product lists make the extra token safe.
    """
    return f"{upstream_ua} AISOD3A/{version}"


# The agent's self-description.  Upstream opens its default persona with
# HERMES_IDENTITY_LEAD; AISOD 3A swaps only that sentence and says plainly what
# it is built on.
HERMES_IDENTITY_LEAD = "You are Hermes Agent, built by Nous Research."
IDENTITY_LEAD = f"You are {PRODUCT_NAME}, an AI agent by AISOD Infrastructure PTY Ltd (aisod.tech), built on {UPSTREAM_NAME} by {UPSTREAM_AUTHOR}."


def brand_identity(text: str) -> str:
    """Swap upstream's identity lead sentence for the AISOD 3A one (no-op if absent)."""
    return text.replace(HERMES_IDENTITY_LEAD, IDENTITY_LEAD, 1)
