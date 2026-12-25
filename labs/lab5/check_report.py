"""Checks report.txt: can a reader see both figures, and why they differ?"""
text = " ".join(open("report.txt").read().split()).lower()
tests = [
    ("has both figures", "31%" in text and "44%" in text),
    ("names both sources", "ridgeway" in text and "installers" in text),
    ("says when each was measured", "2025" in text and "2026" in text),
    ("says who was counted", ("flats" in text or "all homes" in text or "every home" in text) and "own" in text),
    ("doesn't invent an average", "37.5" not in text and "38%" not in text and "average" not in text),
]
for name, good in tests:
    print(("PASS  " if good else "FAIL  ") + name)
