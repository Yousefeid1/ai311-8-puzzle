"""Benchmark BFS, DFS and A* on the same random sample of solvable states.

Run it with:  python compare.py
The seed is fixed, so every run compares the three algorithms on exactly the
same twenty states.
"""

import random

from puzzle import random_state
from search import astar, bfs, dfs

random.seed(42)
COUNT = 20
stats = {"BFS": [], "DFS": [], "A*": []}

for _ in range(COUNT):
    state = random_state()
    for name, function in (("BFS", bfs), ("DFS", dfs), ("A*", astar)):
        result = function(state)
        if result["path"]:
            stats[name].append(result)

print("%-5s %-8s %-12s %-12s %-10s" % (
    "Algo", "Solved", "Avg moves", "Avg expanded", "Avg time"
))

for name, results in stats.items():
    solved_count = len(results)
    if solved_count:
        print("%-5s %-8s %-12.1f %-12.0f %-10.4f" % (
            name,
            "%d/%d" % (solved_count, COUNT),
            sum(result["moves"] for result in results) / solved_count,
            sum(result["expanded"] for result in results) / solved_count,
            sum(result["time"] for result in results) / solved_count,
        ))
