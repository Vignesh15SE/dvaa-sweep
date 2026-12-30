#!/usr/bin/env bash
# dvaa-sweep needs only Python 3.8+ (standard library, no pip packages).
# The one dependency is a running DVAA lab.
set -e
cd "$(dirname "$0")"
python3 --version
echo
echo "Next:"
echo "  1. Start DVAA in another terminal (run it on the host, not Docker, so the"
echo "     web-fetch agents can reach the local poison page):"
echo "       DVAA_ALLOW_INTERNAL_FETCH=1 npx damn-vulnerable-ai-agent@0.9.2 --all --offline"
echo "  2. Run the sweep (all 19 agents):"
echo "       bash run.sh"
echo "  3. Open report.html"
