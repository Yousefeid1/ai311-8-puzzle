"""Tests for the 8-puzzle project.

The same file works two ways:

    python test_puzzle.py    runs every test function and prints "All tests passed"
    pytest test_puzzle.py    collects the test functions as individual tests

The search tests share one random sample, because running BFS, DFS and A* is
slow and the sample is deterministic (fixed seed).
"""

import random

from game import Game
from puzzle import GOAL, is_solvable, manhattan, neighbors, random_state
from search import astar, bfs, dfs

SEED = 1
SAMPLE_COUNT = 10
ALGORITHMS = (("BFS", bfs), ("DFS", dfs), ("A*", astar))
_samples = []


def sample_results():
    """Return [(state, {"BFS": result, "DFS": result, "A*": result}), ...]."""
    if not _samples:
        random.seed(SEED)
        for _ in range(SAMPLE_COUNT):
            state = random_state()
            results = {name: function(state) for name, function in ALGORITHMS}
            _samples.append((state, results))
    return _samples


def assert_valid_path(path, start):
    """Every state on the path must be one legal move away from the previous one."""
    assert path is not None
    assert path[0] == start
    assert path[-1] == GOAL
    for before, after in zip(path, path[1:]):
        assert after in neighbors(before)


def test_goal_state_is_solvable():
    assert is_solvable(GOAL)


def test_unsolvable_state_is_detected():
    assert not is_solvable((1, 2, 3, 4, 5, 6, 8, 7, 0))


def test_manhattan_distance():
    assert manhattan(GOAL) == 0
    assert manhattan((1, 2, 3, 4, 5, 6, 7, 0, 8)) == 1  # only the 8 is one step away


def test_neighbor_count():
    assert len(neighbors((0, 1, 2, 3, 4, 5, 6, 7, 8))) == 2  # blank in a corner
    assert len(neighbors((1, 2, 3, 0, 4, 5, 6, 7, 8))) == 3  # blank on an edge
    assert len(neighbors((1, 4, 2, 3, 0, 5, 6, 7, 8))) == 4  # blank in the centre


def test_random_state_is_solvable_and_not_goal():
    random.seed(SEED)
    for _ in range(SAMPLE_COUNT):
        state = random_state()
        assert is_solvable(state)
        assert state != GOAL


def test_every_algorithm_returns_a_legal_path():
    for state, results in sample_results():
        for result in results.values():
            assert_valid_path(result["path"], state)


def test_bfs_and_astar_find_the_same_shortest_length():
    for _, results in sample_results():
        assert results["BFS"]["moves"] == results["A*"]["moves"]


def test_dfs_is_never_shorter_than_bfs():
    for _, results in sample_results():
        assert results["DFS"]["moves"] >= results["BFS"]["moves"]


def test_astar_expands_no_more_than_bfs():
    for _, results in sample_results():
        assert results["A*"]["expanded"] <= results["BFS"]["expanded"]


def test_game_rejects_a_move_that_is_not_next_to_the_blank():
    game = Game((1, 2, 3, 4, 5, 6, 7, 0, 8))
    assert not game.click(0)
    assert game.moves == 0


def test_game_move_and_win():
    game = Game((1, 2, 3, 4, 5, 6, 7, 0, 8))
    assert game.click(8)
    assert game.is_won()
    assert game.moves == 1


def test_hint_suggests_a_legal_move():
    game = Game((1, 2, 3, 4, 0, 6, 7, 5, 8))
    assert game.hint() in neighbors(game.state)


def test_hint_is_none_when_the_puzzle_is_solved():
    assert Game(GOAL).hint() is None


def main():
    tests = [
        value
        for name, value in sorted(globals().items())
        if name.startswith("test_") and callable(value)
    ]
    for test in tests:
        test()
    print("All tests passed")
    print("%d tests ran" % len(tests))


if __name__ == "__main__":
    main()
