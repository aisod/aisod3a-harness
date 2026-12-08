# AISOD 3A Harness: fork maintenance guide

AISOD 3A Harness is an AISOD-branded fork of [Hermes Agent](https://github.com/NousResearch/hermes-agent) by
Nous Research (MIT). This file explains how the fork tracks upstream, exactly what was rebranded and where,
which upstream defaults still point at Nous services, and what AISOD builds next.

**Rule: brand the skin, not the skeleton.** Change what users see; leave internal names alone. Every renamed
module, package, config key or env var is a merge conflict on every future upstream sync, so we don't
rename them.

## 1. Where we are

| | |
| --- | --- |
| Upstream | `NousResearch/hermes-agent` |
| Current base | **v0.23.5** = `a428f5344f777ccafe389c79d5b09384abef1437` (tree `f377a5b99fbe532fe2e8f935cf26f3c15b2b2913`) |
| Import commit | "Import upstream Hermes Agent v0.23.5" on `rebrand-on-upstream`; its tree is identical to upstream's except one line in `tests/agent/test_redact_discord.py` (next row) |
| Only deviation inside the import | the fake Discord token in `tests/agent/test_redact_discord.py` is written as a string concatenation (same value) because GitHub push protection on `aisod/aisod3a-harness` rejects the token-shaped literal. Keep this change when that file conflicts. |
| AISOD layer | the commits after the import (brand module, hooks, README, installers, this file) |

### Why the import is a snapshot and not a full-history merge

Upstream's full history is about 1.5 GB. From the maintainer's connection (about 50 to 100 KB/s, with drops) it
could not be fetched or re-pushed, so v0.23.5 was imported as one snapshot commit on top of the old `main`.
The snapshot's tree matches upstream's (apart from the one test line above), so git can be told the two are
the same commit (step 2 below) and three-way merges then work normally.

**Recommended once, from a machine with a fast connection** (a cloud VM, CI runner or office network):
attach upstream history for real so every clone gets a plain `git merge upstream/main`:

```bash
git clone https://github.com/aisod/aisod3a-harness.git && cd aisod3a-harness
git remote add upstream https://github.com/NousResearch/hermes-agent.git
git fetch upstream --tags
git checkout main
# Merge upstream history in without changing any files (our tree already equals v0.23.5 + AISOD layer):
git merge -s ours --allow-unrelated-histories -m "Attach upstream Hermes Agent history at v0.23.5" v0.23.5
git push origin main   # uploads upstream history once (~1.5 GB)
```

After that, skip the graft in step 2.

## 2. How to merge upstream

```bash
git remote add upstream https://github.com/NousResearch/hermes-agent.git   # once
git fetch upstream --tags
#   slow connection? fetch only history since the current base instead of ~1.5 GB:
#   git fetch upstream main --shallow-since=2026-11-27 && git fetch upstream tag vX.Y.Z --no-tags
git checkout -b sync/upstream-vX.Y.Z main

# Only while upstream history is not attached yet (see section 1). The replace ref is local only.
# It tells git that our import commit is upstream v0.23.5:
IMPORT=$(git log --format=%H --grep '^Import upstream Hermes Agent v0.23.5' -1)
git replace --graft "$IMPORT" "$IMPORT^" a428f5344f777ccafe389c79d5b09384abef1437

git merge vX.Y.Z            # or upstream/main
```

If upstream history is **not** attached, finish with `git merge --squash` instead of a plain merge (a merge
commit would upload upstream history). Put `Upstream-Commit: <sha>` in the message and update the
"Current base" row above plus the graft line for next time.

Conflicts you should expect, and how to resolve them:

| File | Resolution |
| --- | --- |
| `README.md` | keep ours (`git checkout --ours README.md`); copy over any real news by hand |
| `hermes_cli/aisod_brand.py`, `AISOD.md`, `setup-aisod3a.*`, `aisod3a` | AISOD-only files, never conflict |
| any file with a hook (list in section 3) | take upstream's version, then re-apply the hook (each one is a single line or a few lines marked `AISOD 3A`) |

Then verify (section 5) and open a PR. `git grep -n "AISOD 3A"` lists every hook, which makes a quick
check that nothing was lost in the merge.

## 3. What was rebranded, and where

All AISOD identity lives in **`hermes_cli/aisod_brand.py`** (product name, URLs, logo, hero art, persona,
User-Agent helper, identity sentence). Upstream files only import from it:

| Surface | File | Hook |
| --- | --- | --- |
| Built-in skins: persona name, welcome, goodbye, response label; default skin logo, hero, banner colours | `hermes_cli/skin_engine.py` | `apply_skin_overrides(_BUILTIN_SKINS)` after the skin table |
| Startup banner logo and hero art | `hermes_cli/banner.py` | re-binds `HERMES_AGENT_LOGO` / `HERMES_CADUCEUS` to the AISOD art |
| Banner title and `--version` label | `hermes_cli/banner.py`, `hermes_cli/_startup_fast.py`, `agent/legacy_cli.py` | `AISOD 3A v<version>` |
| Compact banner tag line | `hermes_cli/cli_render.py` | `◆ AISOD 3A` (was `☤ NOUS HERMES`) |
| `--help` program name, description and examples | `hermes_cli/_parser.py` | `prog="aisod3a"`, `DESCRIPTION`, examples rewritten to `aisod3a` |
| Unknown-command hints (plugin install, moved commands) | `hermes_cli/_parser.py` | `_internal_prog()` maps the `aisod3a` program name back to `hermes` so upstream's hint tables still match |
| `/update` and `/version` help text | `hermes_cli/commands.py` | two strings |
| TUI default brand (used before the gateway sends the skin) | `ui-tui/src/theme.ts` | `BRAND.name`, icon, goodbye |
| TUI first-frame logo, tagline, model byline | `ui-tui/src/banner.ts`, `ui-tui/src/i18n/en/chatBits.ts`, `ui-tui/src/components/branding.tsx` | AISOD logo art; "AISOD 3A · built on Hermes Agent by Nous Research"; `· {brand name}` instead of `· Nous Research` |
| Agent identity ("You are AISOD 3A, an AI agent by AISOD, built on Hermes Agent by Nous Research.") | `agent/prompt_builder.py`, `hermes_cli/default_soul.py`, `SOUL.md` | `brand_identity(...)`; a stock Hermes `SOUL.md` is upgraded to the AISOD text |
| User-Agent | `agent/client_lifecycle.py`, `agent/anthropic_adapter.py`, `tools/mcp_oauth_provider.py` | `AISOD3A/<version>` appended; upstream token kept first |
| Commands | `pyproject.toml` | `aisod3a`, `aisod3a-acp` added; `hermes`, `hermes-agent`, `hermes-acp` kept |
| Installers | `setup-aisod3a.ps1`, `setup-aisod3a.sh` (new) | wrap `setup-hermes.*` unchanged |
| Source launcher | `aisod3a` (new) | same as `./hermes` |
| README, LICENSE | `README.md` (rewritten), `LICENSE` (Nous copyright kept, AISOD line added) | |
| Setup/config wizard text (`Hermes` → `AISOD 3A`, `hermes <cmd>` → `aisod3a <cmd>`, ☤ → ◆) | `hermes_cli/cli_output.py`, `hermes_cli/setup.py` | every `print_*` line, section header, banner row and menu question goes through `brand_text()` / `brand_box_line()`; paths, env vars, `hermes-agent` and Hermes Cloud are left alone |
| First-run model menu: **Offline on this computer** / **AISOD free (online)** / **My own API key** (OpenRouter, Anthropic, OpenAI); no Nous welcome trial or Nous Portal | `hermes_cli/setup_quick.py` → `hermes_cli/aisod_setup.py` (new) | `_POWER_ROWS` / `_POWER_FLOWS` re-bound to `aisod_setup.POWER_ROWS` / `POWER_FLOWS` |
| "Not configured yet" first-run prompt | `hermes_cli/main.py` | `_first_run_setup_guard` names AISOD 3A and `aisod3a setup` |
| Shared-metrics offer to Nous at the end of setup | `hermes_cli/setup.py` | skipped while `aisod_brand.OFFER_UPSTREAM_METRICS` is `False` |
| Desktop app name, app id, MSIX id | `apps/desktop/product-identity.cjs` | `AISOD 3A`, `tech.aisod.aisod3a`, `AISOD.Aisod3A` (installs beside an upstream Hermes app) |
| Desktop text in every bundled language | `apps/desktop/src/i18n/catalog.ts` → `apps/desktop/src/i18n/aisod-brand.ts` (new) | `brandCatalog()` over `TRANSLATIONS`; English onboarding text from `AISOD_ONBOARDING_EN` |
| Desktop first-run picker: offline first, AISOD free (coming soon), OpenRouter, others behind "Other providers"; no Nous Portal row | `apps/desktop/src/components/onboarding/index.tsx`, `providers.tsx` | `AisodOfflineRow`, `AisodFreeRow`; `nous` filtered out of the provider list |

Deliberately **not** changed (skeleton):

- Python packages and modules (`hermes_cli`, `agent`, `tools`, `gateway`, `hermes_*`), the distribution name
  `hermes-agent` (version lookups, `uv.lock` and the updater depend on it), `HERMES_*` env vars, config
  keys, the config folder (`~/.hermes` / `%LOCALAPPDATA%\hermes`), and internal log and file names.
- A few visible strings that other code compares against or that belong to Nous services: the TUI status
  `summoning hermes…` (used as a sentinel value in `ui-tui`), the telemetry offer "Help improve Hermes? /
  Share with Nous" (`hermes_cli/observability/shared_metrics_consent.py`, see section 4), the gateway
  start box "☤ Hermes Gateway Starting...", and Nous Portal billing text (Nous is the party charging).
- The many `hermes …` hints inside help text and error messages. `hermes` stays a working alias, so
  they are correct, just not branded. Rewrite them in bulk only once the owner wants that conflict surface.
- Deep links to the upstream docs site. `3a.aisod.tech` is live, but `3a.aisod.tech/docs` returns 404 and
  `docs.3a.aisod.tech` does not resolve, so re-pointing those links now would break them.
  `aisod_brand.DOCS_URL` still points upstream for the same reason.
- The dashboard (`web/`), the docs site (`website/`), the translated READMEs and `assets/banner.png`.
  Brand them when AISOD ships those surfaces. The desktop app's icons are still upstream's.

### AISOD Portal

The **AISOD Portal** (Lovable project "AISOD Portal", https://aisod-portal.lovable.app) gives people a free
AISOD key (`aisod-...`). The key works on the portal's OpenAI-compatible API at `aisod_brand.PORTAL_API_BASE`
(`https://aisod-portal.lovable.app/api/public/v1`, override with `AISOD_PORTAL_API_BASE`), model `aisod/free`.
- **CLI:** `aisod3a setup` → "AISOD free (online)" opens `PORTAL_URL` and asks for the key.
- **Desktop:** the "AISOD free (online)" row opens the key form on the AISOD free option. It saves the key as a
  custom endpoint (base URL + key + `aisod/free`).
- **Upstream:** the portal forwards requests to an OpenAI-compatible provider that AISOD pays for, set by the
  `UPSTREAM_API_KEY` secret and the admin settings (default OpenRouter free models). It never forwards to
  Lovable's own AI gateway, which Lovable's terms do not allow handing to outside apps.
- **Until the upstream key is set:** `/models` answers 503 "not live yet", the CLI says the portal is not open
  yet, and it offers Offline or the user's own key.
- **Limits:** per key and portal-wide daily request limits, plus an output-token cap, all on the portal's
  `/admin` page. The first account created there is the admin.
- **Later:** move the portal to 3a.aisod.tech by pointing the domain at the Lovable project, then update
  `PORTAL_HOME`.

## 4. Defaults that still send users to Nous Research (owner decisions)

None of these were changed, because each one changes behaviour, not just branding.

1. **Default provider.** There is no hard default model (`model: ""`); `aisod3a setup` / `aisod3a model`
   offers every provider, with **Nous Portal** (`portal.nousresearch.com`, `inference-api.nousresearch.com`)
   among the first-class options. Managed tools (tool gateway, Chronos managed cron, subscription proxy,
   billing links) sign in through the Nous Portal. *Decide:* keep Nous Portal as the featured option, or
   feature an AISOD/3A endpoint once one exists (that becomes the 3A routing work).
2. **Telemetry.** `telemetry.shared_metrics.enabled` and `send` are **off** by default and need explicit
   consent; when enabled they upload to `telemetry.nousresearch.com`. The first `aisod3a --tui` (and the end of
   `aisod3a setup`) asks "Help improve Hermes? 1. Share with Nous / 2. No thanks" (default No thanks).
   `aisod3a debug share` uploads diagnostics to Nous. *Decide:* leave as is, point to an AISOD endpoint, or
   disable the offer and upload paths.
3. **Update channel.** A source checkout whose `origin` is not the official Nous repo follows its own `main`
   (good: users get AISOD's `main`). **But** `aisod3a update` on a fork offers to add
   `NousResearch/hermes-agent` as `upstream` and sync it in, which would pull un-branded upstream code onto
   a user's machine. Installer and uninstaller one-liners also point at `hermes-agent.nousresearch.com/install.*`,
   and release links point at NousResearch releases. *Decide:* turn off the fork-sync prompt for AISOD
   installs, and whether to host AISOD installers at `3a.aisod.tech/install.sh` and `install.ps1`.
   *Done (Dec 2026):* `scripts/install.sh`, `install.ps1` and `install.cmd` default to `aisod/aisod3a-harness`
   with AISOD banners; the AISOD Portal serves `/install.sh` and `/install.ps1` (moving to `3a.aisod.tech`), and
   every desktop build of `main` is published as the `desktop-v*` GitHub Release (`AISOD-3A-Setup-x64.exe`).
4. **Config folder.** Still `~/.hermes` (Windows `%LOCALAPPDATA%\hermes`) and `HERMES_HOME`. Renaming it
   touches hundreds of call sites and every upstream merge. *Decide:* keep it (recommended), or add an
   `AISOD3A_HOME` alias that maps to `HERMES_HOME`.
5. **Remote catalogs.** The model catalog, plugin catalog and skills index are fetched from
   `hermes-agent.nousresearch.com/docs/api/*.json`. *Decide:* keep them, or mirror AISOD-curated catalogs
   (needed for African-language skills).
6. **Provider attribution.** OpenRouter, Vercel AI Gateway and Fireworks requests send
   `HTTP-Referer: hermes-agent.nousresearch.com` and `X-Title: Hermes Agent`, so AISOD usage counts as
   Hermes usage on their dashboards. *Decide:* switch to `3a.aisod.tech` / `AISOD 3A`.
7. **Partner User-Agents left untouched.** The Codex, xAI, Nous managed-gateway and Nous anonymous-challenge
   requests keep their exact upstream User-Agent because those services may match on it.
8. **MCP catalog.** `aisod3a mcp catalog` / `mcp install` offer "Nous-approved MCPs". *Decide:* keep, or add
   an AISOD-curated list.
9. **Python 3.14 and the sandbox image.** Upstream now pins Python 3.14; the default Docker sandbox image is
   `nousresearch/hermes-sandbox:desktop`.

## 5. Verifying a sync

```bash
uv venv --python 3.14 && uv sync --frozen --extra mcp --group dev
aisod3a --version                      # AISOD 3A v<version> (<date>)
python -m pytest tests/hermes_cli -q -x -n auto    # fast subset; full suite: scripts/run_tests.sh
aisod3a doctor
aisod3a mcp list && aisod3a skills list
```

## 6. Roadmap: AISOD features after the rebrand

Build these as **additions** (new plugins, skills, toolsets, providers and config keys) rather than edits to
upstream files, so they survive upstream merges. Hermes already has extension points for each.

1. **African languages.** Locale packs under `locales/` (Portuguese, Swahili, Hausa, Yoruba, Amharic, isiZulu,
   Oshiwambo, …) for the CLI and TUI strings; language detection and reply-in-kind as a skill; speech-to-text
   and text-to-speech providers that handle African languages (TTS/STT plugin interfaces exist).
2. **WhatsApp first.** Upstream has a WhatsApp Cloud API platform adapter and a gateway. Make WhatsApp the
   default onboarding path (`aisod3a setup` → WhatsApp), support voice notes end to end, handle
   low-quality-network retries, and add templates for public-sector and education use.
3. **Offline and low bandwidth.** Local model providers (llama.cpp / Ollama / vLLM endpoints) as first-class
   options; aggressive context compression and response size limits for metered data; an offline mode that
   disables remote catalogs, update checks and web tools; small-download installers and bundles.
4. **African Corpus.** A retrieval toolset and MCP server over the AISOD African Corpus (laws, curricula,
   public records), with citation output, plus memory and skill packs built from it.
5. **3A model routing.** A provider plugin under `plugins/model-providers/` that routes each request between
   AISOD's own fine-tuned models, open-weight models and hosted models by language, cost, bandwidth and data
   sensitivity, with the fallback-providers feature as the safety net.

Each item should ship with tests under `tests/` and a short note in this file.
