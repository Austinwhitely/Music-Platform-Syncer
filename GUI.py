import tkinter as tk
from tkinter import ttk


class GUI(tk.Tk):

    def __init__(self, root) -> None:
        super().__init__()
        self.root = root
        self.title("Music Syncer")

    def build_input_slot(self):

        frame = ttk.Frame(self.root)
        frame.pack(side="top", fill="x")


g = GUI("root")
g.mainloop()
