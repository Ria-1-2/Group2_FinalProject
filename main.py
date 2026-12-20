import os
import sys
import tkinter as tk
from tkinter import font as tkfont, messagebox

from PIL import Image, ImageTk

# Keep your existing calculator functions and algorithms untouched
from electrical_power_calculator import power_calculator
from ohms_law_calculator import App as OhmsLawWindow
from resistor_color_code_identifier import resistor_code
from series_parallel_resistance_calculator import resistance_calculator


HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(HERE)   # so pictures/fonts are found no matter where you run it from


def ohms_law():
    """Opens the Fear-themed Ohm's Law window (calculator logic is unchanged)."""
    OhmsLawWindow().mainloop()


IMAGE_FILES = {
    "console_bg": "console.jpg",
    "riley_hq": "riley.jpg",
    "joy_highlight": "joy.jpg",
}


def load_carton_6_font(root: tk.Tk) -> str:
    """Attempts to load Carton 6 font if available locally/system-wide, with safe fallback."""
    candidate_names = [
        "Carton 6",
        "Carton Six",
        "Carton6",
        "carton-six",
        "Carton-Six",
    ]
    available_families = set(tkfont.families(root))
    for name in candidate_names:
        if name in available_families:
            return name

    font_files = [
        "carton-six.ttf",
        "Carton 6.ttf",
        "Carton6.ttf",
        "Carton 6.otf",
        "Carton6.otf",
    ]
    for filename in font_files:
        if os.path.exists(filename):
            full_path = os.path.abspath(filename)
            if sys.platform.startswith("win"):
                try:
                    import ctypes
                    FR_PRIVATE = 0x10
                    ctypes.windll.gdi32.AddFontResourceExW(full_path, FR_PRIVATE, 0)
                    root.update_idletasks()
                    updated_families = set(tkfont.families(root))
                    for name in candidate_names:
                        if name in updated_families:
                            return name
                    for fam in updated_families:
                        if "carton" in fam.lower():
                            return fam
                except Exception:
                    pass
            # If on macOS/Linux or if AddFontResourceExW didn't register immediately,
            # check families again or fall back cleanly.
            updated_families = set(tkfont.families(root))
            for name in candidate_names:
                if name in updated_families:
                    return name
            for fam in updated_families:
                if "carton" in fam.lower():
                    return fam

    for fallback in ("Comic Sans MS", "Trebuchet MS", "Arial Rounded MT Bold", "Helvetica"):
        if fallback in available_families:
            return fallback
    return "TkDefaultFont"


ROOT_FOR_IMAGES = [None]


def make_photo(image_path: str, size: tuple[int, int]) -> ImageTk.PhotoImage | None:
    """Loads and resizes an image safely; returns None if missing."""
    base, ext = os.path.splitext(image_path)
    for name in (image_path,
                 base.replace(" (", "__").replace(")", "_").replace(" ", "_") + ext,
                 base.replace(" ", "_") + ext):
        full = os.path.join(HERE, name)
        if os.path.exists(full):
            img = Image.open(full).convert("RGBA")
            img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img, master=ROOT_FOR_IMAGES[0])
    return None


class InsideOutECEToolkitApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        ROOT_FOR_IMAGES[0] = root
        self.pending = None   # (label, function) chosen by the user, run after the menu closes
        self.root.title("ECE Toolkit — Joy & Riley Headquarters")
        self.root.geometry("1040x700")
        self.root.minsize(920, 640)

        # Sunny yellow palette inspired by Joy & Inside Out HQ
        self.bg_yellow = "#FFD426"
        self.card_yellow = "#FFF3A1"
        self.soft_cream = "#FFFBEB"
        self.sun_gold = "#FFB703"
        self.joy_blue = "#2B7FFF"
        self.ink_dark = "#231942"
        self.muted_ink = "#4A3F6B"

        self.root.configure(bg=self.bg_yellow)

        self.font_family = load_carton_6_font(self.root)
        self.title_font = (self.font_family, 28, "bold")
        self.subtitle_font = (self.font_family, 12, "bold")
        self.btn_font = (self.font_family, 12, "bold")
        self.badge_font = (self.font_family, 10, "bold")
        self.small_font = (self.font_family, 9)

        self.photos: dict[str, ImageTk.PhotoImage] = {}
        self._load_images()
        self._build_ui()

    def _load_images(self) -> None:
        photo_specs = {
            "console_banner": (IMAGE_FILES["console_bg"], (320, 125)),
            "riley_center": (IMAGE_FILES["riley_hq"], (235, 175)),
            "joy_star": (IMAGE_FILES["joy_highlight"], (175, 130)),
        }
        for key, (path, dims) in photo_specs.items():
            photo = make_photo(path, dims)
            if photo is not None:
                self.photos[key] = photo

    def _build_ui(self) -> None:
        outer = tk.Frame(self.root, bg=self.bg_yellow, padx=22, pady=16)
        outer.pack(fill=tk.BOTH, expand=True)

        # Top Header Banner
        header_card = tk.Frame(
            outer,
            bg=self.soft_cream,
            highlightbackground=self.sun_gold,
            highlightthickness=3,
            padx=18,
            pady=12,
        )
        header_card.pack(fill=tk.X, pady=(0, 14))

        header_left = tk.Frame(header_card, bg=self.soft_cream)
        header_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(
            header_left,
            text="⚡ ECE TOOLKIT • HEADQUARTERS EDITION ⚡",
            font=self.title_font,
            bg=self.soft_cream,
            fg=self.ink_dark,
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            header_left,
            text="✨ Starring Joy & Riley at the Console — keeping all 4 OG emotions on standby! ✨",
            font=self.subtitle_font,
            bg=self.soft_cream,
            fg=self.joy_blue,
            anchor="w",
        ).pack(fill=tk.X, pady=(4, 0))

        # Main Two-Column Body: Left = Console + Riley + Joy Stage | Right = Toolkit Buttons
        body = tk.Frame(outer, bg=self.bg_yellow)
        body.pack(fill=tk.BOTH, expand=True)

        left_panel = tk.Frame(
            body,
            bg=self.card_yellow,
            highlightbackground=self.sun_gold,
            highlightthickness=3,
            padx=14,
            pady=12,
            width=450,
        )
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))
        left_panel.pack_propagate(False)

        right_panel = tk.Frame(
            body,
            bg=self.soft_cream,
            highlightbackground=self.sun_gold,
            highlightthickness=3,
            padx=16,
            pady=14,
        )
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self._build_hq_stage(left_panel)
        self._build_menu_panel(right_panel)

    def _build_hq_stage(self, parent: tk.Frame) -> None:
        tk.Label(
            parent,
            text="🌟 JOY & RILEY SPOTLIGHT 🌟",
            font=self.badge_font,
            bg=self.card_yellow,
            fg=self.ink_dark,
        ).pack(anchor="center")

        # Highlight row: Riley in center + Joy spotlight
        spotlight_row = tk.Frame(parent, bg=self.card_yellow, pady=6)
        spotlight_row.pack(fill=tk.X)

        riley_box = tk.Frame(
            spotlight_row,
            bg=self.soft_cream,
            highlightbackground=self.joy_blue,
            highlightthickness=2,
            padx=6,
            pady=6,
        )
        riley_box.pack(side=tk.LEFT, expand=True, padx=(0, 6))

        if "riley_center" in self.photos:
            tk.Label(riley_box, image=self.photos["riley_center"], bg=self.soft_cream).pack()
        else:
            tk.Label(
                riley_box,
                text="[inside out.jpg\nnot found]",
                font=self.small_font,
                bg=self.soft_cream,
                fg=self.muted_ink,
                width=24,
                height=7,
            ).pack()
        tk.Label(
            riley_box,
            text="👧 RILEY (CENTER HQ)",
            font=self.badge_font,
            bg=self.soft_cream,
            fg=self.ink_dark,
        ).pack(pady=(3, 0))

        joy_box = tk.Frame(
            spotlight_row,
            bg="#FFFDF0",
            highlightbackground="#FF9F1C",
            highlightthickness=2,
            padx=6,
            pady=6,
        )
        joy_box.pack(side=tk.RIGHT, expand=True, padx=(6, 0))

        if "joy_star" in self.photos:
            tk.Label(joy_box, image=self.photos["joy_star"], bg="#FFFDF0").pack()
        else:
            tk.Label(
                joy_box,
                text="[inside out\ncharacters.jpg\nnot found]",
                font=self.small_font,
                bg="#FFFDF0",
                fg=self.muted_ink,
                width=20,
                height=7,
            ).pack()
        tk.Label(
            joy_box,
            text="☀️ JOY (MAIN LEAD)",
            font=self.badge_font,
            bg="#FFFDF0",
            fg="#D97706",
        ).pack(pady=(3, 0))

        # Console picture card
        console_box = tk.Frame(
            parent,
            bg=self.soft_cream,
            highlightbackground=self.sun_gold,
            highlightthickness=2,
            padx=8,
            pady=6,
        )
        console_box.pack(fill=tk.X, pady=(4, 8))

        tk.Label(
            console_box,
            text="🎛️ MEMORY & CIRCUIT CONTROL CONSOLE",
            font=self.badge_font,
            bg=self.soft_cream,
            fg=self.ink_dark,
        ).pack()

        if "console_banner" in self.photos:
            tk.Label(console_box, image=self.photos["console_banner"], bg=self.soft_cream).pack(pady=(4, 2))
        else:
            tk.Label(
                console_box,
                text="[download (1).jpg console picture not found]",
                font=self.small_font,
                bg=self.soft_cream,
                fg=self.muted_ink,
                pady=18,
            ).pack()

        tk.Label(
            console_box,
            text="Every formula pressed lights up a happy core memory!",
            font=self.small_font,
            bg=self.soft_cream,
            fg=self.muted_ink,
        ).pack()

        # All 4 OG Emotions still present on standby
        og_frame = tk.Frame(parent, bg=self.card_yellow)
        og_frame.pack(fill=tk.X, pady=(2, 0))

        tk.Label(
            og_frame,
            text="OG EMOTIONS SQUAD (STILL HERE!):",
            font=self.badge_font,
            bg=self.card_yellow,
            fg=self.ink_dark,
        ).pack(anchor="w", pady=(0, 4))

        og_emotions = [
            ("😡 Anger", "#FF595E", "#FFFFFF", "High-voltage temper"),
            ("🤢 Disgust", "#8AC926", "#1D2D0A", "Bad-circuit filter"),
            ("😨 Fear", "#9B5DE5", "#FFFFFF", "Short-circuit watch"),
            ("😢 Sadness", "#1982C4", "#FFFFFF", "Calm slow-down"),
        ]

        grid_og = tk.Frame(og_frame, bg=self.card_yellow)
        grid_og.pack(fill=tk.X)

        for idx, (label, pill_bg, pill_fg, note) in enumerate(og_emotions):
            r, c = divmod(idx, 2)
            chip = tk.Frame(
                grid_og,
                bg=self.soft_cream,
                highlightbackground=pill_bg,
                highlightthickness=2,
                padx=6,
                pady=4,
            )
            chip.grid(row=r, column=c, sticky="nsew", padx=3, pady=3)
            grid_og.columnconfigure(c, weight=1)

            tk.Label(
                chip,
                text=label,
                font=self.badge_font,
                bg=pill_bg,
                fg=pill_fg,
                padx=6,
                pady=1,
            ).pack(anchor="w")
            tk.Label(
                chip,
                text=note,
                font=self.small_font,
                bg=self.soft_cream,
                fg=self.muted_ink,
            ).pack(anchor="w")

    def _build_menu_panel(self, parent: tk.Frame) -> None:
        tk.Label(
            parent,
            text="🧠 PICK YOUR ECE MISSION",
            font=self.subtitle_font,
            bg=self.soft_cream,
            fg=self.ink_dark,
            anchor="w",
        ).pack(fill=tk.X)

        tk.Label(
            parent,
            text="Click a module to open it (exact original logic preserved!):",
            font=self.small_font,
            bg=self.soft_cream,
            fg=self.muted_ink,
            anchor="w",
        ).pack(fill=tk.X, pady=(2, 10))

        menu_items = [
            (
                "1. Ohm's Law Calculator",
                "⚡ Joy's Spark: Solve V, I, and R without losing your cool!",
                "#FFE066",
                ohms_law,
            ),
            (
                "2. Resistor Color Code Identifier",
                "🎨 Disgust & Joy's Palette: Decode bands before a bad connection!",
                "#FFD166",
                resistor_code,
            ),
            (
                "3. Series and Parallel Resistance",
                "🔗 Fear's Safety Check: Combine resistors cleanly in series or parallel!",
                "#FCBF49",
                resistance_calculator,
            ),
            (
                "4. Electrical Power Calculator",
                "🔥 Anger's Power Surge: Measure watts and energy like a true ECE pro!",
                "#F77F00",
                power_calculator,
            ),
        ]

        for title_text, cute_note, btn_color, func in menu_items:
            card = tk.Frame(
                parent,
                bg="#FFFDF5",
                highlightbackground=self.sun_gold,
                highlightthickness=2,
                padx=10,
                pady=8,
            )
            card.pack(fill=tk.X, pady=(0, 9))

            btn = tk.Button(
                card,
                text=title_text,
                font=self.btn_font,
                bg=btn_color,
                fg=self.ink_dark,
                activebackground=self.joy_blue,
                activeforeground="#FFFFFF",
                relief=tk.RAISED,
                bd=3,
                cursor="hand2",
                anchor="w",
                padx=12,
                pady=6,
                command=lambda fn=func, name=title_text: self._run_console_function(name, fn),
            )
            btn.pack(fill=tk.X)

            tk.Label(
                card,
                text=cute_note,
                font=self.small_font,
                bg="#FFFDF5",
                fg=self.muted_ink,
                anchor="w",
            ).pack(fill=tk.X, pady=(4, 0))

            # Exit button (matches option 5: Done / Exit)
        exit_btn = tk.Button(
            parent,
            text="5. Done / Exit — 💙 Sadness Says Goodnight",
            font=self.btn_font,
            bg="#BAE6FD",
            fg=self.ink_dark,
            activebackground="#7DD3FC",
            activeforeground=self.ink_dark,
            relief=tk.RAISED,
            bd=3,
            cursor="hand2",
            pady=8,
            command=self._exit_app,
        )
        exit_btn.pack(fill=tk.X, pady=(6, 0))

    def _run_console_function(self, label: str, func) -> None:
        # Close the menu completely so the module gets a clean window of its own
        # (this is what keeps images and variables working in every module).
        self.pending = (label, func)
        self.root.destroy()

    def _exit_app(self) -> None:
        self.pending = None
        self.root.destroy()


def main() -> None:
    while True:
        root = tk.Tk()
        app = InsideOutECEToolkitApp(root)
        root.mainloop()                       # the MENU always opens first
        if app.pending is None:               # Exit pressed or window closed
            print("\nThank you for using ECE Toolkit!")
            print("Have a great day!")
            break
        label, func = app.pending
        try:
            func()                            # open the chosen calculator
        except Exception as exc:
            print(f"Error while running {label}: {exc}")
            import traceback
            traceback.print_exc()
        # when the calculator window is closed, loop back to the menu


if __name__ == "__main__":
    main()