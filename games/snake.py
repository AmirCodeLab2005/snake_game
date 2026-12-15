"""بازی مار با سطح سختی، موانع، غذای ویژه، توقف و رکورد دائمی."""

import random
import tkinter as tk
from math import cos, radians, sin

from .common import (
    ACCENT, BG, BOARD_BG, BORDER, EN, FA, GOLD, GREEN_LIGHT, MUTED, PANEL,
    PURPLE, RED, TEXT, FlatButton, Segmented, blend, fa_num, rounded_rect, rtl,
)

# -------------------- تنظیمات بازی --------------------
CELL = 22
COLS = 28
ROWS = 22
WIDTH = COLS * CELL
HEIGHT = ROWS * CELL

DIFFICULTIES = {
    "easy": {"label": "آسان", "start": 150, "min": 90, "step": 2,
             "obstacles": 0, "bonus_every": 4},
    "normal": {"label": "متوسط", "start": 120, "min": 65, "step": 2,
               "obstacles": 0, "bonus_every": 5},
    "hard": {"label": "سخت", "start": 95, "min": 50, "step": 3,
             "obstacles": 18, "bonus_every": 6},
}
ORDER = ("easy", "normal", "hard")

DIRECTIONS = {
    "up": (0, -1), "w": (0, -1),
    "down": (0, 1), "s": (0, 1),
    "left": (-1, 0), "a": (-1, 0),
    "right": (1, 0), "d": (1, 0),
}

FOOD_POINTS = 10
BONUS_POINTS = 50
BONUS_TICKS = 55          # مدت زمان ماندن غذای طلایی (تعداد حرکت)
FOODS_PER_LEVEL = 5
POPUP_TICKS = 14
MAX_QUEUED_TURNS = 3

CHECKER_A = "#0d1728"
CHECKER_B = "#101c31"
ROCK = "#3b4b66"
ROCK_LIGHT = "#5a6e90"
TAIL = "#1b8550"
EYE = "#10251c"


