"""بازی دوز (X O) با حالت دو نفره و هوش مصنوعی در سه سطح: آسان، متوسط و سخت."""

import random
import tkinter as tk
from functools import lru_cache

from .common import (
    ACCENT, BG, EN, FA, GOLD, GREEN, MUTED, PANEL, PANEL_2, PANEL_3, PURPLE,
    RED, TEXT, FlatButton, Segmented, blend, fa_num, rounded_rect, rtl,
)

BOARD = 420
MARGIN = 15
CELL = (BOARD - 2 * MARGIN) // 3
GAP = 8
LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)
COLORS = {"X": ACCENT, "O": GOLD}
LEVELS = (("easy", "آسان"), ("medium", "متوسط"), ("hard", "سخت"))
LEVEL_NAMES = dict(LEVELS)
MODES = (("ai", "مقابل کامپیوتر"), ("pvp", "دو نفره"))
AI_DELAY = 450


# -------------------- منطق و هوش مصنوعی --------------------
def other(player):
    return "O" if player == "X" else "X"


def check_winner(board):
    """برگرداندن (برنده، خط برنده)؛ برنده می‌تواند 'X'، 'O'، 'draw' یا None باشد."""
    for line in LINES:
        a, b, c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line
    if all(board):
        return "draw", None
    return None, None


@lru_cache(maxsize=None)
def _minimax(board, turn, me):
    result, _ = check_winner(board)
    empties = board.count("")
    if result == me:
        return 1 + empties          # برد سریع‌تر بهتر است
    if result == "draw":
        return 0
    if result:
        return -(1 + empties)       # باخت دیرتر کمتر بد است
    scores = [
        _minimax(board[:i] + (turn,) + board[i + 1:], other(turn), me)
        for i in range(9) if not board[i]
    ]
    return max(scores) if turn == me else min(scores)


def best_moves(board, me):
    board = tuple(board)
    scored = {
        i: _minimax(board[:i] + (me,) + board[i + 1:], other(me), me)
        for i in range(9) if not board[i]
    }
    top = max(scored.values())
    return [i for i, score in scored.items() if score == top]


def winning_move(board, player):
    for i in range(9):
        if not board[i]:
            trial = list(board)
            trial[i] = player
            if check_winner(trial)[0] == player:
                return i
    return None


def ai_move(board, me, level):
    empty = [i for i in range(9) if not board[i]]
    if level == "easy":
        # بیشتر تصادفی؛ فقط گاهی برد آماده را می‌بیند
        if random.random() < 0.5:
            move = winning_move(board, me)
            if move is not None:
                return move
        return random.choice(empty)

    if level == "medium":
        # برد و دفاع را بلد است، اما نقشه‌ی دوشاخه نمی‌کشد و گاهی اشتباه می‌کند
        move = winning_move(board, me)
        if move is not None:
            return move
        if random.random() < 0.15:
            return random.choice(empty)
        move = winning_move(board, other(me))
        if move is not None:
            return move
        if not board[4] and random.random() < 0.6:
            return 4
        return random.choice(empty)

    # سخت: مینی‌ماکس کامل، شکست‌ناپذیر
    return random.choice(best_moves(board, me))


