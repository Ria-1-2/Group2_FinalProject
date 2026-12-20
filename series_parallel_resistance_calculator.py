"""Series/parallel resistance calculator with a GUI design, all in one file.

PART 1 is the calculator code, unchanged. PART 2 is the design.

Needs Pillow:  pip install pillow
Put the pictures and the font file (carton-six.ttf) in the same folder as this script.
"""
import sys
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageTk


# ===========================================================================
# PART 1: CALCULATOR (unchanged)
# ===========================================================================


def resistance_calculator():
    win = tk.Tk()
    win.title("Resistance Calculator")
    win.geometry("380x380")
    win.resizable(False, False)

    tk.Label(win, text="=== RESISTANCE CALCULATOR ===",
             font=("Arial", 13, "bold")).pack(pady=(15, 8))

    choice_var = tk.StringVar(value="1")
    tk.Radiobutton(win, text="1. Series", variable=choice_var,
                   value="1", font=("Arial", 11)).pack(anchor="w", padx=60)
    tk.Radiobutton(win, text="2. Parallel", variable=choice_var,
                   value="2", font=("Arial", 11)).pack(anchor="w", padx=60)

    tk.Label(win, text="Enter first resistance (Ohms):",
             font=("Arial", 11)).pack(pady=(12, 2))
    r1_entry = tk.Entry(win, font=("Arial", 12), justify="center")
    r1_entry.pack()

    tk.Label(win, text="Enter second resistance (Ohms):",
             font=("Arial", 11)).pack(pady=(10, 2))
    r2_entry = tk.Entry(win, font=("Arial", 12), justify="center")
    r2_entry.pack()

    result_label = tk.Label(win, text="", font=("Arial", 11, "bold"),
                            wraplength=340, fg="#0a5")
    result_label.pack(pady=15)

    def calculate():
        choice = choice_var.get()

        try:
            r1 = float(r1_entry.get())
            r2 = float(r2_entry.get())
        except ValueError:
            result_label.config(text="Please enter valid numbers.", fg="red")
            return

        if r1 <= 0 or r2 <= 0:
            result_label.config(text="Resistance must be positive.", fg="red")

        elif choice == "1":
            total = r1 + r2
            result_label.config(
                text="Total Series Resistance: " + str(total) + " Ohms",
                fg="#0a5")

        elif choice == "2":
            total = (r1 * r2) / (r1 + r2)
            result_label.config(
                text="Total Parallel Resistance: " + str(total) + " Ohms",
                fg="#0a5")

        else:
            result_label.config(text="Invalid choice!", fg="red")

    def clear():
        r1_entry.delete(0, tk.END)
        r2_entry.delete(0, tk.END)
        result_label.config(text="")
        r1_entry.focus()

    btn_frame = tk.Frame(win)
    btn_frame.pack()
    tk.Button(btn_frame, text="Calculate", width=10, font=("Arial", 11),
              command=calculate).grid(row=0, column=0, padx=5)
    tk.Button(btn_frame, text="Clear", width=10, font=("Arial", 11),
              command=clear).grid(row=0, column=1, padx=5)
    tk.Button(win, text="Exit", width=10, font=("Arial", 11),
              command=win.destroy).pack(pady=12)

    r1_entry.focus()
    win.mainloop()


# ===========================================================================
# PART 2: DESIGN
# ===========================================================================

WIDTH, HEIGHT = 1100, 680               # starting window size
TITLE_SIZE, TEXT_SIZE = 36, 27          # font sizes in pixels
SPACING = 1.35                          # gaps between the calculator's parts
CHARACTER_HEIGHT = 570                  # character height in pixels
FONT = "Carton Six"
FONT_FILE = "carton-six.ttf"   # font file, same folder as this script
CARD_BG, TEXT, ACCENT, HOVER = "#fff6ec", "#3a0d0a", "#b3160f", "#e0481c"

_real_mainloop = tk.Tk.mainloop


