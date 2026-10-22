"""Add token and cost usage of one eval run to its timing.json.

usage: python3 evals/usage.py <run-dir>

Copilot CLI prints cumulative session stats to stderr, so the last turn's stats are the total.
Claude Code writes one JSON result per turn, so those are summed.
"""
import json
import re
import sys
from pathlib import Path

MULTIPLIER = {"": 1, "k": 1e3, "m": 1e6}

run = Path(sys.argv[1])
timing_file = run / "timing.json"
timing = json.loads(timing_file.read_text())

claude_turns = sorted(run.glob("claude*.json"))
if claude_turns:
    results = [json.loads(f.read_text()) for f in claude_turns]
    timing["input_tokens"] = sum(r.get("usage", {}).get("input_tokens", 0)
                                 + r.get("usage", {}).get("cache_read_input_tokens", 0)
                                 + r.get("usage", {}).get("cache_creation_input_tokens", 0) for r in results)
    timing["output_tokens"] = sum(r.get("usage", {}).get("output_tokens", 0) for r in results)
    timing["cost_usd"] = round(sum(r.get("total_cost_usd", 0) for r in results), 2)
else:
    stats = sorted(run.glob("stderr*.txt"))
    text = stats[-1].read_text() if stats else ""
    tokens = re.search(r"Tokens\s+↑\s*([\d.]+)([km]?).*?↓\s*([\d.]+)([km]?)", text)
    credits = re.search(r"AI Credits\s+([\d.]+)", text)
    if tokens:
        timing["input_tokens"] = int(float(tokens.group(1)) * MULTIPLIER[tokens.group(2)])
        timing["output_tokens"] = int(float(tokens.group(3)) * MULTIPLIER[tokens.group(4)])
    if credits:
        timing["ai_credits"] = float(credits.group(1))

if "input_tokens" in timing:
    timing["total_tokens"] = timing["input_tokens"] + timing["output_tokens"]
timing_file.write_text(json.dumps(timing, indent=2) + "\n")
