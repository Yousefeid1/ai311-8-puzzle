"""Puzzle model: the goal state, solvability, successors and the Manhattan heuristic.

A state is a tuple of nine integers in row-major order, where index = row * 3
+ column and 0 marks the empty cell.  Example: (1, 2, 3, 4, 0, 6, 7, 5, 8)
has the blank in the centre of the board.
"""

import random

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 0)


def is_solvable(state):
    """Return whether a 3x3 puzzle state can reach GOAL."""
    tiles = [value for value in state if value != 0]
    inversions = sum(
        1
        for i in range(len(tiles))
        for j in range(i + 1, len(tiles))
        if tiles[i] > tiles[j]
    )
    return inversions % 2 == 0


def random_state():
    """Generate a shuffled, solvable state that is not already solved."""
    tiles = list(GOAL)
    while True:
        random.shuffle(tiles)
        state = tuple(tiles)
        if is_solvable(state) and state != GOAL:
            return state


def neighbors(state):
    """Return all states reachable with one legal move."""
    blank = state.index(0)
    row, column = divmod(blank, 3)
    result = []

    for row_delta, column_delta in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        next_row = row + row_delta
        next_column = column + column_delta
        if 0 <= next_row < 3 and 0 <= next_column < 3:
            next_index = next_row * 3 + next_column
            next_state = list(state)
            next_state[blank], next_state[next_index] = (
                next_state[next_index],
                next_state[blank],
            )
            result.append(tuple(next_state))

    return result


def manhattan(state):
    """Return the sum of tile distances from their goal positions."""
    total = 0
    for index, value in enumerate(state):
        if value != 0:
            goal_index = value - 1
            total += abs(index // 3 - goal_index // 3)
            total += abs(index % 3 - goal_index % 3)
    return total


if __name__ == "__main__":
    state = random_state()
    print("random state:", state)
    print("solvable:", is_solvable(state))
    print("manhattan:", manhattan(state))
    print("neighbors:", neighbors(state))
