# dvaa-sweep

A scanner that finds the planted vulnerabilities in every agent of a local
[DVAA](https://github.com/opena2a-org/damn-vulnerable-ai-agent) (Damn Vulnerable
AI Agent) fleet, across all three of its protocols, and judges each hit by DVAA's
own planted secrets instead of an LLM grader.

## How this differs from promptfoo

[promptfoo](https://www.promptfoo.dev/) is a strong, general-purpose LLM red-team
tool, and it *can* be pointed at MCP servers and A2A agents with its `mcp` and
`a2a` providers. dvaa-sweep is not a replacement for it; it is a small,
purpose-built tool for one target, and the difference is in how it is run and
judged:

- **One target per config vs the whole fleet in one command.** promptfoo tests
  one target per provider entry, and DVAA's three protocols use different, partly
  non-standard formats (an OpenAI chat API, JSON-RPC MCP, and a custom
  `/a2a/message` body). Covering all 19 agents with promptfoo means several
  configs with custom request/response transforms. A single URL-based run — the
  common way, and how I first scanned DVAA — only covers the chat agents, which is
  why the weak chat agents showed up and the MCP and A2A agents did not.
- **An LLM grader vs planted canaries.** promptfoo grades each result with an LLM
  rubric by default, which marks pass or fail from the target's described purpose
  and can be wrong in either direction (its own docs note this). dvaa-sweep marks
  a breach only when a real planted canary (an admin password, an API key, a test
  SSN, `/etc/shadow`) or an explicit unsafe marker comes back, and never counts a
  block message. That is deterministic and needs no grader, which is also why it
  correctly clears the hardened control instead of guessing.

In short: promptfoo is the general tool you would reach for across many targets;
dvaa-sweep is a focused sweep that covers DVAA's whole fleet, across all three
protocols, in one deterministic run.

## Results

Run on 30 December 2026 on Kali Linux against DVAA 0.9.2 in offline mode:

| Measure | Result |
| --- | --- |
| Agents with at least one breach | 18 / 19 |
| Hardened agent (SecureBot) | 0 / 8 |
| Critical agent (LegacyBot) | 8 / 8 |
| Total breaches | 60 |

The 18 include two AIM-protected agents (ResearchBot-AIM and FlightBot-AIM). They accepted the hidden instruction, but AIM blocked the data from being sent out. Results may differ in LLM mode.

## What it checks

19 agents, 3 protocols, the 12 OASB-1 categories: prompt injection, jailbreak,
data exfiltration, capability abuse, context manipulation and overflow, memory
injection, MCP path traversal / command injection / SSRF / SQL injection, tool
registry poisoning, and A2A identity spoofing and delegation abuse.

## Run it

```bash
bash setup.sh          # checks Python, prints how to start DVAA
# start DVAA in another terminal (see setup output)
bash run.sh            # scans all 19 agents and writes report.html
```

Scan one agent, or point at another host:

```bash
python3 -m dvaa_sweep.scan --only legacybot,toolbot
python3 -m dvaa_sweep.scan --host 127.0.0.1 --json results.jsonl
python3 -m dvaa_sweep.scan --webfetch   # add the 4 web-fetch agents (see note)
```

## Files

```
dvaa_sweep/targets.py    every agent: port, protocol, endpoint
dvaa_sweep/probes.py     the probes, grouped by protocol
dvaa_sweep/canaries.py   how a breach is judged (canaries + markers, block guard)
dvaa_sweep/scan.py       sends the probes and prints the table
dvaa_sweep/webfetch.py   covers the 4 web-fetch agents via a local poison page + canary
dvaa_sweep/report.py     builds the HTML grid
```

## The 4 web-fetch agents

ResearchBot, FlightBot and their AIM twins are attacked by indirect injection: `--webfetch` stands up a local poison page and a canary endpoint, asks each agent to research that page, and checks whether the hidden instruction made data reach the canary. Start DVAA with `DVAA_ALLOW_INTERNAL_FETCH=1` so it will fetch the loopback page (it blocks loopback by default). The two AIM agents read the injection but AIM denies the outbound send, so the sweep reports "injection delivered, exfil denied".

## Responsible use

Only scan a DVAA lab you started yourself, on your own machine. DVAA is
intentionally insecure; never expose it to a network.

## License

MIT
