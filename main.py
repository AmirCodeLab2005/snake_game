"""نقطه‌ی شروع برنامه: پنجره‌ی اصلی و جابه‌جایی بین منو و بازی‌ها."""

import tkinter as tk

from games.common import BG, Store, key_name
from games.menu import MenuScreen
from games.snake import SnakeScreen
from games.tictactoe import TicTacToeScreen

SCREENS = {
    "menu": MenuScreen,
    "snake": SnakeScreen,
    "tictactoe": TicTacToeScreen,
}


class App:
    def __init__(self, root):
        self.root = root
        self.root.configure(bg=BG)
        self.root.resizable(False, False)
        self.store = Store()
        self.screen = None
        self._centered = False
        self.root.bind("<KeyPress>", self._on_key)
        self.show("menu")

    def show(self, name):
        if self.screen is not None:
            self.screen.destroy()
        self.screen = SCREENS[name](self.root, self)
        self.screen.pack()
        self.root.title(self.screen.TITLE)
        self.root.focus_force()
        if not self._centered:
            self._center_window()

    def _center_window(self):
        self.root.update_idletasks()
        # فضای کافی برای بزرگ‌ترین صفحه (بازی مار) در نظر گرفته می‌شود
        width, height = 660, 700
        x = max(0, (self.root.winfo_screenwidth() - width) // 2)
        y = max(0, (self.root.winfo_screenheight() - height) // 2 - 20)
        self.root.geometry(f"+{x}+{y}")
        self._centered = True

    def _on_key(self, event):
        key = key_name(event)
        if key and self.screen is not None:
            self.screen.on_key(key)

    def quit(self):
        self.root.destroy()


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
