#!/usr/bin/env bash
# ============================================================================
# AISOD 3A Harness setup (Linux / macOS / WSL / Termux)
# ============================================================================
# Thin AISOD-branded wrapper around the upstream Hermes Agent installer
# (setup-hermes.sh). All the real work stays upstream so merges stay easy;
# this script only adds the AISOD 3A identity and next-step hints.
# Usage:  ./setup-aisod3a.sh [same arguments as setup-hermes.sh]
# ============================================================================
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

printf '\n\033[1;34mAISOD 3A Harness Setup\033[0m\n'
printf '\033[2mBuilt on Hermes Agent by Nous Research (MIT) - https://3a.aisod.tech\033[0m\n\n'

"$here/setup-hermes.sh" "$@"

printf '\n\033[1;34mAISOD 3A is ready.\033[0m The primary command is `aisod3a`; `hermes` keeps working as an alias.\n'
echo "  aisod3a setup     # configure a model provider"
echo "  aisod3a           # start chatting"
echo "  aisod3a --tui     # the full-screen TUI"
echo "Docs: https://3a.aisod.tech (docs: https://hermes-agent.nousresearch.com/docs)"
echo ""