# -------------------- صفحه‌ی بازی --------------------
class TicTacToeScreen(tk.Frame):
    TITLE = "DOOZ • بازی دوز"

    def __init__(self, master, app):
        super().__init__(master, bg=BG, padx=18, pady=16)
        self.app = app
        self.store = app.store
        mode = self.store.get("ttt_mode", "ai")
        level = self.store.get("ttt_level", "medium")
        self.mode = mode if mode in dict(MODES) else "ai"
        self.level = level if level in LEVEL_NAMES else "medium"
        self.scores = {"X": 0, "O": 0, "draw": 0}
        self.starter = "X"
        self.ai_id = None
        self.anim_id = None
        self.hover = None
        self._build_ui()
        self._new_round(alternate=False)

    def destroy(self):
        self._cancel(("ai_id", "anim_id"))
        super().destroy()

    def _cancel(self, names):
        for name in names:
            timer = getattr(self, name)
            if timer is not None:
                try:
                    self.after_cancel(timer)
                except tk.TclError:
                    pass
                setattr(self, name, None)

    # -------------------- رابط کاربری --------------------
    def _build_ui(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", pady=(0, 10))
        title = tk.Frame(top, bg=BG)
        title.pack(side="left")
        tk.Label(title, text="DOOZ", font=(EN, 24, "bold"), bg=BG,
                 fg=TEXT).pack(anchor="w")
        tk.Label(title, text=rtl("بازی دوز  •  X و O"), font=(FA, 9), bg=BG,
                 fg=MUTED).pack(anchor="w")
        FlatButton(top, "بازگشت به منو",
                   lambda: self.app.show("menu")).pack(side="right", anchor="n")

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", pady=(0, 6))
        self.mode_select = Segmented(bar, MODES, self.mode, self._set_mode)
        self.mode_select.pack(side="right")
        self.level_select = Segmented(bar, LEVELS, self.level,
                                      self._set_level, color=PURPLE)
        self.level_select.pack(side="left")

        cards = tk.Frame(self, bg=BG)
        cards.pack(fill="x", pady=(6, 10))
        self.cards = {}
        for key, color in (("X", ACCENT), ("draw", MUTED), ("O", GOLD)):
            outer = tk.Frame(cards, bg=PANEL, padx=2, pady=2)
            outer.pack(side="right", expand=True, fill="x",
                       padx=(0 if key == "X" else 6, 0))
            inner = tk.Frame(outer, bg=PANEL, pady=6)
            inner.pack(fill="both")
            value = tk.Label(inner, text="۰", font=(EN, 18, "bold"),
                             bg=PANEL, fg=color)
            value.pack()
            label = tk.Label(inner, text="", font=(FA, 8), bg=PANEL, fg=MUTED)
            label.pack()
            self.cards[key] = (outer, value, label)

        self.canvas = tk.Canvas(self, width=BOARD, height=BOARD, bg=BG,
                                highlightthickness=0, cursor="hand2")
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", lambda _e: self._set_hover(None))

        self.status = tk.Label(self, text="", font=(FA, 11, "bold"), bg=BG,
                               fg=TEXT)
        self.status.pack(pady=(10, 8))

        actions = tk.Frame(self, bg=BG)
        actions.pack()
        FlatButton(actions, "دور جدید (N)", self._new_round, bg=GREEN,
                   fg=BG, hover="#5fe39a").pack(side="right")
        FlatButton(actions, "صفر کردن امتیازها (R)",
                   self._reset_scores).pack(side="right", padx=(0, 8))

        tk.Label(self, text=rtl("کلیک یا کلیدهای ۱ تا ۹   •   منو: Esc"),
                 font=(FA, 8), bg=BG, fg=MUTED).pack(pady=(10, 0))

    def _names(self):
        if self.mode == "ai":
            return {"X": "شما", "O": "کامپیوتر"}
        return {"X": "بازیکن ۱", "O": "بازیکن ۲"}

    def _refresh_panel(self):
        names = self._names()
        labels = {"X": f"{names['X']} (X)", "O": f"{names['O']} (O)",
                  "draw": "مساوی"}
        for key, (outer, value, label) in self.cards.items():
            value.config(text=fa_num(self.scores[key]))
            label.config(text=rtl(labels[key]))
            active = self.result is None and key == self.turn
            outer.config(bg=COLORS[key] if active else PANEL)
        self.level_select.set_enabled(self.mode == "ai")

        if self.result == "draw":
            text, color = "مساوی شد!", MUTED
        elif self.result:
            if self.mode == "ai":
                text = "آفرین، بردی!" if self.result == "X" else "کامپیوتر برد!"
                color = GREEN if self.result == "X" else RED
            else:
                text, color = f"{names[self.result]} برد!", COLORS[self.result]
        elif self._ai_turn():
            text, color = "کامپیوتر در حال فکر کردن...", GOLD
        else:
            who = "شما" if self.mode == "ai" else names[self.turn]
            text, color = f"نوبت {who} ({self.turn})", COLORS[self.turn]
        if self.result:
            text += "   —   N برای دور جدید"
        self.status.config(text=rtl(text), fg=color)

    # -------------------- تنظیمات --------------------
    def _set_mode(self, value):
        self.mode = value
        self.store.set("ttt_mode", value)
        self._reset_scores()

    def _set_level(self, value):
        self.level = value
        self.store.set("ttt_level", value)
        self._reset_scores()

    def _reset_scores(self):
        self.scores = {"X": 0, "O": 0, "draw": 0}
        self.starter = "X"
        self._new_round(alternate=False)

    # -------------------- جریان بازی --------------------
    def _new_round(self, alternate=True):
        self._cancel(("ai_id", "anim_id"))
        if alternate:
            self.starter = other(self.starter)  # نفر شروع‌کننده عوض می‌شود
        self.board = [""] * 9
        self.turn = self.starter
        self.result = None
        self.win_line = None
        self.line_progress = 0.0
        self.pops = {}
        self._refresh_panel()
        self._draw()
        self._maybe_ai()

    def _ai_turn(self):
        return self.mode == "ai" and self.turn == "O" and self.result is None

    def _maybe_ai(self):
        if self._ai_turn():
            self.ai_id = self.after(AI_DELAY, self._ai_play)

    def _ai_play(self):
        self.ai_id = None
        if self._ai_turn():
            self._place(ai_move(self.board, "O", self.level))

    def _human_play(self, index):
        if self.result is not None:
            return
        if self._ai_turn() or self.board[index]:
            return
        self._place(index)

    def _place(self, index):
        self.board[index] = self.turn
        self.pops[index] = 0.0
        result, line = check_winner(self.board)
        if result:
            self._finish(result, line)
        else:
            self.turn = other(self.turn)
            self._refresh_panel()
            self._maybe_ai()
        self._animate()

    def _finish(self, result, line):
        self.result = result
        self.win_line = line
        self.scores[result] += 1
        if self.mode == "ai":
            stats = self.store.get("ttt_stats", {})
            if not isinstance(stats, dict):
                stats = {}
            entry = stats.setdefault(self.level, {"win": 0, "loss": 0, "draw": 0})
            key = {"X": "win", "O": "loss", "draw": "draw"}[result]
            entry[key] = entry.get(key, 0) + 1
            self.store.set("ttt_stats", stats)
        self._refresh_panel()

    # -------------------- ورودی --------------------
    def on_key(self, key):
        if key == "escape":
            self.app.show("menu")
        elif key in ("n", "return", "space"):
            if key == "n" or self.result is not None:
                self._new_round()
        elif key == "r":
            self._reset_scores()
        elif key in tuple("123456789"):
            self._human_play(int(key) - 1)

    @staticmethod
    def _cell_at(x, y):
        col = (x - MARGIN) // CELL
        row = (y - MARGIN) // CELL
        if 0 <= col < 3 and 0 <= row < 3:
            return int(row * 3 + col)
        return None

    def _on_click(self, event):
        cell = self._cell_at(event.x, event.y)
        if cell is not None:
            self._human_play(cell)

    def _on_motion(self, event):
        self._set_hover(self._cell_at(event.x, event.y))

    def _set_hover(self, cell):
        if cell != self.hover:
            self.hover = cell
            self._draw()

    # -------------------- انیمیشن و رسم --------------------
    def _animate(self):
        if self.anim_id is not None:
            return
        self._anim_step()

    def _anim_step(self):
        self.anim_id = None
        busy = False
        for cell in list(self.pops):
            self.pops[cell] = min(1.0, self.pops[cell] + 0.2)
            if self.pops[cell] >= 1.0:
                del self.pops[cell]
            else:
                busy = True
        if self.win_line and self.line_progress < 1.0:
            self.line_progress = min(1.0, self.line_progress + 0.08)
            busy = True
        self._draw()
        if busy:
            self.anim_id = self.after(16, self._anim_step)

    @staticmethod
    def _center(index):
        row, col = divmod(index, 3)
        return MARGIN + col * CELL + CELL / 2, MARGIN + row * CELL + CELL / 2

    def _draw(self):
        c = self.canvas
        c.delete("all")
        rounded_rect(c, 2, 2, BOARD - 2, BOARD - 2, 22, fill=PANEL,
                     outline="#22385a", width=2)

        winner_color = COLORS.get(self.result)
        can_hover = self.result is None and not self._ai_turn()
        for i in range(9):
            row, col = divmod(i, 3)
            x1 = MARGIN + col * CELL + GAP / 2
            y1 = MARGIN + row * CELL + GAP / 2
            x2, y2 = x1 + CELL - GAP, y1 + CELL - GAP
            fill = PANEL_2
            if self.win_line and i in self.win_line and winner_color:
                fill = blend(PANEL_2, winner_color, 0.22)
            elif can_hover and i == self.hover and not self.board[i]:
                fill = PANEL_3
            rounded_rect(c, x1, y1, x2, y2, 16, fill=fill, outline="")

            if self.board[i]:
                scale = 0.55 + 0.45 * self.pops.get(i, 1.0)
                faded = self.result is not None and (
                    not self.win_line or i not in self.win_line)
                color = COLORS[self.board[i]]
                if faded:
                    color = blend(color, PANEL_2, 0.55)
                self._draw_mark(i, self.board[i], color, scale)
            else:
                c.create_text(x1 + 14, y1 + 14, text=fa_num(i + 1),
                              fill="#3a5072", font=(FA, 9))
                if can_hover and i == self.hover:
                    ghost = blend(COLORS[self.turn], PANEL_3, 0.65)
                    self._draw_mark(i, self.turn, ghost, 0.9)

        if self.win_line and self.line_progress > 0:
            sx, sy = self._center(self.win_line[0])
            ex, ey = self._center(self.win_line[2])
            # خط کمی فراتر از مرکز خانه‌های اول و آخر
            sx, sy = sx - (ex - sx) * 0.12, sy - (ey - sy) * 0.12
            ex, ey = ex + (ex - sx) * 0.1, ey + (ey - sy) * 0.1
            t = self.line_progress
            c.create_line(sx, sy, sx + (ex - sx) * t, sy + (ey - sy) * t,
                          fill=TEXT, width=8, capstyle="round")

    def _draw_mark(self, index, mark, color, scale):
        c = self.canvas
        cx, cy = self._center(index)
        size = (CELL / 2 - 30) * scale
        width = max(4, 13 * scale)
        if mark == "X":
            c.create_line(cx - size, cy - size, cx + size, cy + size,
                          fill=color, width=width, capstyle="round")
            c.create_line(cx - size, cy + size, cx + size, cy - size,
                          fill=color, width=width, capstyle="round")
        else:
            c.create_oval(cx - size, cy - size, cx + size, cy + size,
                          outline=color, width=width)
