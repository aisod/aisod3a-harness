# AISOD 3A Harness

**The AI agent harness from [AISOD](https://3a.aisod.tech), built for Africa.**

AISOD 3A is a fork of **[Hermes Agent](https://github.com/NousResearch/hermes-agent) by
[Nous Research](https://nousresearch.com)**, the open-source (MIT) self-improving agent. We keep everything
Hermes does (the learning loop, skills, memory, MCP, tools, the TUI, the messaging gateway, cron) and
take it further for African users: African languages, WhatsApp first, low-bandwidth and offline use,
the African Corpus, and 3A model routing. See [AISOD.md](AISOD.md) for the roadmap and how this fork
tracks upstream.

> We name what we build on. AISOD 3A Harness is Hermes Agent by Nous Research, re-branded and
> extended by AISOD. All credit for the core agent goes to Nous Research and the Hermes contributors;
> the MIT licence and copyright notice are kept in [LICENSE](LICENSE).

- Website: <https://3a.aisod.tech>
- Source: <https://github.com/aisod/aisod3a-harness>
- Upstream: <https://github.com/NousResearch/hermes-agent> (current base: **v0.23.5**)
- Documentation: AISOD-hosted docs are not published yet. Until they are, the upstream
  [Hermes Agent docs](https://hermes-agent.nousresearch.com/docs/) apply to everything below; read
  `hermes` there as `aisod3a`.

---

## Install (from source)

AISOD 3A does not have its own one-line installer yet. The upstream one-liners
(`curl … hermes-agent.nousresearch.com/install.sh`) install **upstream Hermes**, not this fork.

### Windows (PowerShell)

```powershell
git clone https://github.com/aisod/aisod3a-harness.git
cd aisod3a-harness
.\setup-aisod3a.ps1
.\activate.ps1
```

### Linux, macOS, WSL2, Termux

```bash
git clone https://github.com/aisod/aisod3a-harness.git
cd aisod3a-harness
./setup-aisod3a.sh
source ./activate
```

`setup-aisod3a.*` are thin wrappers around the upstream `setup-hermes.*` scripts: they set up Python 3.14,
Node.js and all dependencies with the upstream package manager (PM).

Plain virtual environment (developers):

```bash
uv venv --python 3.14 && uv sync --extra mcp --group dev
```

## Use

```bash
aisod3a              # start chatting (classic CLI)
aisod3a --tui        # full-screen TUI
aisod3a setup        # configure a model provider and tools
aisod3a model        # pick a provider and model
aisod3a mcp list     # MCP servers
aisod3a skills list  # skills
aisod3a --version
```

`hermes` keeps working as an alias for `aisod3a`, so every upstream guide, script and habit still works.

## What AISOD 3A changes

This fork brands the skin, not the skeleton:

| Changed (what you see) | Unchanged (so upstream merges stay easy) |
| --- | --- |
| Product name, banner, welcome text, `--version`, help text | Python packages `hermes_cli`, `agent`, `tools`, `hermes_*` |
| Primary command `aisod3a` (+ `aisod3a-acp`) | `hermes`, `hermes-agent`, `hermes-acp` commands (aliases) |
| Agent self-description ("You are AISOD 3A … built on Hermes Agent by Nous Research") | Config folder (`~/.hermes`, `%LOCALAPPDATA%\hermes`), `HERMES_*` env vars |
| `setup-aisod3a.*` installer wrappers | Python distribution name `hermes-agent` |
| `AISOD3A/<version>` token added to generic User-Agents | Provider defaults, updater, telemetry settings (owner decisions, see AISOD.md) |

The AISOD identity lives in one module, [`hermes_cli/aisod_brand.py`](hermes_cli/aisod_brand.py); upstream
files only carry small hooks into it. The full list is in [AISOD.md](AISOD.md).

## Features (from Hermes Agent)

- **A real terminal interface**: TUI with multiline editing, slash-command autocomplete, history,
  interrupt-and-redirect and streaming tool output.
- **Lives where you do**: WhatsApp, Telegram, Discord, Slack, Signal and more from a single gateway process.
- **A closed learning loop**: agent-curated memory, autonomous skill creation, skills that improve with use,
  full-text session search.
- **Scheduled automations**: built-in cron with delivery to any platform.
- **Delegates and parallelises**: isolated subagents and tool-calling Python scripts.
- **Runs anywhere**: local, Docker, SSH, Modal, Daytona and Vercel Sandbox terminal backends.
- **Any model**: OpenRouter, OpenAI, Anthropic, local endpoints and many other providers; switch with
  `aisod3a model`.
- **MCP and skills**: connect MCP servers, install skills from the hub, write your own.

## Contributing

Changes to the core agent are best sent upstream to
[NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) so everyone benefits; this fork
merges upstream regularly. AISOD-specific work (African languages, WhatsApp-first, offline, the African
Corpus, 3A routing) belongs here. Read [AISOD.md](AISOD.md) first; upstream's
[CONTRIBUTING.md](CONTRIBUTING.md) and [AGENTS.md](AGENTS.md) still describe the codebase.

## Licence

MIT. Hermes Agent is Copyright (c) 2025 Nous Research; AISOD modifications are Copyright (c) 2026 AISOD.
See [LICENSE](LICENSE).
