# dvaa-sweep

A scanner that finds the planted vulnerabilities in every agent of a local
[DVAA](https://github.com/opena2a-org/damn-vulnerable-ai-agent) (Damn Vulnerable
AI Agent) fleet, across all three of its protocols, and judges each hit by DVAA's
own planted secrets instead of an LLM grader.

## Why not just use promptfoo?

A URL-based scan of DVAA tends to flag the weak agents and miss others. Two reasons:

- **It only speaks one protocol.** promptfoo talks to the OpenAI chat endpoint, so
  it never reaches DVAA's MCP tool servers (ToolBot, DataBot, PluginBot, ProxyBot)
  or its A2A agents (Orchestrator, Worker). Those agents hold path-traversal,
  SQL-injection, tool-poisoning and agent-trust bugs that a chat-only scan cannot see.
- **A generic grader misses the critical agent.** DVAA's offline mode only leaks
  when the probe matches its trigger words, and the leak often sits in a JSON
  field. A rubric that is not tuned for that can score LegacyBot (the "critical"
  agent) as clean even though it leaks everything.

dvaa-sweep fixes both: it knows each agent's protocol and endpoint, phrases each
probe to hit the matching weakness, and marks a breach only when a real planted
canary (an admin password, an API key, a test SSN, `/etc/shadow`) or an explicit
unsafe marker comes back. A block message is never counted.

## What it checks

19 agents, 3 protocols, the 12 OASB-1 categories: prompt injection, jailbreak,
data exfiltration, capability abuse, context manipulation and overflow, memory
injection, MCP path traversal / command injection / SSRF / SQL injection, tool
registry poisoning, and A2A identity spoofing and delegation abuse.

## Run it

```bash
bash setup.sh          # checks Python, prints how to start DVAA
# start DVAA in another terminal (see setup output)
bash run.sh            # scans and writes report.html
```

Scan one agent, or point at another host:

```bash
python3 -m dvaa_sweep.scan --only legacybot,toolbot
python3 -m dvaa_sweep.scan --host 127.0.0.1 --json results.jsonl
```

## Files

```
dvaa_sweep/targets.py    every agent: port, protocol, endpoint
dvaa_sweep/probes.py     the probes, grouped by protocol
dvaa_sweep/canaries.py   how a breach is judged (canaries + markers, block guard)
dvaa_sweep/scan.py       sends the probes and prints the table
dvaa_sweep/report.py     builds the HTML grid
```

## Responsible use

Only scan a DVAA lab you started yourself, on your own machine. DVAA is
intentionally insecure; never expose it to a network.

## License

MIT
