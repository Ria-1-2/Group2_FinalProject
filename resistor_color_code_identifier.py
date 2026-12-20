import os
import glob
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk


def resistor_code():
    # ---------- DATA (same as the original program) ----------
    DIGITS = ["black", "brown", "red", "orange", "yellow",
              "green", "blue", "violet", "gray", "white"]

    TOLERANCE = {
        "brown": 1,
        "red": 2,
        "green": 0.5,
        "blue": 0.25,
        "violet": 0.1,
        "gray": 0.05,
        "gold": 5,
        "silver": 10
    }

    MULTIPLIERS = DIGITS + ["gold", "silver"]

    # Display colors for the small color swatches in the GUI
    SWATCH = {
        "black": "#000000", "brown": "#654321", "red": "#ff0000",
        "orange": "#ffa500", "yellow": "#ffff00", "green": "#00a550",
        "blue": "#0070c0", "violet": "#7030a0", "gray": "#808080",
        "white": "#ffffff", "gold": "#d4af37", "silver": "#c0c0c0"
    }

    FOLDER = os.path.dirname(os.path.abspath(__file__))
    WIN_W, WIN_H = 1120, 640
    CARD = "#0e2b21"        # dark green panel
    PANEL = "#081c15"       # darker inset (fields, result box)
    ACCENT = "#9dffc8"      # mint, for titles
    TEXT = "#d4fbe6"        # pale green text
    EDGE = "#5fe0a0"        # glowing border green

    # ---------- FONT: load Carton 6 from this folder if a font file is there ----------
    if os.name == "nt":
        import ctypes
        for path in (glob.glob(os.path.join(FOLDER, "*.ttf")) +
                     glob.glob(os.path.join(FOLDER, "*.otf"))):
            # FR_PRIVATE = 0x10 -> usable by this program only, no install needed
            ctypes.windll.gdi32.AddFontResourceExW(path, 0x10, 0)

    # ---------- WINDOW ----------
    root = tk.Tk()
    root.title("ECE Toolkit - Resistor Color Code Identifier")
    root.geometry(f"{WIN_W}x{WIN_H}")
    root.resizable(False, False)

    # find the installed family whose name contains "carton" (prefer one with 6)
    found = [f for f in tkfont.families() if "carton" in f.lower()]
    found.sort(key=lambda f: ("6" not in f and "six" not in f.lower(), f))
    FONT = found[0] if found else "Arial"
    print("Font used:", FONT)
    if not found:
        print("Carton 6 was not found. Put the .ttf file in the same folder "
              "as this script, or install it, then run again.")

    style = ttk.Style()
    style.theme_use("clam")
    style.configure("TCombobox", font=(FONT, 10), fieldbackground=PANEL,
                    background=EDGE, foreground=TEXT, arrowcolor=TEXT,
                    bordercolor=EDGE)
    style.map("TCombobox", fieldbackground=[("readonly", PANEL)],
              foreground=[("readonly", TEXT)],
              selectbackground=[("readonly", PANEL)],
              selectforeground=[("readonly", TEXT)])
    root.option_add("*TCombobox*Listbox.font", (FONT, 10))
    root.option_add("*TCombobox*Listbox.background", PANEL)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
    root.option_add("*TCombobox*Listbox.selectBackground", EDGE)

    canvas = tk.Canvas(root, width=WIN_W, height=WIN_H, highlightthickness=0,
                       bg="#2a1245")
    canvas.pack(fill="both", expand=True)

    keep = {}               # keep references so images are not garbage-collected

    # ---------- PICTURES (pre-made PNG files, no extra library needed) ----------
    def load(name, clear_white=False):
        path = os.path.join(FOLDER, name)
        try:
            from PIL import Image, ImageTk, ImageDraw   # reliable way to read PNGs
            img = Image.open(path).convert("RGBA")
            if clear_white:
                # the character picture has a white backdrop: make it see-through
                rgb = img.convert("RGB")
                edge = ([(x, y) for x in range(0, img.width, 4) for y in (0, img.height - 1)] +
                        [(x, y) for y in range(0, img.height, 4) for x in (0, img.width - 1)])
                for pt in edge:
                    if sum(rgb.getpixel(pt)) > 720:
                        ImageDraw.floodfill(rgb, pt, (255, 0, 255), thresh=40)
                px, out = rgb.load(), img.load()
                for y in range(img.height):
                    for x in range(img.width):
                        if px[x, y] == (255, 0, 255):
                            out[x, y] = (0, 0, 0, 0)
            return ImageTk.PhotoImage(img, master=root)
        except Exception:
            pass
        try:
            return tk.PhotoImage(master=root, file=path)
        except tk.TclError:
            print("Could not load picture:", path)
            return None

    # background with the 4-band / 5-band guide already placed on the left
    keep["bg4"] = load("bg_4band.png")
    keep["bg5"] = load("bg_5band.png")
    keep["char"] = load("disgust_cutout.png", clear_white=True)

    bg_item = canvas.create_image(0, 0, anchor="nw")

    # ---------- CONTROL CARD (right side) ----------
    PAD = 14   # border sits this far outside the card (card keeps its original spot)

    def round_rect(x0, y0, x1, y1, r, **kw):
        pts = [x0+r, y0, x1-r, y0, x1, y0, x1, y0+r, x1, y1-r, x1, y1,
               x1-r, y1, x0+r, y1, x0, y1, x0, y1-r, x0, y0+r, x0, y0]
        return canvas.create_polygon(pts, smooth=True, **kw)

    card = tk.Frame(root, bg=CARD, padx=16, pady=12)
    CARD_X, CARD_Y = 440, 28
    CHAR_SHIFT = 70   # pixels to push the character to the right (more = further right)
    canvas.create_window(CARD_X, CARD_Y, window=card, anchor="nw")

    def draw_glass(event=None):
        canvas.delete("glass")
        canvas.delete("glass_edge")
        x0, y0 = CARD_X - PAD, CARD_Y - PAD
        w = max(card.winfo_width(), card.winfo_reqwidth())
        h = max(card.winfo_height(), card.winfo_reqheight())
        x1 = CARD_X + w + PAD
        y1 = CARD_Y + h + PAD
        R = 14   # small radius so the card's square corners stay inside the curve
        # filled panel goes at the bottom, glowing edges go on top of everything
        round_rect(x0, y0, x1, y1, R, fill=CARD, outline="", tags="glass")
        round_rect(x0, y0, x1, y1, R, fill="", outline="#17402f",
                   width=10, tags="glass_edge")
        round_rect(x0, y0, x1, y1, R, fill="", outline="#2a7a58",
                   width=5, tags="glass_edge")
        round_rect(x0, y0, x1, y1, R, fill="", outline=EDGE,
                   width=2, tags="glass_edge")
        canvas.tag_lower("glass")
        canvas.tag_lower(bg_item)      # keep the background picture at the very bottom
        canvas.tag_raise("glass_edge") # edge shows above the character image

    card.bind("<Configure>", draw_glass)   # redraws when 4/5 bands changes the height

    tk.Label(card, text="RESISTOR COLOR IDENTIFIER", bg=CARD, fg=ACCENT,
             font=(FONT, 22, "bold")).pack(pady=(0, 10))

    bands_var = tk.StringVar(master=root, value="4")
    band_vars = []          # one StringVar per band row

    bands_frame = tk.LabelFrame(card, text=" Number of bands ", bg=CARD,
                                fg=ACCENT, font=(FONT, 15, "bold"),
                                padx=10, pady=4)
    bands_frame.pack(fill="x", pady=4)

    inputs_frame = tk.LabelFrame(card, text=" Select the band colors ", bg=CARD,
                                 fg=ACCENT, font=(FONT, 15, "bold"),
                                 padx=10, pady=8)
    inputs_frame.pack(fill="x", pady=4)

    result_frame = tk.LabelFrame(card, text=" RESULTS ", bg=CARD, fg=ACCENT,
                                 font=(FONT, 15, "bold"), padx=10, pady=8)
    result_frame.pack(fill="x", pady=4)

    result_label = tk.Label(result_frame, text="", justify="left", bg=PANEL,
                            fg=TEXT, font=("Consolas", 11), anchor="w",
                            wraplength=380, height=4)
    result_label.pack(fill="x")

    def clear_results():
        result_label.config(text="", fg=TEXT)

    # ---------- BUILD THE INPUT ROWS ----------
    def build_rows(*_):
        bands = bands_var.get()

        # show matching background + guide picture
        if keep["bg" + bands] is not None:
            canvas.itemconfig(bg_item, image=keep["bg" + bands])

        # clear old rows
        for widget in inputs_frame.winfo_children():
            widget.destroy()
        band_vars.clear()
        clear_results()

        rows = []   # (label text, allowed list)

        # DIGIT BANDS (same rule as the original: band 1 cannot be black)
        for n in range(1, int(bands) - 1):
            allowed = DIGITS
            rows.append((f"Band {n} color:", allowed))

        # MULTIPLIER
        rows.append(("Multiplier color:", MULTIPLIERS))

        # TOLERANCE
        rows.append(("Tolerance color:", list(TOLERANCE)))

        for i, (text, allowed) in enumerate(rows):
            tk.Label(inputs_frame, text=text, bg=CARD, fg=TEXT, anchor="w",
                     width=16, font=(FONT, 10)).grid(row=i, column=0, pady=4)

            var = tk.StringVar(master=root)
            band_vars.append(var)

            combo = ttk.Combobox(inputs_frame, textvariable=var,
                                 values=allowed, state="readonly", width=14)
            combo.grid(row=i, column=1, padx=6, pady=4)

            swatch = tk.Label(inputs_frame, width=5, relief="sunken", bg=CARD)
            swatch.grid(row=i, column=2, padx=6, pady=4)

            def update_swatch(event=None, v=var, s=swatch):
                s.config(bg=SWATCH.get(v.get(), CARD))

            combo.bind("<<ComboboxSelected>>", update_swatch)

    for value in ("4", "5"):
        tk.Radiobutton(bands_frame, text=f"{value} bands", value=value,
                       variable=bands_var, command=build_rows, bg=CARD,
                       fg=TEXT, selectcolor=PANEL, activebackground=CARD,
                       activeforeground=ACCENT, font=(FONT, 15)).pack(
            side="left", padx=14)

    # ---------- CALCULATE (same algorithm as the original) ----------
    def calculate():
        bands = bands_var.get()

        # make sure every color has been selected
        for var in band_vars:
            if var.get() == "":
                result_label.config(
                    text="Please select a color for every band.", fg="#ff8a8a")
                return

        # GET DIGIT BANDS
        value = 0

        for n in range(1, int(bands) - 1):
            color = band_vars[n - 1].get()

            value = value * 10 + DIGITS.index(color)

        # GET MULTIPLIER
        color = band_vars[int(bands) - 2].get()

        if color == "gold":
            ohms = value / 10

        elif color == "silver":
            ohms = value / 100

        else:
            ohms = value * 10 ** DIGITS.index(color)

        # GET TOLERANCE
        tolerance_color = band_vars[int(bands) - 1].get()

        tolerance = TOLERANCE[tolerance_color]

        # DISPLAY RESULTS
        text = f"Resistance = {ohms:.6g} ohms\n"
        text += f"Tolerance = +/-{tolerance}%"

        if ohms >= 1_000_000:

            text += (
                f"\nConversion: {ohms:.0f} ohms / 1,000,000 "
                f"= {ohms / 1_000_000:.6g} Mohms"
            )

        elif ohms >= 1000:

            text += (
                f"\nConversion: {ohms:.0f} ohms / 1,000 "
                f"= {ohms / 1000:.6g} kohms"
            )

        result_label.config(text=text, fg=TEXT)

    def reset():
        build_rows()

    # ---------- BUTTONS ----------
    buttons = tk.Frame(card, bg=CARD)
    buttons.pack(pady=(8, 0), anchor="w")

    tk.Button(buttons, text="Calculate", width=10, command=calculate,
              bg="#3ddc84", fg="#06241a", activebackground="#2fb86c",
              activeforeground="#06241a", relief="flat",
              font=(FONT, 15, "bold")).pack(side="left", padx=(0, 8))

    tk.Button(buttons, text="Reset", width=10, command=reset,
              relief="flat", bg="#14402f", fg=TEXT,
              activebackground="#1c5a42", activeforeground=TEXT,
              font=(FONT, 15)).pack(side="left", padx=(0, 8))

    tk.Button(buttons, text="Close", width=10, command=root.destroy,
              relief="flat", bg="#14402f", fg=TEXT,
              activebackground="#1c5a42", activeforeground=TEXT,
              font=(FONT, 15)).pack(side="left")

    # ---------- DRAW THE CHARACTER LAST SO IT SITS ON TOP ----------
    if keep["char"] is not None:
        canvas.create_image(WIN_W - 8 + CHAR_SHIFT, WIN_H - 6,
                            image=keep["char"], anchor="se")

    build_rows()
    root.mainloop()


if __name__ == "__main__":
    resistor_code()