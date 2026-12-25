"""Claude Code runs this each time it loads an instruction file. It adds one line to loaded.log."""
import json
import os
import sys

event = json.load(sys.stdin)
root = os.environ.get("CLAUDE_PROJECT_DIR", event["cwd"])
if event["file_path"].startswith(root):           # leave out your own files in ~/.claude
    why = {"session_start": "at the start", "path_glob_match": "path matched", "nested_traversal": "folder opened"}
    reason = event["load_reason"]
    with open(os.path.join(root, "loaded.log"), "a") as log:
        log.write(f"{why.get(reason, reason):<14}{os.path.relpath(event['file_path'], root)}\n")
