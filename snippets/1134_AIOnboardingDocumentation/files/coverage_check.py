"""Checks whether each onboarding document mentions 15 key facts about DACE.
A fact counts as covered if any of its patterns appears (case-insensitive)."""
import re, sys, glob, os
FACTS = {
 "1 round number from shared clock (floor of time / round_period)": [r"round_period", r"floor\("],
 "2 bid window and guard time inside a round": [r"bid_window", r"round_guard"],
 "3 bids exchanged on /frontier_bids": [r"/frontier_bids"],
 "4 heartbeats on /peer_heartbeat": [r"peer_heartbeat"],
 "5 failed robot detected by heartbeat timeout": [r"heartbeat_timeout", r"timeout"],
 "6 joining robot waits before bidding (join delay)": [r"join_delay", r"join"],
 "7 claims on /active_frontier": [r"active_frontier"],
 "8 claim region measured by travel distance through the map": [r"dijkstra", r"geodesic", r"travel distance"],
 "9 a priority rule for overlapping claims (correctness checked separately)": [r"priorit"],
 "10 blacklist of failed frontiers": [r"blacklist"],
 "11 information gain computed with rays": [r"\brays?\b", r"ray[- ]?cast"],
 "12 path cost from Nav2 planner": [r"compute_path_to_pose", r"path cost"],
 "13 Burgard baseline coordination method": [r"burgard"],
 "14 message loss simulation": [r"message[_ ]loss"],
 "15 evaluation with run_batch / experiment files": [r"run_batch"],
}
for path in sorted(sys.argv[1:]):
    text = open(path, encoding="utf-8").read().lower()
    missing = [f for f, pats in FACTS.items() if not any(re.search(p, text) for p in pats)]
    print(f"{os.path.basename(path)}: {15-len(missing)}/15", "missing:", missing if missing else "-")
