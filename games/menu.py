"""منوی اصلی: انتخاب بین بازی مار و بازی دوز."""

import tkinter as tk
from math import cos, radians, sin

from .common import (
    ACCENT, BG, BORDER, EN, FA, GOLD, GREEN, GREEN_LIGHT, MUTED, PANEL,
    PANEL_2, PURPLE, RED, TEXT, FlatButton, blend, fa_num, rounded_rect, rtl,
)
from .snake import DIFFICULTIES as SNAKE_LEVELS, ORDER as SNAKE_ORDER
from .tictactoe import LEVELS as TTT_LEVELS

ICON_W, ICON_H = 230, 140


class MenuScreen(tk.Frame):
    TITLE = "Classic Games • بازی‌های کلاسیک"

    def __init__(self, master, app):
        super().__init__(master, bg=BG, padx=28, pady=24)
        self.app = app
        self.store = app.store
        self._build_ui()

    def _build_ui(self):
        tk.Label(self, text="CLASSIC GAMES", font=(EN, 28, "bold"), bg=BG,
                 fg=TEXT).pack()
        tk.Label(self, text=rtl("یک بازی را انتخاب کن و شروع کن!"), font=(FA, 10),
                 bg=BG, fg=MUTED).pack(pady=(2, 20))

        cards = tk.Frame(self, bg=BG)
        cards.pack()
        self._card(cards, "مار", "SNAKE",
                   "مار را هدایت کن، غذا بخور و بزرگ شو.\n"
                   "سه سطح سختی، موانع، غذای طلایی و دیوار عبوری.",
                   self._snake_meta(), GREEN, "۱", "snake",
                   self._draw_snake_icon).pack(side="right", padx=(10, 0))
        self._card(cards, "دوز", "DOOZ",
                   "سه‌تا در یک ردیف بچین و برنده شو.\n"
                   "مقابل کامپیوتر (آسان، متوسط، سخت) یا دو نفره.",
                   self._ttt_meta(), ACCENT, "۲", "tictactoe",
                   self._draw_ttt_icon).pack(side="right")

        tk.Label(self, text=rtl("انتخاب سریع: کلید ۱ یا ۲   •   خروج: Esc"),
                 font=(FA, 8), bg=BG, fg=MUTED).pack(pady=(20, 0))

    def _card(self, parent, name, latin, desc, meta, color, key, screen, draw_icon):
        outer = tk.Frame(parent, bg=BORDER, padx=2, pady=2, cursor="hand2")
        inner = tk.Frame(outer, bg=PANEL, padx=18, pady=16)
        inner.pack()

        icon = tk.Canvas(inner, width=ICON_W, height=ICON_H, bg=PANEL,
                         highlightthickness=0)
        icon.pack()
        draw_icon(icon)

        head = tk.Frame(inner, bg=PANEL)
        head.pack(fill="x", pady=(12, 0))
        tk.Label(head, text=rtl(name), font=(FA, 16, "bold"), bg=PANEL,
                 fg=TEXT).pack(side="right")
        tk.Label(head, text=latin, font=(EN, 10, "bold"), bg=PANEL,
                 fg=color).pack(side="left", pady=(6, 0))

        tk.Label(inner, text=rtl(desc), font=(FA, 9), bg=PANEL, fg=MUTED,
                 justify="right", anchor="e").pack(fill="x", pady=(6, 0))
        tk.Label(inner, text=rtl(meta), font=(FA, 8, "bold"), bg=PANEL, fg=GOLD,
                 justify="right", anchor="e").pack(fill="x", pady=(8, 0))

        FlatButton(inner, f"بازی کن  ({key})", lambda: self.app.show(screen),
                   bg=color, fg=BG, hover=blend(color, "#ffffff", 0.25),
                   font=(FA, 10, "bold"), pady=8).pack(fill="x", pady=(14, 0))

        def hover(inside):
            outer.config(bg=color if inside else BORDER)

        widgets = [outer, inner, icon, head] + list(head.winfo_children()) \
            + list(inner.winfo_children())
        for widget in widgets:
            widget.bind("<Enter>", lambda _e: hover(True), add="+")
            if not isinstance(widget, FlatButton):
                widget.bind("<Button-1>", lambda _e: self.app.show(screen))
        outer.bind("<Leave>", lambda _e: hover(False), add="+")
        return outer

    def _snake_meta(self):
        best = self.store.get("snake_best", {})
        if not isinstance(best, dict):
            best = {}
        parts = [f"{SNAKE_LEVELS[k]['label']} {fa_num(best.get(k, 0))}"
                 for k in SNAKE_ORDER]
        return "رکوردها:  " + "   •   ".join(parts)

    def _ttt_meta(self):
        stats = self.store.get("ttt_stats", {})
        if not isinstance(stats, dict):
            stats = {}
        parts = []
        for key, label in TTT_LEVELS:
            entry = stats.get(key, {})
            parts.append(f"{label} {fa_num(entry.get('win', 0))}")
        return "بردها مقابل کامپیوتر:  " + "   •   ".join(parts)

    def on_key(self, key):
        if key == "1":
            self.app.show("snake")
        elif key == "2":
            self.app.show("tictactoe")
        elif key == "escape":
            self.app.quit()

    # -------------------- آیکون‌ها --------------------
    @staticmethod
    def _draw_snake_icon(c):
        rounded_rect(c, 0, 0, ICON_W, ICON_H, 16, fill="#0d1728", outline="")
        cell = 18
        path = [(2, 5), (3, 5), (4, 5), (5, 5), (5, 4), (5, 3), (6, 3),
                (7, 3), (8, 3), (8, 4), (8, 5), (9, 5)]
        path.reverse()
        ox, oy = 8, 2
        n = len(path)
        for i in range(n - 1, -1, -1):
            x, y = path[i]
            x1, y1 = ox + x * cell, oy + y * cell
            color = GREEN_LIGHT if i == 0 else blend("#5fe39a", "#1b8550", i / (n - 1))
            rounded_rect(c, x1 + 1, y1 + 1, x1 + cell - 1, y1 + cell - 1, 6,
                         fill=color, outline="")
        hx, hy = path[0]
        ex, ey = ox + hx * cell + 12, oy + hy * cell
        for dy in (5, 12):
            c.create_oval(ex - 2, ey + dy - 2, ex + 2, ey + dy + 2,
                          fill="#10251c", outline="")
        ax, ay = ox + 11 * cell, oy + 5 * cell
        c.create_oval(ax, ay + 2, ax + cell, ay + cell + 1, fill=RED, outline="")
        c.create_oval(ax + cell / 2, ay - 3, ax + cell / 2 + 7, ay + 3,
                      fill="#3ecf6e", outline="")
        sx, sy = ox + 2 * cell + 9, oy + 2 * cell + 9
        points = []
        for i in range(10):
            r = 9 if i % 2 == 0 else 4
            a = radians(-90 + i * 36)
            points += [sx + r * cos(a), sy + r * sin(a)]
        c.create_polygon(points, fill=GOLD, outline="")

    @staticmethod
    def _draw_ttt_icon(c):
        rounded_rect(c, 0, 0, ICON_W, ICON_H, 16, fill="#0d1728", outline="")
        size = 36
        ox = (ICON_W - size * 3) / 2
        oy = (ICON_H - size * 3) / 2
        marks = ["X", "O", "", "", "X", "O", "O", "", "X"]
        for i, mark in enumerate(marks):
            row, col = divmod(i, 3)
            x1, y1 = ox + col * size + 2, oy + row * size + 2
            rounded_rect(c, x1, y1, x1 + size - 4, y1 + size - 4, 8,
                         fill=PANEL_2, outline="")
            cx, cy = x1 + (size - 4) / 2, y1 + (size - 4) / 2
            if mark == "X":
                for sx in (-1, 1):
                    c.create_line(cx - 8, cy - 8 * sx, cx + 8, cy + 8 * sx,
                                  fill=ACCENT, width=5, capstyle="round")
            elif mark == "O":
                c.create_oval(cx - 9, cy - 9, cx + 9, cy + 9, outline=GOLD,
                              width=5)
        c.create_line(ox + 6, oy + 6, ox + size * 3 - 6, oy + size * 3 - 6,
                      fill=TEXT, width=4, capstyle="round")
        c.create_text(ox - 26, ICON_H / 2, text="VS", fill=PURPLE,
                      font=(EN, 11, "bold"))