def load_font(path):
    """Make a .ttf file usable by this program only, without installing it."""
    import ctypes
    import ctypes.util

    if sys.platform == "win32":
        ctypes.windll.gdi32.AddFontResourceExW(str(path), 0x10, 0)  # private
    elif sys.platform == "darwin":
        cf = ctypes.CDLL(ctypes.util.find_library("CoreFoundation"))
        ct = ctypes.CDLL(ctypes.util.find_library("CoreText"))
        make_url = cf.CFURLCreateFromFileSystemRepresentation
        make_url.restype = ctypes.c_void_p
        make_url.argtypes = [ctypes.c_void_p, ctypes.c_char_p,
                             ctypes.c_long, ctypes.c_bool]
        register = ct.CTFontManagerRegisterFontsForURL
        register.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p]
        raw = str(path).encode()
        register(make_url(None, raw, len(raw), False), 1, None)    # 1 = process
    else:
        fc = ctypes.CDLL(ctypes.util.find_library("fontconfig"))
        fc.FcConfigAppFontAddFile.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
        fc.FcConfigAppFontAddFile(None, str(path).encode())


def style(widget, fonts):
    """Restyle one widget and everything inside it."""
    if "font" in widget.keys():
        title = "text" in widget.keys() and "===" in str(widget.cget("text"))
        widget.config(font=fonts["title" if title else "normal"])

    if isinstance(widget, tk.Label):
        widget.config(bg=CARD_BG)
        text = str(widget.cget("text"))
        if text:                             # result label keeps its own colors
            widget.config(fg=ACCENT if "===" in text else TEXT)
    elif isinstance(widget, tk.Radiobutton):
        widget.config(bg=CARD_BG, fg=TEXT, activebackground=CARD_BG,
                      activeforeground=ACCENT, selectcolor="white",
                      highlightthickness=0, cursor="hand2")
    elif isinstance(widget, tk.Entry):
        widget.config(bg="white", fg=TEXT, insertbackground=TEXT,
                      relief="flat", highlightthickness=2,
                      highlightbackground="#e3b9a5", highlightcolor=ACCENT)
    elif isinstance(widget, tk.Button):
        widget.config(cursor="hand2")
        if sys.platform != "darwin":         # macOS ignores button colors
            widget.config(bg=ACCENT, fg="white", activebackground=HOVER,
                          activeforeground="white", relief="flat",
                          borderwidth=0, pady=3)
            widget.bind("<Enter>", lambda e: e.widget.config(bg=HOVER))
            widget.bind("<Leave>", lambda e: e.widget.config(bg=ACCENT))
    elif isinstance(widget, tk.Frame):
        widget.config(bg=CARD_BG)

    for child in widget.winfo_children():
        style(child, fonts)


def pixels(value):
    """Turn a padding value from Tkinter into a list of whole numbers."""
    parts = value if isinstance(value, tuple) else str(value).split()
    return [int(float(str(part))) for part in parts]



# ---------------------------------------------------------------------------
# Pictures are loaded from files in the same folder as this script.
# ---------------------------------------------------------------------------
BACKGROUND_FILE = "1.png"      # background picture
CHARACTER_FILE = "2.png"       # Anger (white backdrop is removed automatically)


def find_picture(name):
    path = Path(__file__).resolve().parent / name
    if not path.exists():
        raise FileNotFoundError(
            "Picture not found: " + str(path) + "\nPut it in the same folder as this script.")
    return path


def cut_out_white(img):
    """Make the white/grey backdrop around a character see-through, then crop to it."""
    rgb = img.convert("RGB")
    w, h = rgb.size
    r, g, b = rgb.split()
    hi = ImageChops.lighter(ImageChops.lighter(r, g), b)
    lo = ImageChops.darker(ImageChops.darker(r, g), b)
    spread = ImageChops.subtract(hi, lo)
    # backdrop pixels are bright and colourless (white or soft grey glow)
    cand = ImageChops.multiply(spread.point(lambda v: 255 if v < 14 else 0),
                               lo.point(lambda v: 255 if v > 110 else 0))
    edge = ([(x, y) for x in range(0, w, 4) for y in (0, h - 1)] +
            [(x, y) for y in range(0, h, 4) for x in (0, w - 1)])
    for pt in edge:                          # only what touches the border is backdrop
        if cand.getpixel(pt) == 255:
            ImageDraw.floodfill(cand, pt, 128)
    alpha = ImageOps.invert(cand.point(lambda v: 255 if v == 128 else 0))
    alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    out = rgb.convert("RGBA")
    out.putalpha(alpha)
    return out.crop(alpha.getbbox())


