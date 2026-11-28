import os
import random
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

# Window icon (title bar + taskbar) stored inside the code as a base64 PNG, so no extra file is needed.
# To change the icon: replace everything between the triple quotes with your own base64 PNG text.
ICON_DATA = """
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
"""


class AlexaJokeApp:

    # Warm pink and rich cocoa-brown palette tailored to a pink-and-brown gradient background
    BG_PINK_TOP = "#F9A8D4"
    BG_PINK_MID = "#E879A9"
    BG_BROWN_BOTTOM = "#5C3A2E"
    PANEL_BG = "#FDF6F3"
    SURFACE_BG = "#FCE7F3"
    BORDER_COLOR = "#8B5E4B"
    ACCENT_LAVENDER = "#7C3F2D"
    ACCENT_CYAN = "#9D174D"
    ACCENT_MAGENTA = "#8B4513"
    ACCENT_ROSE = "#B91C1C"
    TEXT_WHITE = "#2B1810"
    TEXT_MUTED = "#6E4F43"
    BTN_BG = "#FBCFE8"
    BTN_HOVER = "#F472B6"
    PUNCHLINE_TYPING_FG = "#7C2D12"
    PUNCHLINE_DONE_FG = "#5C2D1E"
    FONT_MAIN = "Segoe UI"
    FONT_MONO = "Consolas"

    def __init__(self, root):
        # Set up a fixed-size window so the layout stays crisp and balanced
        self.root = root
        self.root.title("Alexa - Joke Assistant")
        self.set_window_icon()
        self.root.geometry("720x500")
        self.root.configure(bg=self.BG_PINK_MID)
        self.root.resizable(False, False)

        # Resolve paths relative to the script folder so loading works cleanly
        self.base_dir = Path(__file__).resolve().parent
        self.file_path = self._find_joke_file(self.base_dir)

        self.jokes = self._load_jokes()
        # Track shuffled jokes, background canvas, and animation state across button clicks
        self.joke_deck = []
        self.current_joke = None
        self.punchline_text = ""
        self.punchline_index = 0
        self.typewriter_id = None
        self.bg_canvas = None

        self._build_ui()

    def set_window_icon(self):
        # Build the icon from the base64 text above and apply it to every window of the app
        try:
            self.icon = tk.PhotoImage(data="".join(ICON_DATA.split()))
            self.root.iconphoto(True, self.icon)
        except tk.TclError as err:
            print(f"Could not set the window icon: {err}")

    def _find_joke_file(self, base_dir):
        # Check common locations so the app still finds the file if placed in resources
        candidates = [
            base_dir / "randomJokes.txt",
            base_dir / "resources" / "randomJokes.txt",
            base_dir / "resources" / "tech_jokes.txt",
        ]
        for path in candidates:
            if path.exists():
                return path
        # Fall back to the first expected path so error handling still points there
        return candidates[0]

    @staticmethod
    def _hex_to_rgb(hex_color):
        h = hex_color.lstrip("#")
        return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))

    @staticmethod
    def _rgb_to_hex(rgb):
        return "#{:02X}{:02X}{:02X}".format(*rgb)

    def _draw_pink_brown_background(self):
        w, h = 720, 500
        if self.bg_canvas is None:
            self.bg_canvas = tk.Canvas(
                self.root,
                width=w,
                height=h,
                bd=0,
                highlightthickness=0,
            )
        self.bg_canvas.delete("all")

        top_rgb = self._hex_to_rgb(self.BG_PINK_TOP)
        mid_rgb = self._hex_to_rgb(self.BG_PINK_MID)
        bot_rgb = self._hex_to_rgb(self.BG_BROWN_BOTTOM)

        # Blend pink at the top through rose-pink to warm cocoa brown at the bottom
        for y in range(h):
            t = y / max(h - 1, 1)
            if t < 0.5:
                local_t = t / 0.5
                c1, c2 = top_rgb, mid_rgb
            else:
                local_t = (t - 0.5) / 0.5
                c1, c2 = mid_rgb, bot_rgb
            blended = tuple(int(c1[i] + (c2[i] - c1[i]) * local_t) for i in range(3))
            color = self._rgb_to_hex(blended)
            self.bg_canvas.create_line(0, y, w, y, fill=color)

        self.bg_canvas.place(x=0, y=0, width=w, height=h)
        tk.Misc.lower(self.bg_canvas)

    def _load_jokes(self):
        jokes = []
        try:
            with open(self.file_path, "r", encoding="utf-8") as file:
                for line in file:
                    line = line.strip()
                    # Split only on the first '?' so punchlines with punctuation stay intact
                    if "?" in line:
                        setup, punchline = line.split("?", 1)
                        jokes.append((setup.strip() + "?", punchline.strip()))
        except FileNotFoundError:
            # Warn the user clearly instead of crashing if the text file is missing
            messagebox.showwarning(
                "Joke File Missing",
                "Could not find jokes.txt. Place it next to Alexa-Jokes.py to load your jokes."
            )
        return jokes

    def _cancel_animation(self):
        # Cancel pending after() callbacks to avoid overlapping animations or stale updates
        if self.typewriter_id is not None:
            try:
                self.root.after_cancel(self.typewriter_id)
            except tk.TclError:
                pass
            self.typewriter_id = None

    def _draw_joke(self):
        # Refill and reshuffle the deck once all jokes from the current cycle have been shown
        if not self.joke_deck:
            self.joke_deck = list(self.jokes)
            random.shuffle(self.joke_deck)
            # Push the last shown joke to the back if it lands first after reshuffling
            if self.current_joke in self.joke_deck and len(self.joke_deck) > 1:
                self.joke_deck.remove(self.current_joke)
                self.joke_deck.append(self.current_joke)
        return self.joke_deck.pop(0)

    def _animate_punchline(self):
        # Slice progressively up to punchline_index every 28ms for a typewriter effect
        if self.punchline_index <= len(self.punchline_text):
            self.punchline_label.config(
                text=self.punchline_text[: self.punchline_index],
                fg=self.PUNCHLINE_TYPING_FG,
            )
            self.punchline_index += 1
            self.typewriter_id = self.root.after(28, self._animate_punchline)
        else:
            self.typewriter_id = None
            self.punchline_label.config(fg=self.PUNCHLINE_DONE_FG)
            self.status_label.config(text="Punchline delivered!", fg=self.ACCENT_LAVENDER)

    def tell_joke(self):
        # Stop any active typing effect before displaying a fresh setup
        self._cancel_animation()

        # Handle empty joke lists gracefully and keep punchline reveal disabled
        if not self.jokes:
            self.setup_label.config(
                text="// NO JOKES LOADED //",
                fg=self.ACCENT_ROSE,
            )
            self.punchline_label.config(text="Add randomJokes.txt and try again.")
            self.status_label.config(text="Waiting for joke file", fg=self.ACCENT_ROSE)
            self.punchline_button.config(state=tk.DISABLED)
            return

        # Display the setup first and hide the previous punchline until requested
        self.current_joke = self._draw_joke()
        self.setup_label.config(text=self.current_joke[0], fg=self.TEXT_WHITE)
        self.punchline_label.config(text="", fg=self.PUNCHLINE_TYPING_FG)
        self.status_label.config(
            text="Joke ready — click Show Punchline",
            fg=self.ACCENT_LAVENDER,
        )
        self.punchline_button.config(state=tk.NORMAL)

    def show_punchline(self):
        """Animate the current joke's punchline."""
        if not self.current_joke:
            return
        # Reset punchline state and lock the button while animating
        self._cancel_animation()
        self.punchline_text = self.current_joke[1]
        self.punchline_index = 0
        self.punchline_label.config(text="", fg=self.PUNCHLINE_TYPING_FG)
        self.punchline_button.config(state=tk.DISABLED)
        self.status_label.config(text="Decrypting punchline...", fg=self.ACCENT_CYAN)
        self._animate_punchline()

    def quit_app(self):
        """Clean up timers and exit cleanly."""
        # Make sure no background timer fires while the window closes
        self._cancel_animation()
        self.root.destroy()

    def _make_button(self, parent, text, command, bg, hover_bg, fg=None):
        """Create a tidy button with hover and press feedback."""
        text_color = fg if fg else self.TEXT_WHITE
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            font=(self.FONT_MAIN, 10, "bold"),
            bg=bg,
            fg=text_color,
            activebackground=hover_bg,
            activeforeground=self.TEXT_WHITE,
            relief="flat",
            bd=0,
            padx=16,
            pady=9,
            cursor="hand2",
        )
        # Bind mouse events for smooth hover highlight and sunken click feedback
        btn.bind("<Enter>", lambda e, b=btn, h=hover_bg: b.configure(bg=h))
        btn.bind("<Leave>", lambda e, b=btn, c=bg: b.configure(bg=c))
        btn.bind("<ButtonPress-1>", lambda e, b=btn: b.configure(relief="sunken"))
        btn.bind("<ButtonRelease-1>", lambda e, b=btn: b.configure(relief="flat"))
        return btn

    def _build_ui(self):
        """Build a clean, uncluttered interface with a subtle terminal touch."""
        self._draw_pink_brown_background()

        # Outer card frame holding the header, joke display area, status, and buttons
        main_card = tk.Frame(
            self.root,
            bg=self.PANEL_BG,
            highlightbackground=self.BORDER_COLOR,
            highlightthickness=2,
        )
        main_card.place(relx=0.5, rely=0.5, anchor="center", width=620, height=400)
        main_card.pack_propagate(False)

        # Top banner with app title and protocol tag
        header = tk.Frame(main_card, bg=self.SURFACE_BG, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="ALEXA JOKE ASSISTANT",
            font=(self.FONT_MAIN, 19, "bold"),
            fg=self.TEXT_WHITE,
            bg=self.SURFACE_BG,
        ).pack(pady=(10, 0))

        tk.Label(
            header,
            text="[ JOKE PROTOCOL READY ]",
            font=(self.FONT_MONO, 9, "bold"),
            fg=self.ACCENT_MAGENTA,
            bg=self.SURFACE_BG,
        ).pack()

        # Central card area where the joke setup and animated punchline appear
        joke_box = tk.Frame(
            main_card,
            bg=self.SURFACE_BG,
            highlightbackground=self.BORDER_COLOR,
            highlightthickness=1,
        )
        joke_box.pack(fill="both", expand=True, padx=24, pady=(16, 10))

        self.setup_label = tk.Label(
            joke_box,
            text="// PRESS 'TELL ME A JOKE' TO BEGIN //",
            font=(self.FONT_MONO, 13, "bold"),
            fg=self.ACCENT_LAVENDER,
            bg=self.SURFACE_BG,
            wraplength=530,
            justify="center",
        )
        self.setup_label.pack(padx=18, pady=(20, 8), expand=True)

        self.punchline_label = tk.Label(
            joke_box,
            text="",
            font=(self.FONT_MAIN, 12, "bold"),
            fg=self.PUNCHLINE_TYPING_FG,
            bg=self.SURFACE_BG,
            wraplength=530,
            justify="center",
        )
        self.punchline_label.pack(padx=18, pady=(4, 18))

        # Status line giving quick feedback on joke loading and animation progress
        self.status_label = tk.Label(
            main_card,
            text="Ready",
            font=(self.FONT_MAIN, 9, "italic"),
            fg=self.TEXT_MUTED,
            bg=self.PANEL_BG,
        )
        self.status_label.pack(pady=(0, 8))

        # Action buttons for fetching jokes, revealing punchlines, and quitting
        controls = tk.Frame(main_card, bg=self.PANEL_BG)
        controls.pack(pady=(0, 14))

        self.tell_button = self._make_button(
            controls,
            "Tell Me a Joke",
            self.tell_joke,
            self.BTN_BG,
            self.BTN_HOVER,
            self.ACCENT_CYAN,
        )
        self.tell_button.grid(row=0, column=0, padx=5)

        self.punchline_button = self._make_button(
            controls,
            "Show Punchline",
            self.show_punchline,
            self.BTN_BG,
            self.BTN_HOVER,
            self.ACCENT_LAVENDER,
        )
        self.punchline_button.grid(row=0, column=1, padx=5)
        self.punchline_button.config(state=tk.DISABLED)

        self.quit_button = self._make_button(
            controls,
            "Quit",
            self.quit_app,
            self.BTN_BG,
            self.BTN_HOVER,
            self.ACCENT_ROSE,
        )
        self.quit_button.grid(row=0, column=2, padx=5)


if __name__ == "__main__":
    # Windows: give the app its own ID so the taskbar shows our icon instead of Python's
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("fatima.alexajokes.assistant")
    except Exception:
        pass

    # Switch working directory to the script folder so relative paths stay predictable
    os.chdir(Path(__file__).resolve().parent)
    root = tk.Tk()
    app = AlexaJokeApp(root)
    root.mainloop()