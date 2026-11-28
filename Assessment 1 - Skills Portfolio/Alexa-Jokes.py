import os
import random
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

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
        """Read setup and punchline pairs separated by '?' from the joke file."""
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
                "Could not find randomJokes.txt. Place it next to AlexaJoke.py to load your jokes.",
            )
        return jokes

    def _cancel_animation(self):
        """Stop any running punchline typewriter timer."""
        # Cancel pending after() callbacks to avoid overlapping animations or stale updates
        if self.typewriter_id is not None:
            try:
                self.root.after_cancel(self.typewriter_id)
            except tk.TclError:
                pass
            self.typewriter_id = None

    def _draw_joke(self):
        """Draw from a shuffled list so jokes don't immediately repeat."""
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
        """Reveal the punchline character-by-character (inspired by senior's script)."""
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
    # Switch working directory to the script folder so relative paths stay predictable
    os.chdir(Path(__file__).resolve().parent)
    root = tk.Tk()
    app = AlexaJokeApp(root)
    root.mainloop()