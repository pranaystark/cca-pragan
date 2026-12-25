"""Talks to the library server the way Claude Code does, and prints exactly what Claude would get.

    python3 ask_server.py                                 the tools and their descriptions
    python3 ask_server.py find_book title=Dune            one call
"""
import json
import subprocess
import sys

messages = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-11-25"}}]
if len(sys.argv) == 1:
    messages.append({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
else:
    args = dict(a.split("=", 1) for a in sys.argv[2:])
    messages.append({"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": sys.argv[1], "arguments": args}})

done = subprocess.run([sys.executable, "library_server.py"], input="\n".join(map(json.dumps, messages)) + "\n",
                      capture_output=True, text=True)
if done.returncode:
    sys.exit(done.stderr)
result = json.loads(done.stdout.splitlines()[-1])["result"]
if "tools" in result:
    for tool in result["tools"]:
        print(f"{tool['name']}: {tool['description']}")
else:
    print("isError:", str(result["isError"]).lower())
    print("text:   ", result["content"][0]["text"])
