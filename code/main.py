"""Entry point of the 8-puzzle application.

Run it with:  python main.py
"""

import tkinter as tk

from gui import PuzzleApp


if __name__ == "__main__":
    root = tk.Tk()
    PuzzleApp(root)
    root.mainloop()
