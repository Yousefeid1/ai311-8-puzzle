"""Tkinter interface for the 8-puzzle.

The window holds the 3x3 board on a Canvas, a label with the player's own move
count, a label with the result of the last automatic search, a Shuffle button,
a Hint button, an algorithm chooser (BFS / DFS / A*) and a Solve button that
animates the solution found by the chosen algorithm.

The search runs on a worker thread so the window keeps responding while a slow
algorithm such as BFS or DFS is thinking; the result comes back through a queue
that the Tk event loop polls.
"""

import queue
import threading
import tkinter as tk
from tkinter import messagebox

from game import Game
from search import astar, bfs, dfs

TILE = 100
COLORS = {
    "bg": "#1e1e2e",
    "tile": "#89b4fa",
    "blank": "#313244",
    "text": "#11111b",
}
ALGORITHMS = {"BFS": bfs, "DFS": dfs, "A*": astar}
STEP_DELAY = 300  # milliseconds between two frames of the auto-solve animation
POLL_DELAY = 50   # milliseconds between two checks for a finished search


class PuzzleApp:
    """The 8-puzzle window."""

    def __init__(self, root):
        self.root = root
        root.title("8-Puzzle")
        root.configure(bg=COLORS["bg"])
        root.resizable(False, False)

        self.game = Game()
        self.animating = False  # True while a solution path is being played
        self.solving = False    # True while a search runs on the worker thread
        self.solver_moves = None
        self._results = queue.Queue()

        self.canvas = tk.Canvas(
            root,
            width=3 * TILE,
            height=3 * TILE,
            bg=COLORS["bg"],
            highlightthickness=0,
        )
        self.canvas.grid(row=0, column=0, columnspan=4, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.on_click)

        # The player's own moves and the solver's report are two separate labels,
        # so an automatic solve never mixes its move count into the player's.
        self.info = tk.Label(
            root,
            text="",
            font=("Arial", 12),
            bg=COLORS["bg"],
            fg="white",
        )
        self.info.grid(row=1, column=0, columnspan=4, pady=(0, 2))

        self.result = tk.Label(
            root,
            text="",
            font=("Arial", 11),
            bg=COLORS["bg"],
            fg="#a6adc8",
            wraplength=3 * TILE,
        )
        self.result.grid(row=2, column=0, columnspan=4, pady=(0, 8))

        shuffle_button = tk.Button(root, text="Shuffle", width=10, command=self.shuffle)
        shuffle_button.grid(row=3, column=0, padx=4, pady=8)

        hint_button = tk.Button(root, text="Hint", width=10, command=self.hint)
        hint_button.grid(row=3, column=1, padx=4)

        self.algorithm = tk.StringVar(value="A*")
        chooser = tk.OptionMenu(root, self.algorithm, "BFS", "DFS", "A*")
        chooser.grid(row=3, column=2, padx=4)

        solve_button = tk.Button(root, text="Solve", width=10, command=self.solve)
        solve_button.grid(row=3, column=3, padx=4)

        self._controls = [shuffle_button, hint_button, chooser, solve_button]
        self.draw()

    def draw(self):
        self.canvas.delete("all")
        for index, value in enumerate(self.game.state):
            row, column = divmod(index, 3)
            x = column * TILE
            y = row * TILE
            color = COLORS["blank"] if value == 0 else COLORS["tile"]
            self.canvas.create_rectangle(
                x + 3,
                y + 3,
                x + TILE - 3,
                y + TILE - 3,
                fill=color,
                outline="",
            )
            if value:
                self.canvas.create_text(
                    x + TILE / 2,
                    y + TILE / 2,
                    text=str(value),
                    font=("Arial", 32, "bold"),
                    fill=COLORS["text"],
                )
        self.info.config(text="Your moves: %d" % self.game.moves)

    def set_busy(self, busy):
        """Disable the controls while the board is animating or a search runs."""
        state = "disabled" if busy else "normal"
        for widget in self._controls:
            widget.config(state=state)

    def on_click(self, event):
        if self.animating or self.solving:
            return

        index = (event.y // TILE) * 3 + (event.x // TILE)
        if 0 <= index < 9 and self.game.click(index):
            self.draw()
            if self.game.is_won():
                messagebox.showinfo(
                    "Congratulations!",
                    "Solved in %d moves!" % self.game.moves,
                )

    def shuffle(self):
        if self.animating or self.solving:
            return

        self.game.new_game()
        self.solver_moves = None
        self.result.config(text="")
        self.draw()

    def hint(self):
        if self.animating or self.solving:
            return

        next_state = self.game.hint()
        if next_state is None:
            return

        # The tile that slides into the blank is the one that sits on the
        # blank's next position, so its index is simply the new blank index.
        if self.game.click(next_state.index(0)):
            self.draw()
            if self.game.is_won():
                messagebox.showinfo(
                    "Congratulations!",
                    "Solved in %d moves!" % self.game.moves,
                )

    def solve(self):
        if self.animating or self.solving or self.game.is_won():
            return

        name = self.algorithm.get()
        function = ALGORITHMS[name]
        start_state = self.game.state

        self.solving = True
        self.set_busy(True)
        self.result.config(text="Solving with %s..." % name)

        worker = threading.Thread(
            target=self._run_search,
            args=(name, function, start_state),
            daemon=True,
        )
        worker.start()
        self._poll_results()

    def _run_search(self, name, function, state):
        """Worker thread body: run the search and hand the result to the UI."""
        self._results.put((name, function(state)))

    def _poll_results(self):
        """Check the queue from the Tk event loop and act when the search is done."""
        try:
            name, result = self._results.get_nowait()
        except queue.Empty:
            try:
                self.root.after(POLL_DELAY, self._poll_results)
            except tk.TclError:
                pass  # the window was closed while the search was running
            return

        self.solving = False
        self.on_search_done(name, result)

    def on_search_done(self, name, result):
        if not result["path"]:
            self.set_busy(False)
            self.result.config(text="%s found no solution for this state." % name)
            messagebox.showwarning(
                "No solution",
                "%s found no solution for this state." % name,
            )
            return

        self.solver_moves = result["moves"]
        self.result.config(
            text="%s: %d moves, %d states expanded, %.3fs"
            % (name, result["moves"], result["expanded"], result["time"])
        )
        self.animating = True
        self.animate(result["path"], 1)

    def animate(self, path, index):
        if index >= len(path):
            self.animating = False
            self.set_busy(False)
            self.draw()
            messagebox.showinfo(
                "Solved by %s" % self.algorithm.get(),
                "%s solved the puzzle in %d moves.\nYour own moves: %d."
                % (self.algorithm.get(), self.solver_moves, self.game.moves),
            )
            return

        self.game.state = path[index]
        self.draw()
        self.root.after(STEP_DELAY, self.animate, path, index + 1)


if __name__ == "__main__":
    root = tk.Tk()
    PuzzleApp(root)
    root.mainloop()
