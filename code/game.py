"""Game rules for one board: legal moves, win detection and the hint move."""

from puzzle import GOAL, neighbors, random_state
from search import astar


class Game:
    def __init__(self, state=None):
        self.new_game(state)

    def new_game(self, state=None):
        self.state = state if state is not None else random_state()
        self.moves = 0

    def can_move(self, index):
        """Return True only when index is directly beside the blank."""
        blank = self.state.index(0)
        index_row, index_column = divmod(index, 3)
        blank_row, blank_column = divmod(blank, 3)
        return abs(index_row - blank_row) + abs(index_column - blank_column) == 1

    def click(self, index):
        if not self.can_move(index):
            return False

        blank = self.state.index(0)
        state = list(self.state)
        state[index], state[blank] = state[blank], state[index]
        self.state = tuple(state)
        self.moves += 1
        return True

    def is_won(self):
        return self.state == GOAL

    def hint(self):
        """Return the next state on an optimal A* path, or None if solved."""
        if self.is_won():
            return None

        path = astar(self.state)["path"]
        return path[1] if path and len(path) > 1 else None


if __name__ == "__main__":
    game = Game((1, 2, 3, 4, 5, 6, 7, 0, 8))
    print(game.click(0), game.state)
    print(game.click(8), game.state, game.moves, game.is_won())
