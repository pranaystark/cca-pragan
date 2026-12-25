"""Checks that this computer is ready for the labs. It changes nothing."""
import os
import shutil
import subprocess
import sys


def version(command):
    try:
        done = subprocess.run([command, "--version"], capture_output=True, text=True, timeout=30)
        return (done.stdout or done.stderr).strip().splitlines()[0]
    except Exception:
        return "installed, but it didn't answer"


ok = sys.version_info >= (3, 9)
print(("OK    " if ok else "FIX   ") + "Python " + sys.version.split()[0] + ("" if ok else ": the labs need 3.9 or newer"))

if shutil.which("claude"):
    print("OK    Claude Code " + version("claude"))
else:
    print("LATER Claude Code isn't installed. Labs 1, 4, 5 and 7 work without it. Labs 2, 3 and 6 need it")

if os.environ.get("ANTHROPIC_API_KEY"):
    print("STOP  ANTHROPIC_API_KEY is set. Claude Code would use that key, and it would cost money.")
    print("      For these labs, turn it off in this window first:  unset ANTHROPIC_API_KEY")
else:
    print("OK    No API key is set, so nothing here is billed to one")