def crop_white_margins(img, tolerance=245):
    """Trim the white bands around a picture (e.g. Background.png)."""
    rgb = img.convert("RGB")
    mask = ImageChops.invert(rgb.point(lambda v: 255 if v >= tolerance else 0).convert("L"))
    box = mask.getbbox()
    return rgb.crop(box) if box else rgb


def decorate(win):
    widgets = win.pack_slaves()              # the original widgets, in order
    layout = [w.pack_info() for w in widgets]

    # Negative font sizes are in pixels, so they scale along with the pictures
    fonts = {"title": tkfont.Font(win, family=FONT, size=-TITLE_SIZE),
             "normal": tkfont.Font(win, family=FONT, size=-TEXT_SIZE)}
    for w in widgets:
        w.pack_forget()
        style(w, fonts)

    background = Image.open(find_picture(BACKGROUND_FILE)).convert("RGB")
    character = cut_out_white(Image.open(find_picture(CHARACTER_FILE)))

    canvas = tk.Canvas(win, highlightthickness=0)
    canvas.place(x=0, y=0, relwidth=1, relheight=1)
    background_item = canvas.create_image(0, 0, anchor="nw")
    character_item = canvas.create_image(0, 0, anchor="s")

    card = tk.Frame(win, bg=CARD_BG, highlightthickness=3,
                    highlightbackground="#ffb347")
    spacer = tk.Frame(card, bg=CARD_BG)
    spacer.pack()

    for w, info in zip(widgets, layout):
        info.pop("in", None)
        w.pack(in_=card, **info)
        w.lift()                             # draw above the card

    def resize():
        width, height = win.winfo_width(), win.winfo_height()
        k = min(width / WIDTH, height / HEIGHT)          # 1.0 = starting size
        left, top = (width - WIDTH * k) / 2, (height - HEIGHT * k) / 2

        # Background fills the whole window without being stretched
        win.background_image = ImageTk.PhotoImage(
            ImageOps.fit(background, (width, height), Image.LANCZOS),
            master=win)
        canvas.itemconfig(background_item, image=win.background_image)

        tall = round(CHARACTER_HEIGHT * k)
        wide = round(tall * character.width / character.height)
        win.character_image = ImageTk.PhotoImage(
            character.resize((wide, tall), Image.LANCZOS), master=win)
        canvas.itemconfig(character_item, image=win.character_image)
        canvas.coords(character_item, left + 845 * k, top + 655 * k)

        fonts["title"].config(size=-round(TITLE_SIZE * k))
        fonts["normal"].config(size=-round(TEXT_SIZE * k))
        card.place(x=left + 30 * k, y=top + 25 * k,
                   width=560 * k, height=630 * k)
        spacer.config(height=round(46 * k))

        for w, info in zip(widgets, layout):
            pady = pixels(info["pady"])
            pady = pady * 2 if len(pady) == 1 else pady     # (top, bottom)
            padx = pixels(info["padx"])[0]
            w.pack_configure(padx=round(padx * SPACING * k),
                             pady=tuple(round(p * SPACING * k) for p in pady))
            if "wraplength" in w.keys() and isinstance(w, tk.Label):
                text = str(w.cget("text"))
                if not text or "Total" in text:
                    w.config(wraplength=round(510 * k))

    pending = []

    def on_resize(event):
        if event.widget is win:
            while pending:
                win.after_cancel(pending.pop())
            pending.append(win.after(40, resize))        # wait for dragging

    win.resizable(True, True)
    win.minsize(825, 510)
    win.geometry(f"{WIDTH}x{HEIGHT}")
    win.bind("<Configure>", on_resize, add="+")
    win.update_idletasks()
    resize()


def designed_mainloop(win, n=0):
    decorate(win)
    _real_mainloop(win, n)


_plain_resistance_calculator = resistance_calculator   # PART 1, untouched


def resistance_calculator():
    """Open the designed calculator. Nothing runs until this is called, and the
    design only applies to this window (other windows are left alone)."""
    font_file = Path(__file__).resolve().parent / FONT_FILE
    if font_file.exists():
        try:
            load_font(font_file)             # must happen before Tk starts
        except Exception:
            pass
    tk.Tk.mainloop = designed_mainloop
    try:
        _plain_resistance_calculator()
    finally:
        tk.Tk.mainloop = _real_mainloop      # undo so other windows look normal


if __name__ == "__main__":
    resistance_calculator()