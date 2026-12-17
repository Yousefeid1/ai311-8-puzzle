# AI311 Artificial Intelligence — 8-puzzle solver

مشروع مادة AI311 (الذكاء الاصطناعي): حل لعبة الـ 8-puzzle بثلاث خوارزميات بحث (BFS و DFS و A*) مع واجهة Tkinter ومقارنة مقاسة بينهم.

Course project for AI311 Artificial Intelligence, Fall 2026 (EELU, Faculty of Computers and Information). An 8-puzzle you can play, solved by three search algorithms, with a Tkinter interface and a measured comparison between them.

Course group project; the code and documentation published here are the version prepared by Yousef Eid Abdelmongy.

## What it does

The board is 3×3 with tiles 1 to 8 and one empty square. The goal state is `1 2 3 / 4 5 6 / 7 8 blank`. You can play by clicking a tile next to the gap, or let a search algorithm solve the board and watch the moves play out.

- **BFS** — breadth-first search, guarantees the shortest solution.
- **DFS** — depth-first search with a depth cap of 31; returns the first solution it finds, not the shortest.
- **A\*** — best-first search with the Manhattan distance heuristic; the same solution length as BFS with far fewer expanded states.

`Shuffle` only produces solvable boards (it checks the parity of the permutation). `Hint` plays the first move of the A\* solution. `Solve` runs the chosen algorithm in a worker thread so the window does not freeze, then animates the moves at 300 ms per step. The player's move count and the algorithm's result are counted separately.

## Repository layout

```
.
├── code/
│   ├── main.py           entry point: creates the Tk window and starts the app
│   ├── puzzle.py         state representation, goal test, solvability check, legal moves, Manhattan heuristic
│   ├── search.py         bfs(), dfs() and astar(); each returns the path, moves, expanded states and time
│   ├── game.py           game rules: moves, move counter, win check, hint move
│   ├── gui.py            Tkinter interface: board, counters, buttons, threaded search, animation
│   ├── compare.py        runs the three algorithms over 20 random solvable boards with a fixed seed
│   ├── test_puzzle.py    13 tests over the model, the game rules and the algorithms
│   ├── requirements.txt  says that no third-party package is needed
│   └── README.md         the same notes in Arabic
└── report/
    ├── AI311_Puzzle8_Report.pdf
    └── AI311_Puzzle8_Report.docx
```

## Requirements

Python 3.8 or newer. Standard library only: `heapq`, `collections`, `random`, `time`, `queue`, `threading` and `tkinter`. `tkinter` ships with Python on Windows and macOS; on Linux install it with `sudo apt install python3-tk`.

## Run

```bash
cd code
python main.py
```

Tests and the comparison:

```bash
cd code
python test_puzzle.py      # 13 tests, also works under pytest
python compare.py          # 20 boards, about 10 seconds
python search.py           # the three algorithms on one small state
```

## Measured comparison

`python compare.py`, 20 random solvable boards, fixed seed 42:

| Algorithm | Solved | Avg moves | Avg expanded states | Avg time (s) |
|---|---|---|---|---|
| BFS | 20/20 | 21.6 | 79,806 | 0.1521 |
| DFS | 20/20 | 30.1 | 180,011 | 0.3256 |
| A\* | 20/20 | 21.6 | 1,913 | 0.0114 |

`python search.py` on the state `(1, 2, 3, 4, 0, 6, 7, 5, 8)`:

| Algorithm | Moves | Expanded states | Time (s) |
|---|---|---|---|
| BFS | 2 | 3 | 0.0000 |
| DFS | 30 | 4,719 | 0.0069 |
| A\* | 2 | 3 | 0.0000 |

Move counts and expanded-state counts are fixed. Times are measured inside the search and vary a little between machines and runs.

## Why DFS looks worse

DFS does not look for the shortest solution, it returns the first one it reaches. That is why its average solution is 30.1 moves against 21.6 for BFS and A\*, and why in the worst of the 20 boards it expanded 180,011 states against 1,913 for A\*. That is the algorithm's own behaviour, not a bug in the code; the depth cap of 31 in `search.py` keeps it from descending forever without keeping the path short.

## What was checked when this repository was put together

- `python test_puzzle.py` on Python 3.10: 13 tests ran, all passed.
- `python compare.py`: the three algorithms solved all 20 boards, with the move counts and expanded-state counts in the table above. Times measured on this machine were faster than the reported ones (0.11 s, 0.25 s and 0.008 s per board), which is the expected machine-to-machine variation.
- `python search.py`: BFS 2 moves / 3 states, DFS 30 moves / 4,719 states, A\* 2 moves / 3 states, matching the report.
- The Tkinter window was not started for this upload, because the machine used has no display. It was run and screenshotted when the project was submitted; the report shows those screenshots.
