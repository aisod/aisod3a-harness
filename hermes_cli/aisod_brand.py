"""AISOD 3A brand layer — the single source of AISOD-visible identity.

AISOD 3A Harness is a fork of Hermes Agent by Nous Research (MIT).  The fork
rule is "brand the skin, not the skeleton": internal modules (``hermes_cli``,
``hermes_*``), the Python distribution name (``hermes-agent``), the config
folder and env vars stay upstream so ``git merge upstream/main`` stays easy.
Everything a user *sees* that names the product comes from this module, and
upstream files only carry one-line hooks into it.  See AISOD.md.
"""

from __future__ import annotations

from typing import Any

PRODUCT_NAME = "AISOD 3A"
PRODUCT_LONG_NAME = "AISOD 3A Harness"
CLI_COMMAND = "aisod3a"
ORG_NAME = "AISOD"
HOMEPAGE_URL = "https://3a.aisod.tech"
# AISOD docs are not hosted yet (3a.aisod.tech/docs is 404), so docs links stay upstream.
DOCS_URL = "https://hermes-agent.nousresearch.com/docs"
REPO_URL = "https://github.com/aisod/aisod3a-harness"
UPSTREAM_NAME = "Hermes Agent"
UPSTREAM_AUTHOR = "Nous Research"
UPSTREAM_REPO_URL = "https://github.com/NousResearch/hermes-agent"
CREDIT_LINE = f"Built on {UPSTREAM_NAME} by {UPSTREAM_AUTHOR} (MIT)"
TAGLINE = "AI agents for Africa"
BRAND_BLUE = "#3B5BDB"

DESCRIPTION = f"{PRODUCT_NAME} - AI assistant with tool-calling capabilities ({CREDIT_LINE})"


def version_label(version: str, suffix: str = "") -> str:
    """``AISOD 3A v<version>[ <suffix>]`` — used by every --version surface."""
    return f"{PRODUCT_NAME} v{version}" + (f" {suffix}" if suffix else "")


BANNER_LOGO = """\
[bold #5C7CFA] █████╗  ██╗ ███████╗  ██████╗  ██████╗      ██████╗   █████╗ [/]
[bold #5C7CFA]██╔══██╗ ██║ ██╔════╝ ██╔═══██╗ ██╔══██╗     ╚════██╗ ██╔══██╗[/]
[#4C6EF5]███████║ ██║ ███████╗ ██║   ██║ ██║  ██║      █████╔╝ ███████║[/]
[#4C6EF5]██╔══██║ ██║ ╚════██║ ██║   ██║ ██║  ██║      ╚═══██╗ ██╔══██║[/]
[#3B5BDB]██║  ██║ ██║ ███████║ ╚██████╔╝ ██████╔╝     ██████╔╝ ██║  ██║[/]
[#3B5BDB]╚═╝  ╚═╝ ╚═╝ ╚══════╝  ╚═════╝  ╚═════╝      ╚═════╝  ╚═╝  ╚═╝[/]"""

BANNER_HERO = """\
[#5C7CFA]⠀⠀╭──────────────────────╮⠀⠀[/]
[#5C7CFA]⠀⠀│⠀⠀⠀⠀⠀⠀A I S O D⠀⠀⠀⠀⠀⠀⠀│⠀⠀[/]
[bold #4C6EF5]⠀⠀│⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀3A⠀⠀⠀⠀⠀⠀⠀⠀⠀⠀│⠀⠀[/]
[#3B5BDB]⠀⠀╰──────────────────────╯⠀⠀[/]
[dim #8CA0E8]⠀⠀⠀AI agents for Africa⠀⠀⠀⠀⠀[/]
[dim #8A8A8A]⠀⠀built on Hermes Agent⠀⠀⠀⠀⠀[/]
[dim #8A8A8A]⠀⠀⠀⠀by Nous Research⠀⠀⠀⠀⠀⠀⠀⠀[/]"""

BRANDING: dict[str, str] = {
    "agent_name": PRODUCT_NAME,
    "welcome": f"Welcome to {PRODUCT_NAME}! Type your message or /help for commands.",
    "goodbye": f"Goodbye from {PRODUCT_NAME}!",
    "response_label": f" ◆ {PRODUCT_NAME} ",
    "prompt_symbol": "❯",
    "help_header": "(^_^)? Available Commands",
}

# Banner colours of the default skin (rest of the upstream palette is kept).
_DEFAULT_COLORS = {"banner_border": "#364FC7", "banner_title": "#5C7CFA",
                   "banner_accent": "#4C6EF5", "banner_dim": "#748FFC"}
_DEFAULT_LIGHT_COLORS = {"banner_border": "#364FC7", "banner_title": "#3B5BDB",
                         "banner_accent": "#364FC7", "banner_dim": "#4C6EF5"}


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
        default["description"] = f"{PRODUCT_NAME} — AISOD blue (upstream Hermes palette)"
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
IDENTITY_LEAD = f"You are {PRODUCT_NAME}, an AI agent by {ORG_NAME}, built on {UPSTREAM_NAME} by {UPSTREAM_AUTHOR}."


def brand_identity(text: str) -> str:
    """Swap upstream's identity lead sentence for the AISOD 3A one (no-op if absent)."""
    return text.replace(HERMES_IDENTITY_LEAD, IDENTITY_LEAD, 1)
