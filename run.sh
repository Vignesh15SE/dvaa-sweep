#!/usr/bin/env bash
# Scan a running DVAA fleet and build the HTML report.
# Start DVAA first:  npx damn-vulnerable-ai-agent@0.9.2   (or docker, see README)
set -e
cd "$(dirname "$0")"
python3 -m dvaa_sweep.scan --json results.jsonl "$@"
python3 -m dvaa_sweep.report results.jsonl report.html
echo "Open report.html in a browser."
