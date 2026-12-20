"""
Fear-themed GUI for ohms_law_calculator.py

The original calculator file is NOT modified. This window simply imports its
ohms_law() function and answers the prompts it asks (input()) with whatever
you type into the fields, then shows what it prints.
"""
import builtins
import io
import os
import tkinter as tk
from contextlib import redirect_stdout
from tkinter import font as tkfont

from PIL import Image, ImageDraw, ImageFilter, ImageTk

import ohms_law_calculator  # <- your original, unchanged code

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1200, 744

# ---- palette (pulled from the artwork) ------------------------------------
PANEL_TINT = (28, 10, 58)
ACCENT = "#c77dff"
ACCENT_HI = "#e0aaff"
PINK = "#f15bb5"
TEXT = "#f3e8ff"
MUTED = "#b79ddb"
FIELD_BG = "#2b1457"
BTN_IDLE = "#3b1d73"
BTN_HOVER = "#5a2fa3"
ERR = "#ff8fab"

# ---- the three modes of the original menu ---------------------------------
MODES = {
    "1": {"tab": "Voltage", "formula": "V  =  I × R",
          "fields": ["Current (A)", "Resistance (Ohms)"]},
    "2": {"tab": "Current", "formula": "I  =  V ÷ R",
          "fields": ["Voltage (V)", "Resistance (Ohms)"]},
    "3": {"tab": "Resistance", "formula": "R  =  V ÷ I",
          "fields": ["Voltage (V)", "Current (A)"]},
}


