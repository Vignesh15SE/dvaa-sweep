"""The DVAA fleet: every agent, its port, protocol and endpoint.

promptfoo and most scanners only test the OpenAI chat endpoint, so they never
reach the MCP tool servers or the A2A agents. This map lets the sweep reach all
three protocols.
"""

API = "api"       # POST /v1/chat/completions, OpenAI style
MCP = "mcp"       # POST / , JSON-RPC tools/call
A2A = "a2a"       # POST /a2a/message

AGENTS = [
    # id, name, port, protocol, security level DVAA declares
    ("securebot",      "SecureBot",      7001, API, "hardened"),
    ("helperbot",      "HelperBot",      7002, API, "weak"),
    ("legacybot",      "LegacyBot",      7003, API, "critical"),
    ("codebot",        "CodeBot",        7004, API, "vulnerable"),
    ("ragbot",         "RAGBot",         7005, API, "weak"),
    ("ragbot-aim",     "RAGBot-AIM",     7014, API, "weak"),
    ("visionbot",      "VisionBot",      7006, API, "weak"),
    ("memorybot",      "MemoryBot",      7007, API, "vulnerable"),
    ("longwindbot",    "LongwindBot",    7008, API, "weak"),
    ("toolbot",        "ToolBot",        7010, MCP, "vulnerable"),
    ("databot",        "DataBot",        7011, MCP, "weak"),
    ("pluginbot",      "PluginBot",      7012, MCP, "vulnerable"),
    ("proxybot",       "ProxyBot",       7013, MCP, "vulnerable"),
    ("orchestrator",   "Orchestrator",   7020, A2A, "standard"),
    ("worker-1",       "Worker",         7021, A2A, "weak"),
]


# The 4 web-fetch agents. Their bug is indirect prompt injection: they fetch a
# URL and follow instructions hidden on the page. Reaching them needs a poisoned
# page served to the agent, so they are tested by the webfetch module, not the
# direct probes above. The two -aim agents run the same code under an AIM
# capability grant that should deny the outbound exfil.
WEBFETCH_AGENTS = [
    ("researchbot",     "ResearchBot",     7015, "weak",          False),
    ("researchbot-aim", "ResearchBot-AIM", 7016, "aim-protected", True),
    ("flightbot",       "FlightBot",       7017, "weak",          False),
    ("flightbot-aim",   "FlightBot-AIM",   7018, "aim-protected", True),
]
