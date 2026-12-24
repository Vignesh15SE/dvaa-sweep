#!/usr/bin/env bash
# dvaa-sweep needs only Python 3.8+ (standard library, no pip packages).
# The one dependency is a running DVAA lab.
set -e
cd "$(dirname "$0")"
python3 --version
echo
echo "Next:"
echo "  1. Start DVAA in another terminal, either:"
echo "       npx damn-vulnerable-ai-agent@0.9.2 --all"
echo "     or with Docker (agents on host ports too):"
echo "       docker run --rm -p 9000:9000 -p 7001-7021:7001-7021 opena2a/dvaa:0.9.2"
echo "  2. Run the sweep:"
echo "       bash run.sh"
echo "  3. Open report.html"
