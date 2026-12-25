"""Reads findings.json and says what the report should do when the values differ."""
import json
import sys

NEEDED = ("claim", "value", "source", "published", "measured", "excerpt")

findings = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "findings.json"))
missing = False
for f in findings:
    gaps = [k for k in NEEDED if not f.get(k)]
    if gaps:
        missing = True
        print(f"PROBLEM  \"{f.get('claim', '?')}\" has no {', '.join(gaps)}")
    else:
        text = " ".join(open(f["file"]).read().split()) if f.get("file") else ""
        if text and " ".join(f["excerpt"].split()) not in text:
            missing = True
            print(f"PROBLEM  the excerpt from {f['source']} is not in {f['file']}. An excerpt has to be word for word")
        else:
            print(f"ok       {f['value']} from {f['source']}, {f['published']}. Measured: {f['measured']}")

if missing:
    print("RESULT   nobody can explain the difference, because the details were lost before the report")
elif len({f["value"] for f in findings}) == 1:
    print("RESULT   the sources agree")
elif any(f.get("replaces") for f in findings):
    print("RESULT   one is a new version of the other. Use the newer, and say what changed")
elif len({f["measured"] for f in findings}) > 1:
    print("RESULT   they measured different things. Show both, and say what each one measured")
else:
    print("RESULT   same thing measured, different values. Show both, and mark it as disputed")
