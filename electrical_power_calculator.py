import os
import sys
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox
from tkinter import font as tkfont
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps, ImageTk

WIN_W, WIN_H = 900, 506
PANEL_BG = "#DCD7EC"   # soft frosted-lavender panel over the background

# ---------------------------------------------------------------------------
# Pictures are loaded from files in the same folder as this script.
# ---------------------------------------------------------------------------
BG_FILE = "Background.png"
CHARACTER_FILE = "6d72cbe4-db1a-47c9-a13e-25662eab25ea_removalai_preview.png"   # Sadness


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


# The pictures and the font file are loaded from files next to this script.
FONT_FAMILY = "Carton Six"
FALLBACK_FONT = "Arial"
FOLDER = os.path.dirname(os.path.abspath(__file__))
FONT_FILE = "carton-six.ttf"   # font file, same folder as this script

def install_font():
    """Make the font file next to this script usable by Tk (no system install needed)."""
    path = os.path.join(FOLDER, FONT_FILE)
    if not os.path.exists(path):
        return
    try:
        if sys.platform.startswith("win"):
            import ctypes
            ctypes.windll.gdi32.AddFontResourceExW(path, 0x10, 0)  # FR_PRIVATE
        elif sys.platform == "darwin":
            import ctypes
            import ctypes.util
            ct = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreText"))
            cf = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreFoundation"))
            cf.CFURLCreateFromFileSystemRepresentation.restype = ctypes.c_void_p
            url = cf.CFURLCreateFromFileSystemRepresentation(
                None, path.encode(), len(path.encode()), False)
            ct.CTFontManagerRegisterFontsForURL(ctypes.c_void_p(url), 1, None)
        else:
            target = os.path.expanduser("~/.local/share/fonts")
            os.makedirs(target, exist_ok=True)
            dest = os.path.join(target, os.path.basename(path))
            if not os.path.exists(dest):
                shutil.copy(path, dest)
                subprocess.run(["fc-cache", "-f", target],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception:
        pass


def power_calculator():
    install_font()
    top = tk.Tk()
    FONT = FONT_FAMILY if FONT_FAMILY in tkfont.families() else FALLBACK_FONT
    top.option_add("*Font", (FONT, 11))   # Carton Six for every widget
    top.title("Electrical Power Calculator")
    top.geometry(f"{WIN_W}x{WIN_H}")
    top.resizable(False, False)

    # Background picture + character beside the calculator
    canvas = tk.Canvas(top, width=WIN_W, height=WIN_H, highlightthickness=0)
    canvas.pack(fill="both", expand=True)

    bg_pic = ImageOps.fit(crop_white_margins(Image.open(find_picture(BG_FILE))),
                          (WIN_W, WIN_H), Image.LANCZOS)
    bg_image = ImageTk.PhotoImage(bg_pic, master=top)
    canvas.create_image(0, 0, image=bg_image, anchor="nw")
    canvas.bg_image = bg_image  # keep a reference

    char_pic = cut_out_white(Image.open(find_picture(CHARACTER_FILE)))
    char_w = 420
    char_pic = char_pic.resize((char_w, round(char_w * char_pic.height / char_pic.width)),
                               Image.LANCZOS)
    char_image = ImageTk.PhotoImage(char_pic, master=top)
    canvas.create_image(WIN_W - 12, WIN_H - 40, image=char_image, anchor="se")
    canvas.char_image = char_image  # keep a reference

    # The calculator sits in this panel (the original widgets use it as "root")
    root = tk.Frame(canvas, bg=PANEL_BG, bd=2, relief="groove")
    canvas.create_window(30, WIN_H // 2, window=root, width=400, height=400, anchor="w")

    # ------------------------------------------------------------------
    # Calculator (unchanged from the original GUI code)
    # ------------------------------------------------------------------
    tk.Label(root, text="=== ELECTRICAL POWER CALCULATOR ===",
             font=(FONT, 14), bg=PANEL_BG).pack(pady=10)

    choice_var = tk.StringVar(master=top, value="1")

    label1_var = tk.StringVar(master=top)
    label2_var = tk.StringVar(master=top)

    def update_labels():
        choice = choice_var.get()
        if choice == "1":
            label1_var.set("Enter voltage (V):")
            label2_var.set("Enter current (A):")
        elif choice == "2":
            label1_var.set("Enter current (A):")
            label2_var.set("Enter resistance (Ohms):")
        elif choice == "3":
            label1_var.set("Enter voltage (V):")
            label2_var.set("Enter resistance (Ohms):")
        entry1.delete(0, tk.END)
        entry2.delete(0, tk.END)
        result_var.set("")

    options_frame = tk.Frame(root, bg=PANEL_BG)
    options_frame.pack(anchor="w", padx=30)

    tk.Radiobutton(options_frame, text="Voltage and Current",
                   variable=choice_var, value="1", bg=PANEL_BG,
                   activebackground=PANEL_BG,
                   command=update_labels).pack(anchor="w")
    tk.Radiobutton(options_frame, text="Current and Resistance",
                   variable=choice_var, value="2", bg=PANEL_BG,
                   activebackground=PANEL_BG,
                   command=update_labels).pack(anchor="w")
    tk.Radiobutton(options_frame, text="Voltage and Resistance",
                   variable=choice_var, value="3", bg=PANEL_BG,
                   activebackground=PANEL_BG,
                   command=update_labels).pack(anchor="w")

    input_frame = tk.Frame(root, bg=PANEL_BG)
    input_frame.pack(pady=15)

    tk.Label(input_frame, textvariable=label1_var, bg=PANEL_BG).grid(row=0, column=0, sticky="w", padx=5, pady=5)
    entry1 = tk.Entry(input_frame, width=15)
    entry1.grid(row=0, column=1, padx=5, pady=5)

    tk.Label(input_frame, textvariable=label2_var, bg=PANEL_BG).grid(row=1, column=0, sticky="w", padx=5, pady=5)
    entry2 = tk.Entry(input_frame, width=15)
    entry2.grid(row=1, column=1, padx=5, pady=5)

    result_var = tk.StringVar(master=top)

    def calculate():
        choice = choice_var.get()

        try:
            if choice == "1":
                voltage = float(entry1.get())
                current = float(entry2.get())
                power = voltage * current

            elif choice == "2":
                current = float(entry1.get())
                resistance = float(entry2.get())
                power = current ** 2 * resistance

            elif choice == "3":
                voltage = float(entry1.get())
                resistance = float(entry2.get())

                if resistance <= 0:
                    messagebox.showerror("Error", "Resistance must be positive.")
                    return

                power = voltage ** 2 / resistance

            else:
                messagebox.showerror("Error", "Invalid choice!")
                return

        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers.")
            return

        result_var.set("Electrical Power: " + str(power) + " Watts")

    def clear():
        entry1.delete(0, tk.END)
        entry2.delete(0, tk.END)
        result_var.set("")

    button_frame = tk.Frame(root, bg=PANEL_BG)
    button_frame.pack(pady=5)
    tk.Button(button_frame, text="Calculate", width=12, command=calculate).grid(row=0, column=0, padx=5)
    tk.Button(button_frame, text="Clear", width=12, command=clear).grid(row=0, column=1, padx=5)

    tk.Label(root, textvariable=result_var, font=(FONT, 13),
             fg="blue", bg=PANEL_BG).pack(pady=15)

    update_labels()
    top.mainloop()


if __name__ == "__main__":
    power_calculator()