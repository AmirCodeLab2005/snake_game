"""ابزارهای مشترک: رنگ‌ها، فونت‌ها، ویجت‌ها، ذخیره‌سازی و ورودی کیبورد."""

import json
import sys
import tkinter as tk
from pathlib import Path

# -------------------- رنگ‌ها و فونت‌ها --------------------
BG = "#0b1220"
PANEL = "#111c2e"
PANEL_2 = "#17263d"
PANEL_3 = "#203453"
BORDER = "#26405f"
BOARD_BG = "#0d1728"
TEXT = "#f3f7ff"
MUTED = "#8d9fba"
DISABLED = "#4a5a73"
ACCENT = "#69a7ff"
GREEN = "#35d07f"
GREEN_LIGHT = "#a3ffbf"
RED = "#ff647c"
GOLD = "#ffd166"
PURPLE = "#b48cff"

FA = "Tahoma"
EN = "Segoe UI"

_FA_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def fa_num(value):
    """تبدیل ارقام انگلیسی به فارسی."""
    return str(value).translate(_FA_DIGITS)


def rtl(text):
    """جهت‌دهی راست‌به‌چپ متن فارسی برای Tk (هر خط جداگانه با RLE/PDF)."""
    text = str(text)
    if not any("\u0600" <= ch <= "\u06ff" for ch in text):
        return text
    return "\n".join("\u202b" + line + "\u202c" for line in text.split("\n"))


def blend(color_a, color_b, t):
    """ترکیب دو رنگ hex با نسبت t (۰ = رنگ اول، ۱ = رنگ دوم)."""
    t = max(0.0, min(1.0, t))
    a = [int(color_a[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(color_b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def rounded_rect(canvas, x1, y1, x2, y2, radius, **kwargs):
    """رسم مستطیل با گوشه‌های گرد روی Canvas."""
    r = max(0, min(radius, (x2 - x1) / 2, (y2 - y1) / 2))
    points = [
        x1 + r, y1, x1 + r, y1, x2 - r, y1, x2 - r, y1, x2, y1,
        x2, y1 + r, x2, y1 + r, x2, y2 - r, x2, y2 - r, x2, y2,
        x2 - r, y2, x2 - r, y2, x1 + r, y2, x1 + r, y2, x1, y2,
        x1, y2 - r, x1, y2 - r, x1, y1 + r, x1, y1 + r, x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


# -------------------- ورودی کیبورد --------------------
# در ویندوز از keycode استفاده می‌کنیم تا کلیدها با کیبورد فارسی هم کار کنند.
_WIN_KEYCODES = {
    37: "left", 38: "up", 39: "right", 40: "down",
    13: "return", 32: "space", 27: "escape",
}
_KEYSYMS = {
    "Up": "up", "Down": "down", "Left": "left", "Right": "right",
    "Return": "return", "KP_Enter": "return", "space": "space",
    "Escape": "escape",
}


def key_name(event):
    """نام یکسان و مستقل از زبان کیبورد برای یک رویداد کلید."""
    if sys.platform == "win32":
        code = event.keycode
        if code in _WIN_KEYCODES:
            return _WIN_KEYCODES[code]
        if 65 <= code <= 90:
            return chr(code).lower()
        if 48 <= code <= 57:
            return chr(code)
        if 96 <= code <= 105:  # اعداد نام‌پد
            return str(code - 96)
    sym = event.keysym
    if sym in _KEYSYMS:
        return _KEYSYMS[sym]
    if sym.startswith("KP_") and sym[3:].isdigit():
        return sym[3:]
    if len(sym) == 1:
        return sym.lower()
    return None


# -------------------- ذخیره‌سازی --------------------
class Store:
    """ذخیره‌ی رکوردها و تنظیمات در یک فایل JSON در پوشه‌ی کاربر."""

    def __init__(self, path=None):
        self.path = Path(path) if path else Path.home() / ".classic_games_hub.json"
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.data = data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            self.data = {}

    def get(self, key, default=None):
        return self.data.get(key, default)

    def set(self, key, value):
        self.data[key] = value
        try:
            self.path.write_text(
                json.dumps(self.data, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except OSError:
            pass  # اگر ذخیره نشد، بازی بدون رکورد دائمی ادامه می‌دهد


# -------------------- ویجت‌ها --------------------
class FlatButton(tk.Label):
    """دکمه‌ی تخت با افکت hover."""

    def __init__(self, master, text, command, *, bg=PANEL_2, fg=TEXT,
                 hover=PANEL_3, font=(FA, 9, "bold"), padx=14, pady=6):
        super().__init__(master, text=rtl(text), bg=bg, fg=fg, font=font,
                         padx=padx, pady=pady, cursor="hand2")
        self._bg, self._fg, self._hover = bg, fg, hover
        self.command = command
        self.enabled = True
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<Button-1>", self._on_click)

    def _on_enter(self, _event):
        if self.enabled:
            self.config(bg=self._hover)

    def _on_leave(self, _event):
        self.config(bg=self._bg)

    def _on_click(self, _event):
        if self.enabled and self.command:
            self.command()

    def set_enabled(self, enabled):
        self.enabled = enabled
        self.config(fg=self._fg if enabled else DISABLED,
                    cursor="hand2" if enabled else "arrow")
        if not enabled:
            self.config(bg=self._bg)


class Segmented(tk.Frame):
    """انتخابگر چندگزینه‌ای (مثل آسان / متوسط / سخت)، از راست به چپ."""

    def __init__(self, master, options, value, command=None, *, color=ACCENT):
        super().__init__(master, bg=PANEL, padx=3, pady=3)
        self.value = value
        self.command = command
        self.color = color
        self.enabled = True
        self.items = {}
        for option_value, label in options:
            item = tk.Label(self, text=rtl(label), font=(FA, 9, "bold"),
                            padx=12, pady=4, cursor="hand2")
            item.pack(side="right")
            item.bind("<Button-1>", lambda _e, v=option_value: self._on_click(v))
            item.bind("<Enter>", lambda _e, v=option_value: self._hover(v, True))
            item.bind("<Leave>", lambda _e, v=option_value: self._hover(v, False))
            self.items[option_value] = item
        self._refresh()

    def _on_click(self, value):
        if not self.enabled or value == self.value:
            return
        self.value = value
        self._refresh()
        if self.command:
            self.command(value)

    def _hover(self, value, inside):
        if self.enabled and value != self.value:
            self.items[value].config(bg=PANEL_2 if inside else PANEL)

    def set(self, value):
        self.value = value
        self._refresh()

    def set_enabled(self, enabled):
        self.enabled = enabled
        self._refresh()

    def _refresh(self):
        for value, item in self.items.items():
            if value == self.value:
                bg = self.color if self.enabled else PANEL_3
                fg = BG if self.enabled else MUTED
            else:
                bg = PANEL
                fg = MUTED if self.enabled else DISABLED
            item.config(bg=bg, fg=fg, cursor="hand2" if self.enabled else "arrow")
