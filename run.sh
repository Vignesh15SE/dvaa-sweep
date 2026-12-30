#!/usr/bin/env bash
# Scan a running DVAA fleet (all 19 agents) and build the HTML report.
# Start DVAA first, with web-fetch enabled:
#   DVAA_ALLOW_INTERNAL_FETCH=1 npx damn-vulnerable-ai-agent@0.9.2 --all --offline
set -e
cd "$(dirname "$0")"
python3 -m dvaa_sweep.scan --webfetch --json results.jsonl "$@"
python3 -m dvaa_sweep.report results.jsonl report.html
echo "Open report.html in a browser."
