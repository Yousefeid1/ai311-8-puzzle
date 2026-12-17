"""Search algorithms: breadth-first search, depth-first search and A*.

Every function takes a start state and returns a dictionary with four keys:
    path      list of states from the start to GOAL (None when no solution)
    moves     number of moves on that path (len(path) - 1)
    expanded  number of states taken off the frontier and examined
    time      wall-clock seconds spent inside the search
"""

import heapq
import time
from collections import deque

from puzzle import GOAL, manhattan, neighbors


def _build_path(parent, state):
    path = []
    while state is not None:
        path.append(state)
        state = parent[state]
    return path[::-1]


def _result(path, expanded, start_time):
    return {
        "path": path,
        "moves": len(path) - 1 if path else None,
        "expanded": expanded,
        "time": time.perf_counter() - start_time,
    }


def bfs(start):
    """Breadth-first search: complete and optimal for unit step costs."""
    start_time = time.perf_counter()
    if start == GOAL:
        return _result([start], 0, start_time)

    parent = {start: None}
    queue = deque([start])
    expanded = 0

    while queue:
        state = queue.popleft()
        expanded += 1
        for next_state in neighbors(state):
            if next_state in parent:
                continue
            parent[next_state] = state
            if next_state == GOAL:
                return _result(_build_path(parent, next_state), expanded, start_time)
            queue.append(next_state)

    return _result(None, expanded, start_time)


def dfs(start, depth_limit=31):
    """Depth-first search with a depth limit and shallowest-depth bookkeeping.

    depth_limit stops a branch from diving forever.  best_depth remembers the
    smallest depth at which a state was seen, so a state reached again on a
    shorter branch is pushed back on the stack.  DFS is complete within the
    limit but not optimal: it returns the first goal it reaches.
    """
    start_time = time.perf_counter()
    best_depth = {start: 0}
    parent = {start: None}
    stack = [(start, 0)]
    expanded = 0

    while stack:
        state, depth = stack.pop()
        expanded += 1

        if state == GOAL:
            return _result(_build_path(parent, state), expanded, start_time)
        if depth >= depth_limit:
            continue

        for next_state in neighbors(state):
            next_depth = depth + 1
            if next_state not in best_depth or next_depth < best_depth[next_state]:
                best_depth[next_state] = next_depth
                parent[next_state] = state
                stack.append((next_state, next_depth))

    return _result(None, expanded, start_time)


def astar(start):
    """A* search with the Manhattan distance as heuristic.

    f(n) = g(n) + h(n), where g is the number of moves made so far and h is
    the Manhattan distance.  h is admissible and consistent, so the first time
    the goal leaves the priority queue the path is optimal.
    """
    start_time = time.perf_counter()
    parent = {start: None}
    costs = {start: 0}
    counter = 0
    heap = [(manhattan(start), counter, start)]
    expanded = 0
    closed = set()

    while heap:
        _, _, state = heapq.heappop(heap)
        if state in closed:
            continue

        closed.add(state)
        expanded += 1

        if state == GOAL:
            return _result(_build_path(parent, state), expanded, start_time)

        for next_state in neighbors(state):
            next_cost = costs[state] + 1
            if next_state not in costs or next_cost < costs[next_state]:
                costs[next_state] = next_cost
                parent[next_state] = state
                counter += 1
                priority = next_cost + manhattan(next_state)
                heapq.heappush(heap, (priority, counter, next_state))

    return _result(None, expanded, start_time)


if __name__ == "__main__":
    start = (1, 2, 3, 4, 0, 6, 7, 5, 8)
    for name, function in (("BFS", bfs), ("DFS", dfs), ("A*", astar)):
        result = function(start)
        print(name, "moves:", result["moves"])
        print("expanded:", result["expanded"], "time: %.4fs" % result["time"])