def run_original(choice, a, b):
    """Call the untouched ohms_law() and capture what it prints."""
    answers = iter([choice, a, b])
    real_input = builtins.input
    builtins.input = lambda prompt="": next(answers)
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            ohms_law_calculator.ohms_law()
    finally:
        builtins.input = real_input
    lines = [ln.strip() for ln in buf.getvalue().splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def cut_out_character(path):
    """fear.png has a white backdrop - make it transparent and crop it."""
    im = Image.open(path).convert("RGB")
    probe = im.copy()
    magenta = (255, 0, 255)
    for corner in [(0, 0), (im.width - 1, 0), (0, im.height - 1),
                   (im.width - 1, im.height - 1)]:
        ImageDraw.floodfill(probe, corner, magenta, thresh=28)
    mask = probe.convert("RGB").point(lambda v: v)  # keep as RGB for compare
    px = mask.load()
    alpha = Image.new("L", im.size, 255)
    ap = alpha.load()
    for y in range(im.height):
        for x in range(im.width):
            if px[x, y] == magenta:
                ap[x, y] = 0
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    out = im.convert("RGBA")
    out.putalpha(alpha)
    return out.crop(out.getchannel("A").getbbox())


def pick_font():
    fams = set(tkfont.families())
    for f in ("Segoe UI", "SF Pro Display", "Helvetica Neue", "Inter",
              "DM Sans", "Open Sans", "Helvetica", "Arial"):
        if f in fams:
            return f
    return "TkDefaultFont"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Fear's Ohm's Law Calculator")
        self.resizable(False, False)
        self.geometry(f"{W}x{H}")

        self.font = pick_font()
        self.mode = "1"
        self.hover = None
        self.result_text = "—"
        self.result_is_error = False

        self._build_artwork()
        self.canvas = tk.Canvas(self, width=W, height=H, highlightthickness=0, bd=0)
        self.canvas.pack()
        self.canvas.create_image(0, 0, image=self.bg_tk, anchor="nw")
        self.canvas.create_image(self.fear_pos[0], self.fear_pos[1],
                                 image=self.fear_tk, anchor="nw")

        self._build_fields()
        self.draw_ui()

        self.bind("<Return>", lambda e: self.calculate())
        self.entry1.focus_set()

    # ---------------------------------------------------------------- art
    def _build_artwork(self):
        bg = Image.open(os.path.join(HERE, "fearbackground.png")).convert("RGBA").resize((W, H))

        # frosted-glass panel on the left
        self.px0, self.py0, self.px1, self.py1 = 60, 78, 640, 666
        box = (self.px0, self.py0, self.px1, self.py1)
        region = bg.crop(box).filter(ImageFilter.GaussianBlur(10))
        tint = Image.new("RGBA", region.size, PANEL_TINT + (196,))
        region = Image.alpha_composite(region, tint)
        m = Image.new("L", region.size, 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, region.width - 1, region.height - 1),
                                            radius=34, fill=255)
        # soft shadow
        shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rounded_rectangle(
            (self.px0 + 4, self.py0 + 10, self.px1 + 4, self.py1 + 10),
            radius=34, fill=(10, 0, 30, 120))
        bg = Image.alpha_composite(bg, shadow.filter(ImageFilter.GaussianBlur(16)))
        bg.paste(region, (self.px0, self.py0), m)
        ImageDraw.Draw(bg).rounded_rectangle(box, radius=34,
                                             outline=(199, 125, 255, 150), width=2)
        self.bg_tk = ImageTk.PhotoImage(bg.convert("RGB"))

        # Fear on the right
        fear = cut_out_character(os.path.join(HERE, "fear.png"))
        target_h = 500
        scale = target_h / fear.height
        fear = fear.resize((int(fear.width * scale), target_h), Image.LANCZOS)
        self.fear_tk = ImageTk.PhotoImage(fear)
        self.fear_pos = (W - fear.width - 30, H - fear.height - 62)

    # ------------------------------------------------------------ helpers
    def rrect(self, x0, y0, x1, y1, r, **kw):
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1,
               x1 - r, y1, x0 + r, y1, x0, y1, x0, y1 - r, x0, y0 + r, x0, y0]
        return self.canvas.create_polygon(pts, smooth=True, **kw)

    def _build_fields(self):
        def make():
            return tk.Entry(self, font=(self.font, 15), bg=FIELD_BG, fg=TEXT,
                            insertbackground=ACCENT_HI, relief="flat", bd=0,
                            highlightthickness=2, highlightbackground="#5b3a9a",
                            highlightcolor=ACCENT, justify="left")

        self.entry1, self.entry2 = make(), make()
        self.canvas_window_ids = []

    # ---------------------------------------------------------------- ui
    def draw_ui(self):
        c = self.canvas
        c.delete("ui")
        cx = (self.px0 + self.px1) // 2
        F = self.font

        c.create_text(cx, 122, text="OHM'S LAW CALCULATOR", fill=TEXT,
                      font=(F, 25, "bold"), tags="ui")
        c.create_text(cx, 158, text="Don't be afraid of the numbers!", fill=MUTED,
                      font=(F, 12, "italic"), tags="ui")

        # mode tabs
        self.tabs = {}
        x = 90
        for key, info in MODES.items():
            x0, x1, y0, y1 = x, x + 166, 188, 232
            sel = key == self.mode
            fill = ACCENT if sel else (BTN_HOVER if self.hover == ("tab", key) else BTN_IDLE)
            shape = self.rrect(x0, y0, x1, y1, 20, fill=fill,
                               outline=ACCENT_HI if sel else "#5b3a9a", width=1, tags="ui")
            c.create_text((x0 + x1) // 2, (y0 + y1) // 2, text=info["tab"],
                          fill="#1a0b36" if sel else TEXT, font=(F, 13, "bold"), tags="ui")
            self.tabs[key] = (x0, y0, x1, y1)
            x += 176

        info = MODES[self.mode]
        c.create_text(cx, 268, text=info["formula"], fill=ACCENT_HI,
                      font=(F, 22, "bold"), tags="ui")

        # field labels + entries
        c.create_text(100, 308, text=info["fields"][0], anchor="w",
                      fill=MUTED, font=(F, 12, "bold"), tags="ui")
        c.create_text(100, 394, text=info["fields"][1], anchor="w",
                      fill=MUTED, font=(F, 12, "bold"), tags="ui")
        for w in self.canvas_window_ids:
            c.delete(w)
        self.canvas_window_ids = [
            c.create_window(100, 326, anchor="nw", window=self.entry1, width=480, height=42),
            c.create_window(100, 412, anchor="nw", window=self.entry2, width=480, height=42),
        ]

        # buttons
        self.btn_calc = (100, 480, 410, 530)
        self.btn_clear = (425, 480, 580, 530)
        hc = self.hover == "calc"
        self.rrect(*self.btn_calc, 24, fill=PINK if not hc else "#ff7ac8",
                   outline="#ffd1ec", width=1, tags="ui")
        c.create_text(255, 505, text="Calculate", fill="white",
                      font=(F, 16, "bold"), tags="ui")
        hl = self.hover == "clear"
        self.rrect(*self.btn_clear, 24, fill=BTN_HOVER if hl else BTN_IDLE,
                   outline="#5b3a9a", width=1, tags="ui")
        c.create_text(502, 505, text="Clear", fill=TEXT, font=(F, 15, "bold"), tags="ui")

        # result card
        self.rrect(100, 552, 580, 640, 22, fill="#1b0a3a", outline=ACCENT, width=2, tags="ui")
        c.create_text(120, 570, text="RESULT", anchor="w", fill=MUTED,
                      font=(F, 10, "bold"), tags="ui")
        c.create_text(cx, 609, text=self.result_text,
                      fill=ERR if self.result_is_error else "#ffffff",
                      font=(F, 22 if len(self.result_text) < 32 else 15, "bold"),
                      tags="ui")

        c.tag_bind("ui", "<Button-1>", self.on_click)
        c.bind("<Motion>", self.on_motion)

    # ------------------------------------------------------------ events
    @staticmethod
    def _inside(x, y, b):
        return b[0] <= x <= b[2] and b[1] <= y <= b[3]

    def _hit(self, x, y):
        for key, b in self.tabs.items():
            if self._inside(x, y, b):
                return ("tab", key)
        if self._inside(x, y, self.btn_calc):
            return "calc"
        if self._inside(x, y, self.btn_clear):
            return "clear"
        return None

    def on_motion(self, e):
        h = self._hit(e.x, e.y)
        self.canvas.config(cursor="hand2" if h else "")
        if h != self.hover:
            self.hover = h
            self.draw_ui()

    def on_click(self, e):
        h = self._hit(e.x, e.y)
        if isinstance(h, tuple):
            self.mode = h[1]
            self.entry1.delete(0, "end")
            self.entry2.delete(0, "end")
            self.result_text, self.result_is_error = "—", False
            self.draw_ui()
            self.entry1.focus_set()
        elif h == "calc":
            self.calculate()
        elif h == "clear":
            self.clear()

    def clear(self):
        self.entry1.delete(0, "end")
        self.entry2.delete(0, "end")
        self.result_text, self.result_is_error = "—", False
        self.draw_ui()
        self.entry1.focus_set()

    def calculate(self):
        a, b = self.entry1.get().strip(), self.entry2.get().strip()
        try:
            text = run_original(self.mode, a, b)
            self.result_is_error = "cannot be zero" in text
        except (ValueError, StopIteration):
            text, self.result_is_error = "Please enter valid numbers.", True
        self.result_text = text
        self.draw_ui()


if __name__ == "__main__":
    App().mainloop()


def ohms_law():
    print("\n=== OHM'S LAW CALCULATOR ===")
    print("1. Calculate Voltage")
    print("2. Calculate Current")
    print("3. Calculate Resistance")

    choice = input("Choose an option: ")

    if choice == "1":
        current = float(input("Enter current (A): "))
        resistance = float(input("Enter resistance (Ohms): "))
        voltage = current * resistance
        print("Voltage:", voltage, "V")

    elif choice == "2":
        voltage = float(input("Enter voltage (V): "))
        resistance = float(input("Enter resistance (Ohms): "))

        if resistance == 0:
            print("Resistance cannot be zero.")
        else:
            current = voltage / resistance
            print("Current:", current, "A")

    elif choice == "3":
        voltage = float(input("Enter voltage (V): "))
        current = float(input("Enter current (A): "))

        if current == 0:
            print("Current cannot be zero.")
        else:
            resistance = voltage / current
            print("Resistance:", resistance, "Ohms")

    else:
        print("Invalid choice!")