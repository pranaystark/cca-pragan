"""Is a batch schedule fast enough?   python3 deadline.py HOURS_ALLOWED HOURS_BETWEEN_BATCHES"""
import sys

allowed, gap = map(float, sys.argv[1:3])
worst = gap + 24
print(f"worst case: wait {gap:g} h for the next batch + 24 h of processing = {worst:g} h")
print("fits" if worst <= allowed else f"TOO LATE by {worst - allowed:g} h", f"(allowed: {allowed:g} h)")