class SnakeScreen(tk.Frame):
    TITLE = "SNAKE • بازی مار"

    def __init__(self, master, app):
        super().__init__(master, bg=BG, padx=18, pady=16)
        self.app = app
        self.store = app.store
        saved = self.store.get("snake_difficulty", "normal")
        self.difficulty = saved if saved in DIFFICULTIES else "normal"
        self.wrap = bool(self.store.get("snake_wrap", False))
        self.timer_id = None
        self.state = "ready"  # ready, playing, paused, over
        self._build_ui()
        self._reset_round()

    def destroy(self):
        self._cancel_timer()
        super().destroy()

    # -------------------- رابط کاربری --------------------
    def _build_ui(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", pady=(0, 10))

        title = tk.Frame(top, bg=BG)
        title.pack(side="left")
        tk.Label(title, text="SNAKE", font=(EN, 24, "bold"),
                 bg=BG, fg=TEXT).pack(anchor="w")
        tk.Label(title, text=rtl("بازی کلاسیک مار"), font=(FA, 9),
                 bg=BG, fg=MUTED).pack(anchor="w")

        stats = tk.Frame(top, bg=BG)
        stats.pack(side="right")
        self.score_value = self._stat(stats, "امتیاز", GREEN_LIGHT)
        self.best_value = self._stat(stats, "رکورد", GOLD)
        self.level_value = self._stat(stats, "مرحله", ACCENT)

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", pady=(0, 10))
        tk.Label(bar, text=rtl("سطح:"), font=(FA, 9), bg=BG,
                 fg=MUTED).pack(side="right", padx=(6, 0))
        self.level_select = Segmented(
            bar, [(key, DIFFICULTIES[key]["label"]) for key in ORDER],
            self.difficulty, self._set_difficulty,
        )
        self.level_select.pack(side="right")
        self.wrap_button = FlatButton(bar, "", self._toggle_wrap)
        self.wrap_button.pack(side="right", padx=(0, 10))

        FlatButton(bar, "بازگشت به منو",
                   lambda: self.app.show("menu")).pack(side="left")
        self.pause_button = FlatButton(bar, "توقف", self._toggle_pause)
        self.pause_button.pack(side="left", padx=(8, 0))

        self.board_frame = tk.Frame(self, bg=BORDER, padx=3, pady=3)
        self.board_frame.pack()
        self.canvas = tk.Canvas(self.board_frame, width=WIDTH, height=HEIGHT,
                                bg=BOARD_BG, highlightthickness=0)
        self.canvas.pack()

        bottom = tk.Frame(self, bg=BG)
        bottom.pack(fill="x", pady=(10, 0))
        self.status = tk.Label(bottom, text="", font=(FA, 9, "bold"),
                               bg=BG, fg=GOLD)
        self.status.pack(side="right")
        tk.Label(
            bottom,
            text=rtl("حرکت: جهت‌ها یا WASD   •   توقف: Space   •   منو: Esc"),
            font=(FA, 8), bg=BG, fg=MUTED,
        ).pack(side="left")

    @staticmethod
    def _stat(parent, label, color):
        box = tk.Frame(parent, bg=PANEL, padx=12, pady=5)
        box.pack(side="right", padx=(8, 0))
        value = tk.Label(box, text="۰", font=(EN, 15, "bold"), bg=PANEL,
                         fg=color, width=4)
        value.pack()
        tk.Label(box, text=rtl(label), font=(FA, 8), bg=PANEL, fg=MUTED).pack()
        return value

    def _refresh_controls(self):
        editable = self.state in ("ready", "over")
        self.level_select.set(self.difficulty)
        self.level_select.set_enabled(editable)
        self.wrap_button.set_enabled(editable)
        self.wrap_button.config(
            text=rtl("دیوار عبوری: " + ("روشن" if self.wrap else "خاموش")))
        self.board_frame.config(bg=ACCENT if self.wrap else BORDER)
        self.pause_button.set_enabled(self.state in ("playing", "paused"))
        self.pause_button.config(
            text=rtl("ادامه" if self.state == "paused" else "توقف"))

    def _set_status(self, text, color=GOLD):
        self.status.config(text=rtl(text), fg=color)

    @property
    def config_(self):
        return DIFFICULTIES[self.difficulty]

    @property
    def best(self):
        return int(self.store.get("snake_best", {}).get(self.difficulty, 0))

    def _update_stats(self):
        self.score_value.config(text=fa_num(self.score))
        self.best_value.config(text=fa_num(max(self.best, self.score)))
        self.level_value.config(text=fa_num(self.eaten // FOODS_PER_LEVEL + 1))

    # -------------------- تنظیمات --------------------
    def _set_difficulty(self, value):
        if self.state not in ("ready", "over"):
            self.level_select.set(self.difficulty)
            return
        self.difficulty = value
        self.store.set("snake_difficulty", value)
        self.state = "ready"
        self._reset_round()

    def _toggle_wrap(self):
        if self.state not in ("ready", "over"):
            return
        self.wrap = not self.wrap
        self.store.set("snake_wrap", self.wrap)
        self.state = "ready"
        self._reset_round()

    # -------------------- منطق بازی --------------------
    def _reset_round(self):
        cx, cy = COLS // 2, ROWS // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]
        self.direction = (1, 0)
        self.turns = []
        self.obstacles = self._make_obstacles()
        self.bonus = None          # [خانه، حرکت‌های باقی‌مانده]
        self.food = None
        self.food = self._free_cell()
        self.score = 0
        self.eaten = 0
        self.speed = self.config_["start"]
        self.popups = []
        self.dead = False
        self.new_record = False
        self._update_stats()
        self._refresh_controls()
        if self.state == "ready":
            self._set_status("برای شروع Enter یا Space را بزن")
        self._draw_background()
        self._draw()

    def _make_obstacles(self):
        """موانع پراکنده که هیچ‌وقت خانه‌ای را محصور نمی‌کنند."""
        count = self.config_["obstacles"]
        cx, cy = COLS // 2, ROWS // 2
        cells = [
            (x, y)
            for x in range(1, COLS - 1)
            for y in range(1, ROWS - 1)
            if y != cy and not (abs(x - cx) <= 5 and abs(y - cy) <= 3)
        ]
        random.shuffle(cells)
        obstacles, blocked = set(), set()
        for x, y in cells:
            if len(obstacles) >= count:
                break
            if (x, y) in blocked:
                continue
            obstacles.add((x, y))
            blocked.update((x + dx, y + dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1))
        return obstacles

    def _free_cell(self):
        taken = set(self.snake) | self.obstacles
        if self.food:
            taken.add(self.food)
        if self.bonus:
            taken.add(self.bonus[0])
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in taken]
        return random.choice(free) if free else None

    def on_key(self, key):
        if key == "escape":
            self.app.show("menu")
        elif key in ("return", "space", "p"):
            if self.state in ("ready", "over"):
                self._start()
            elif key != "return" or self.state == "paused":
                self._toggle_pause()
        elif key in DIRECTIONS:
            if self.state == "playing":
                self._queue_turn(DIRECTIONS[key])
        elif key in ("1", "2", "3") and self.state in ("ready", "over"):
            self._set_difficulty(ORDER[int(key) - 1])
        elif key == "t":
            self._toggle_wrap()

    def _queue_turn(self, new_dir):
        last = self.turns[-1] if self.turns else self.direction
        if new_dir == last or new_dir == (-last[0], -last[1]):
            return
        if len(self.turns) < MAX_QUEUED_TURNS:
            self.turns.append(new_dir)

    def _start(self):
        self._cancel_timer()
        self.state = "playing"
        self._reset_round()
        self._set_status("غذا بخور و مراقب برخوردها باش!", ACCENT)
        self._schedule_tick()

    def _toggle_pause(self):
        if self.state == "playing":
            self.state = "paused"
            self._cancel_timer()
            self._set_status("بازی متوقف شد", GOLD)
        elif self.state == "paused":
            self.state = "playing"
            self._set_status("ادامه‌ی بازی...", ACCENT)
            self._schedule_tick()
        else:
            return
        self._refresh_controls()
        self._draw()

    def _schedule_tick(self):
        self._cancel_timer()
        self.timer_id = self.after(self.speed, self._tick)

    def _cancel_timer(self):
        if self.timer_id is not None:
            try:
                self.after_cancel(self.timer_id)
            except tk.TclError:
                pass
            self.timer_id = None

    def _tick(self):
        self.timer_id = None
        if self.state != "playing":
            return

        if self.turns:
            self.direction = self.turns.pop(0)
        hx, hy = self.snake[0]
        dx, dy = self.direction
        nx, ny = hx + dx, hy + dy

        if self.wrap:
            nx, ny = nx % COLS, ny % ROWS
        elif not (0 <= nx < COLS and 0 <= ny < ROWS):
            self._game_over()
            return

        head = (nx, ny)
        eats_food = head == self.food
        eats_bonus = self.bonus is not None and head == self.bonus[0]
        body = self.snake if (eats_food or eats_bonus) else self.snake[:-1]
        if head in body or head in self.obstacles:
            self._game_over()
            return

        self.snake.insert(0, head)
        if eats_food:
            self._eat_food(head)
        elif eats_bonus:
            self.bonus = None
            self.score += BONUS_POINTS
            self._popup(head, f"+{BONUS_POINTS}", GOLD)
        else:
            self.snake.pop()

        if self.bonus is not None:
            self.bonus[1] -= 1
            if self.bonus[1] <= 0:
                self.bonus = None

        for popup in self.popups:
            popup[3] -= 1
        self.popups = [p for p in self.popups if p[3] > 0]

        self._update_stats()
        if self.food is None:  # صفحه پر شد!
            self._game_over(won=True)
            return
        self._draw()
        self._schedule_tick()

    def _eat_food(self, head):
        self.eaten += 1
        self.score += FOOD_POINTS
        self._popup(head, f"+{FOOD_POINTS}", GREEN_LIGHT)
        cfg = self.config_
        self.speed = max(cfg["min"], self.speed - cfg["step"])
        if self.eaten % FOODS_PER_LEVEL == 0:
            level = self.eaten // FOODS_PER_LEVEL + 1
            self._set_status(f"مرحله‌ی {fa_num(level)}! سرعت بیشتر شد", PURPLE)
        self.food = None
        if self.eaten % cfg["bonus_every"] == 0 and self.bonus is None:
            cell = self._free_cell()
            if cell:
                self.bonus = [cell, BONUS_TICKS]
        self.food = self._free_cell()

    def _popup(self, cell, text, color):
        x = cell[0] * CELL + CELL / 2
        y = cell[1] * CELL + CELL / 2
        self.popups.append([x, y, text, POPUP_TICKS, color])

    def _game_over(self, won=False):
        self._cancel_timer()
        self.state = "over"
        self.dead = not won
        best = self.store.get("snake_best", {})
        if not isinstance(best, dict):
            best = {}
        if self.score > int(best.get(self.difficulty, 0)):
            best[self.difficulty] = self.score
            self.store.set("snake_best", best)
            self.new_record = self.score > 0
        if won:
            self._set_status("فوق‌العاده! کل صفحه را پر کردی", GOLD)
        elif self.new_record:
            self._set_status("رکورد جدید! Enter برای بازی دوباره", GOLD)
        else:
            self._set_status("باختی! Enter برای بازی دوباره", RED)
        self._update_stats()
        self._refresh_controls()
        self._draw()

    # -------------------- رسم --------------------
    def _draw_background(self):
        c = self.canvas
        c.delete("bg")
        for x in range(COLS):
            for y in range(ROWS):
                color = CHECKER_A if (x + y) % 2 == 0 else CHECKER_B
                c.create_rectangle(x * CELL, y * CELL, (x + 1) * CELL,
                                   (y + 1) * CELL, fill=color, width=0,
                                   tags="bg")
        for x, y in self.obstacles:
            x1, y1 = x * CELL + 1, y * CELL + 1
            rounded_rect(c, x1, y1, x1 + CELL - 2, y1 + CELL - 2, 6,
                         fill=ROCK, outline="", tags="bg")
            rounded_rect(c, x1 + 4, y1 + 3, x1 + CELL - 9, y1 + 9, 3,
                         fill=ROCK_LIGHT, outline="", tags="bg")
        c.tag_lower("bg")

    def _draw(self):
        c = self.canvas
        c.delete("dyn")

        if self.food:
            self._draw_apple(*self.food)
        if self.bonus:
            self._draw_bonus()
        self._draw_snake()

        for x, y, text, ttl, color in self.popups:
            rise = (POPUP_TICKS - ttl) * 2
            c.create_text(x, y - 10 - rise, text=text, fill=color,
                          font=(EN, 11, "bold"), tags="dyn")

        if self.state != "playing":
            self._draw_overlay()

    def _draw_apple(self, x, y):
        c = self.canvas
        x1, y1 = x * CELL, y * CELL
        c.create_oval(x1 + 3, y1 + 5, x1 + CELL - 3, y1 + CELL - 2,
                      fill=RED, outline="", tags="dyn")
        c.create_oval(x1 + 6, y1 + 8, x1 + 10, y1 + 12,
                      fill="#ffc2cc", outline="", tags="dyn")
        c.create_line(x1 + CELL / 2, y1 + 6, x1 + CELL / 2 + 1, y1 + 2,
                      fill="#7a4b2a", width=2, tags="dyn")
        c.create_oval(x1 + CELL / 2 + 1, y1 + 1, x1 + CELL / 2 + 8, y1 + 6,
                      fill="#3ecf6e", outline="", tags="dyn")

    def _draw_bonus(self):
        c = self.canvas
        (x, y), ticks = self.bonus
        cx, cy = x * CELL + CELL / 2, y * CELL + CELL / 2
        points = []
        for i in range(10):
            radius = 9 if i % 2 == 0 else 4
            angle = -90 + i * 36
            points += [cx + radius * cos(radians(angle)),
                       cy + radius * sin(radians(angle))]
        c.create_polygon(points, fill=GOLD, outline="#fff1c2", tags="dyn")
        extent = 359.9 * ticks / BONUS_TICKS
        c.create_arc(cx - 13, cy - 13, cx + 13, cy + 13, start=90,
                     extent=extent, style="arc", outline=GOLD, width=2,
                     tags="dyn")

    def _draw_snake(self):
        c = self.canvas
        n = len(self.snake)
        for i in range(n - 1, -1, -1):
            x, y = self.snake[i]
            x1, y1 = x * CELL, y * CELL
            if i == 0:
                color = RED if self.dead else GREEN_LIGHT
                pad = 1
            else:
                color = blend("#5fe39a", TAIL, i / max(1, n - 1))
                pad = 2 if i < n - 1 else 4
            rounded_rect(c, x1 + pad, y1 + pad, x1 + CELL - pad,
                         y1 + CELL - pad, 7, fill=color, outline="",
                         tags="dyn")

        # چشم‌ها رو به جهت حرکت
        hx, hy = self.snake[0]
        cx, cy = hx * CELL + CELL / 2, hy * CELL + CELL / 2
        dx, dy = self.direction
        px, py = -dy, dx
        for side in (-1, 1):
            ex = cx + dx * 4 + px * 5 * side
            ey = cy + dy * 4 + py * 5 * side
            c.create_oval(ex - 3, ey - 3, ex + 3, ey + 3, fill="white",
                          outline="", tags="dyn")
            c.create_oval(ex - 1.5 + dx, ey - 1.5 + dy, ex + 1.5 + dx,
                          ey + 1.5 + dy, fill=EYE, outline="", tags="dyn")

    def _draw_overlay(self):
        c = self.canvas
        c.create_rectangle(0, 0, WIDTH, HEIGHT, fill="#07101d",
                           stipple="gray50", outline="", tags="dyn")
        card_w, card_h = 400, 190
        x1 = (WIDTH - card_w) / 2
        y1 = (HEIGHT - card_h) / 2
        rounded_rect(c, x1, y1, x1 + card_w, y1 + card_h, 18, fill=PANEL,
                     outline="#2b4566", width=2, tags="dyn")

        level = self.config_["label"]
        wrap = "روشن" if self.wrap else "خاموش"
        if self.state == "ready":
            lines = [
                ("آماده‌ای؟", GREEN_LIGHT, 21),
                ("Enter یا Space برای شروع", TEXT, 11),
                (f"سطح: {level}   •   دیوار عبوری: {wrap}", ACCENT, 9),
                ("تغییر سطح: ۱ ۲ ۳   •   دیوار عبوری: T", MUTED, 9),
            ]
        elif self.state == "paused":
            lines = [
                ("توقف", GOLD, 21),
                ("برای ادامه Space یا Enter را بزن", TEXT, 11),
                (f"امتیاز فعلی: {fa_num(self.score)}", ACCENT, 10),
                ("Esc: بازگشت به منو", MUTED, 9),
            ]
        else:
            headline = ("رکورد جدید!", GOLD) if self.new_record else ("بازی تمام شد!", RED)
            lines = [
                (headline[0], headline[1], 21),
                (f"امتیاز: {fa_num(self.score)}   •   طول مار: {fa_num(len(self.snake))}", TEXT, 11),
                (f"رکورد سطح {level}: {fa_num(self.best)}", GOLD, 10),
                ("Enter برای بازی دوباره   •   ۱ ۲ ۳ تغییر سطح", MUTED, 9),
            ]

        offsets = (45, 95, 128, 160)
        for (text, color, size), dy in zip(lines, offsets):
            weight = "bold" if size >= 21 else "normal"
            c.create_text(WIDTH / 2, y1 + dy, text=rtl(text), fill=color,
                          font=(FA, size, weight), tags="dyn")

