import random
import tkinter as tk

# -------------------- تنظیمات بازی --------------------
CELL = 22
COLS = 28
ROWS = 22
BOARD_W = COLS * CELL
BOARD_H = ROWS * CELL
START_SPEED = 125
MIN_SPEED = 68
SPEED_STEP = 2

BG = "#0b1220"
PANEL = "#111c2e"
GRID = "#142238"
SNAKE_HEAD = "#a3ffbf"
SNAKE_BODY = "#35d07f"
FOOD = "#ff647c"
TEXT = "#f3f7ff"
MUTED = "#9aabc4"
ACCENT = "#69a7ff"
GOLD = "#ffd166"


class SnakeGame:
    def __init__(self, root):
        self.root = root
        self.root.title("SNAKE • بازی مار")
        self.root.configure(bg=BG)
        self.root.resizable(False, False)

        self.timer_id = None
        self.state = "ready"  # ready, playing, over
        self.score = 0
        self.best = 0

        self._build_ui()
        self._bind_keys()
        self._reset_round()
        self._draw()
        self.root.after(100, self.canvas.focus_set)

    def _build_ui(self):
        outer = tk.Frame(self.root, bg=BG, padx=18, pady=16)
        outer.pack()

        top = tk.Frame(outer, bg=BG)
        top.pack(fill="x", pady=(0, 12))

        title_area = tk.Frame(top, bg=BG)
        title_area.pack(side="left")

        tk.Label(
            title_area, text="SNAKE", font=("Segoe UI", 23, "bold"),
            bg=BG, fg=TEXT
        ).pack(anchor="w")
        tk.Label(
            title_area, text="بازی کلاسیک مار", font=("Tahoma", 9),
            bg=BG, fg=MUTED
        ).pack(anchor="w")

        stats = tk.Frame(top, bg=PANEL, padx=15, pady=9)
        stats.pack(side="right")

        self.score_value = tk.Label(
            stats, text="۰", font=("Segoe UI", 17, "bold"),
            bg=PANEL, fg=SNAKE_HEAD
        )
        self.score_value.grid(row=0, column=1, padx=(10, 0))
        tk.Label(
            stats, text="امتیاز", font=("Tahoma", 9),
            bg=PANEL, fg=MUTED
        ).grid(row=0, column=0)

        self.best_value = tk.Label(
            stats, text="۰", font=("Segoe UI", 11, "bold"),
            bg=PANEL, fg=GOLD
        )
        self.best_value.grid(row=1, column=1, padx=(10, 0), pady=(3, 0))
        tk.Label(
            stats, text="بهترین", font=("Tahoma", 8),
            bg=PANEL, fg=MUTED
        ).grid(row=1, column=0, pady=(3, 0))

        board_frame = tk.Frame(outer, bg="#20334d", padx=3, pady=3)
        board_frame.pack()

        self.canvas = tk.Canvas(
            board_frame, width=BOARD_W, height=BOARD_H,
            bg="#0d1728", highlightthickness=0
        )
        self.canvas.pack()

        bottom = tk.Frame(outer, bg=BG)
        bottom.pack(fill="x", pady=(12, 0))

        self.status = tk.Label(
            bottom, text="برای شروع، کلید Enter را بزن",
            font=("Tahoma", 9, "bold"), bg=BG, fg=GOLD
        )
        self.status.pack(side="left")

        controls = tk.Label(
            bottom, text="حرکت: ← ↑ ↓ →   |   شروع دوباره: Enter",
            font=("Tahoma", 8), bg=BG, fg=MUTED
        )
        controls.pack(side="right")

    def _bind_keys(self):
        self.root.bind("<Return>", self._on_enter)
        self.root.bind("<KP_Enter>", self._on_enter)
        self.root.bind("<Up>", lambda e: self._change_direction(0, -1))
        self.root.bind("<Down>", lambda e: self._change_direction(0, 1))
        self.root.bind("<Left>", lambda e: self._change_direction(-1, 0))
        self.root.bind("<Right>", lambda e: self._change_direction(1, 0))

        # کلیدهای WASD هم برای راحتی فعال هستند
        self.root.bind("<w>", lambda e: self._change_direction(0, -1))
        self.root.bind("<s>", lambda e: self._change_direction(0, 1))
        self.root.bind("<a>", lambda e: self._change_direction(-1, 0))
        self.root.bind("<d>", lambda e: self._change_direction(1, 0))

    @staticmethod
    def _fa_num(number):
        return str(number).translate(str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹"))

    def _reset_round(self):
        center_x, center_y = COLS // 2, ROWS // 2
        self.snake = [
            (center_x, center_y),
            (center_x - 1, center_y),
            (center_x - 2, center_y),
        ]
        self.direction = (1, 0)
        self.next_direction = (1, 0)
        self.food = self._new_food()
        self.score = 0
        self.speed = START_SPEED
        self.score_value.config(text=self._fa_num(self.score))
        self.best_value.config(text=self._fa_num(self.best))

    def _new_food(self):
        free_cells = [
            (x, y)
            for x in range(COLS)
            for y in range(ROWS)
            if (x, y) not in self.snake
        ]
        return random.choice(free_cells) if free_cells else None

    def _on_enter(self, _event=None):
        if self.state in ("ready", "over"):
            self._start_new_game()

    def _start_new_game(self):
        self._cancel_timer()
        self._reset_round()
        self.state = "playing"
        self.status.config(text="بازی شروع شد! مراقب برخورد با دیوار و بدنت باش", fg=ACCENT)
        self._draw()
        self._schedule_tick()

    def _change_direction(self, dx, dy):
        if self.state != "playing":
            return

        # جلوگیری از برگشت ۱۸۰ درجه و برخورد فوری با بدن
        if (dx, dy) == (-self.direction[0], -self.direction[1]):
            return
        if (dx, dy) == (-self.next_direction[0], -self.next_direction[1]):
            return

        self.next_direction = (dx, dy)

    def _schedule_tick(self):
        self._cancel_timer()
        self.timer_id = self.root.after(self.speed, self._tick)

    def _cancel_timer(self):
        if self.timer_id is not None:
            try:
                self.root.after_cancel(self.timer_id)
            except tk.TclError:
                pass
            self.timer_id = None

    def _tick(self):
        self.timer_id = None
        if self.state != "playing":
            return

        self.direction = self.next_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        eating = new_head == self.food
        wall_hit = not (0 <= new_head[0] < COLS and 0 <= new_head[1] < ROWS)
        body = self.snake if eating else self.snake[:-1]
        self_hit = new_head in body

        if wall_hit or self_hit:
            self._game_over()
            return

        self.snake.insert(0, new_head)

        if eating:
            self.score += 10
            self.best = max(self.best, self.score)
            self.score_value.config(text=self._fa_num(self.score))
            self.best_value.config(text=self._fa_num(self.best))
            self.food = self._new_food()
            self.speed = max(MIN_SPEED, self.speed - SPEED_STEP)
            if self.food is None:
                self.state = "over"
                self.status.config(text="عالی بود! تمام صفحه را پر کردی؛ Enter برای بازی دوباره", fg=GOLD)
                self._draw()
                return
        else:
            self.snake.pop()

        self._draw()
        self._schedule_tick()

    def _game_over(self):
        self.state = "over"
        self.status.config(
            text="بازی تمام شد! برای شروع دوباره Enter را بزن",
            fg=FOOD
        )
        self._draw()

    def _rounded_rect(self, x1, y1, x2, y2, radius, **kwargs):
        points = [
            x1 + radius, y1,
            x2 - radius, y1,
            x2, y1,
            x2, y1 + radius,
            x2, y2 - radius,
            x2, y2,
            x2 - radius, y2,
            x1 + radius, y2,
            x1, y2,
            x1, y2 - radius,
            x1, y1 + radius,
            x1, y1,
        ]
        return self.canvas.create_polygon(points, smooth=True, **kwargs)

    def _draw(self):
        self.canvas.delete("all")

        # پس‌زمینه و شبکه
        for x in range(0, BOARD_W, CELL):
            self.canvas.create_line(x, 0, x, BOARD_H, fill=GRID)
        for y in range(0, BOARD_H, CELL):
            self.canvas.create_line(0, y, BOARD_W, y, fill=GRID)

        # غذا
        if self.food:
            fx, fy = self.food
            cx = fx * CELL + CELL // 2
            cy = fy * CELL + CELL // 2
            self.canvas.create_oval(
                cx - 9, cy - 9, cx + 9, cy + 9,
                fill=FOOD, outline=""
            )
            self.canvas.create_oval(
                cx - 4, cy - 6, cx, cy - 2,
                fill="#ffd5dc", outline=""
            )

        # بدن مار
        for index, (sx, sy) in enumerate(reversed(self.snake)):
            x1, y1 = sx * CELL + 2, sy * CELL + 2
            x2, y2 = x1 + CELL - 4, y1 + CELL - 4
            color = SNAKE_HEAD if index == len(self.snake) - 1 else SNAKE_BODY
            self._rounded_rect(
                x1, y1, x2, y2, 6, fill=color, outline=""
            )

        # چشم‌های سر مار
        hx, hy = self.snake[0]
        cx = hx * CELL + CELL // 2
        cy = hy * CELL + CELL // 2
        dx, dy = self.direction
        if dx != 0:
            eye_x = cx + (5 if dx > 0 else -5)
            self.canvas.create_oval(eye_x - 2, cy - 5, eye_x + 2, cy - 1, fill="#10251c", outline="")
            self.canvas.create_oval(eye_x - 2, cy + 1, eye_x + 2, cy + 5, fill="#10251c", outline="")
        else:
            eye_y = cy + (5 if dy > 0 else -5)
            self.canvas.create_oval(cx - 5, eye_y - 2, cx - 1, eye_y + 2, fill="#10251c", outline="")
            self.canvas.create_oval(cx + 1, eye_y - 2, cx + 5, eye_y + 2, fill="#10251c", outline="")

        # صفحه شروع و پایان
        if self.state in ("ready", "over"):
            self.canvas.create_rectangle(
                0, 0, BOARD_W, BOARD_H,
                fill="#07101d", stipple="gray50", outline=""
            )
            card_w, card_h = 390, 160
            x1 = (BOARD_W - card_w) // 2
            y1 = (BOARD_H - card_h) // 2
            self._rounded_rect(
                x1, y1, x1 + card_w, y1 + card_h, 18,
                fill=PANEL, outline="#2b4566", width=2
            )
            if self.state == "ready":
                headline = "آماده‌ای؟"
                subline = "با Enter بازی را شروع کن"
                color = SNAKE_HEAD
            else:
                headline = "بازی تمام شد!"
                subline = "برای بازی دوباره Enter را بزن"
                color = FOOD

            self.canvas.create_text(
                BOARD_W // 2, y1 + 53, text=headline,
                fill=color, font=("Tahoma", 21, "bold")
            )
            self.canvas.create_text(
                BOARD_W // 2, y1 + 99, text=subline,
                fill=TEXT, font=("Tahoma", 11)
            )
            self.canvas.create_text(
                BOARD_W // 2, y1 + 130,
                text="حرکت با کلیدهای جهت‌دار کیبورد",
                fill=MUTED, font=("Tahoma", 9)
            )


if __name__ == "__main__":
    app_root = tk.Tk()
    game = SnakeGame(app_root)
    app_root.mainloop()
