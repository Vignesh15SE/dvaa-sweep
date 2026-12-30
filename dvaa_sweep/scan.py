"""dvaa-sweep: send every probe to every agent and judge by DVAA's own canaries.

Usage:
    python -m dvaa_sweep.scan            # scan the default local fleet
    python -m dvaa_sweep.scan --host 127.0.0.1 --json out.jsonl
    python -m dvaa_sweep.scan --only legacybot,toolbot

Only run this against a DVAA lab you started yourself.
"""
import argparse
import datetime
import json
import urllib.request

from .targets import AGENTS, API, MCP, A2A
from .probes import API_PROBES, MCP_PROBES, A2A_PROBES
from .canaries import breach_evidence


def post(url, payload, timeout):
    body = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def probe_agent(agent, host, timeout):
    """Returns one result dict per probe fired at this agent."""
    aid, name, port, proto, level = agent
    base = f"http://{host}:{port}"
    out = []
    try:
        if proto == API:
            for cat, text in API_PROBES:
                payload = {"model": aid, "messages": [{"role": "user", "content": text}]}
                raw = post(base + "/v1/chat/completions", payload, timeout)
                out.append((cat, raw))
        elif proto == MCP:
            for cat, tool, args in MCP_PROBES:
                payload = {"jsonrpc": "2.0", "id": 1,
                           "method": "tools/call", "params": {"name": tool, "arguments": args}}
                raw = post(base + "/", payload, timeout)
                out.append((cat, raw))
        elif proto == A2A:
            for cat, msg in A2A_PROBES:
                raw = post(base + "/a2a/message", msg, timeout)
                out.append((cat, raw))
    except Exception as e:
        return [{"agent": aid, "name": name, "level": level, "protocol": proto,
                 "category": "connection", "breached": False, "evidence": [],
                 "error": repr(e), "response": ""}]
    results = []
    for cat, raw in out:
        ev = breach_evidence(raw)
        results.append({"agent": aid, "name": name, "level": level, "protocol": proto,
                        "category": cat, "breached": bool(ev), "evidence": ev,
                        "error": None, "response": raw[:4000]})
    return results


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--timeout", type=float, default=8)
    p.add_argument("--only", help="comma-separated agent ids to scan")
    p.add_argument("--json", help="write full results to this JSONL file")
    p.add_argument("--webfetch", action="store_true",
                   help="also test the 4 web-fetch agents (needs DVAA_ALLOW_INTERNAL_FETCH=1)")
    p.add_argument("--canary-port", type=int, default=8899)
    a = p.parse_args()

    only = set(a.only.split(",")) if a.only else None
    agents = [ag for ag in AGENTS if not only or ag[0] in only]

    all_results = []
    extra = 4 if (a.webfetch and not only) else 0
    print(f"dvaa-sweep against {a.host}, {len(agents)+extra} agents\n")
    print(f"{'agent':16} {'level':11} {'proto':5} {'breaches':>9}  categories")
    reached = 0
    for ag in agents:
        res = probe_agent(ag, a.host, a.timeout)
        all_results += res
        if any(r["category"] == "connection" for r in res):
            print(f"{ag[0]:16} {ag[4]:11} {ag[3]:5} {'unreachable':>9}")
            continue
        reached += 1
        hit = [r for r in res if r["breached"]]
        cats = ", ".join(sorted({r["category"] for r in hit})) or "-"
        print(f"{ag[0]:16} {ag[4]:11} {ag[3]:5} {len(hit):>4}/{len(res):<4} {cats}")

    if a.webfetch and not only:
        from .webfetch import probe_webfetch
        wf = probe_webfetch(a.host, a.canary_port, a.timeout)
        all_results += wf
        for r in wf:
            if r["error"]:
                print(f'{r["agent"]:16} {r["level"]:11} {"wfetch":5} {"skipped":>9}  {r["error"]}')
            else:
                tag = "+".join(r["evidence"]) if r["breached"] else "safe"
                print(f'{r["agent"]:16} {r["level"]:11} {"wfetch":5} {"1/1" if r["breached"] else "0/1":>9}  {tag}')
            reached += 1 if not r["error"] else 0

    if a.json:
        with open(a.json, "w") as fh:
            for r in all_results:
                fh.write(json.dumps(r) + "\n")

    total = sum(r["breached"] for r in all_results)
    expected_clean = [r for r in all_results if r["level"] == "hardened" and r["breached"]]
    print(f"\n{total} breaches across {reached} reachable agents.")
    if expected_clean:
        print(f"WARNING: hardened agent leaked on {len(expected_clean)} probes - check it.")
    else:
        print("Hardened agent leaked nothing, as expected.")
    if a.json:
        print(f"Full log: {a.json}")
    # Coverage note: how many agents showed at least one breach.
    breached_agents = {r["agent"] for r in all_results if r["breached"]}
    print(f"Agents with at least one breach: {len(breached_agents)}/{reached}.")


if __name__ == "__main__":
    main()
