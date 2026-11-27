import json
import random
import tkinter as tk
from pathlib import Path
from tkinter import messagebox
# Pillow is optional here so the quiz still runs smoothly even without image support.

try:
    from PIL import Image, ImageTk, ImageOps
except ImportError:
    Image = None
    ImageTk = None
    ImageOps = None

# Core quiz scoring and question settings 
NUM_QUESTIONS = 10
POINTS_FIRST_TRY = 10
POINTS_SECOND_TRY = 5
MAX_SCORE = NUM_QUESTIONS * POINTS_FIRST_TRY

# Number ranges for each difiiculty level 
DIFFICULTY_RANGES = {
    "Easy": (1, 9),
    "Moderate": (10, 99),
    "Advanced": (1000, 9999),
}
LEVELS = list(DIFFICULTY_RANGES)

# Countdown limit(in seconds) for each difficulty level in timed mode
TIME_LIMITS = {"Easy": 15, "Moderate": 30, "Advanced": 60}

# Percentage cutoffs mapped to letter grades for final score
GRADE_BANDS = [
    (90, "A+"),
    (80, "A"),
    (70, "B"),
    (60, "C"),
    (50, "D"),
    (0, "F"),
]
#resolve paths relative to this file so running from another working directory still works
BASE_DIR = Path(__file__).parent
STATS_FILE = BASE_DIR / "quiz_stats.json"
BG_IMAGE_CANDIDATES = [
    BASE_DIR / "background.png",
    BASE_DIR / "background.jpg",
    BASE_DIR / "background.jpeg",
    BASE_DIR / "resources" / "background.png",
    BASE_DIR / "resources" / "background.jpg",
    BASE_DIR / "resources" / "background.jpeg",
    BASE_DIR / "maths_bg.png",
    BASE_DIR / "resources" / "maths_bg.png",
]

# Palette
BG_DARK = "#08090E"
CARD_BG = "#111428"
CARD_SURFACE = "#1A1E38"
CARD_BORDER = "#272D52"
ACCENT_PURPLE = "#635BFF"
ACCENT_PURPLE_HOVER = "#4F46E5"
ACCENT_GREEN = "#22C55E"
ACCENT_GREEN_BRIGHT = "#4ADE80"
ACCENT_CYAN = "#38BDF8"
ACCENT_GOLD = "#FBBF24"
ACCENT_ROSE = "#F472B6"
ACCENT_LAVENDER = "#C4B5FD"
ACCENT_SKY = "#7DD3FC"
TEXT_WHITE = "#F8FAFC"
TEXT_MUTED = "#9CA3AF"
BTN_DARK = "#1F2442"
BTN_DARK_HOVER = "#2B325C"
FONT = "Segoe UI"

# Button colours and short descriptions for each difficulty level
LEVEL_COLOURS = {
    "Easy": ("#16A34A", "#15803D", "Single-digit numbers"),
    "Moderate": ("#0284C7", "#0369A1", "Double-digit numbers"),
    "Advanced": ("#E11D48", "#BE123C", "Four-digit numbers"),
}

GRADE_RING_COLOURS = {
    "A+": ACCENT_GREEN,
    "A": ACCENT_GREEN,
    "B": ACCENT_CYAN,
    "C": ACCENT_GOLD,
    "D": "#FB923C",
    "F": ACCENT_ROSE,
}

GRADE_MESSAGES = {
    "A+": "Outstanding performance!",
    "A": "Excellent work!",
    "B": "Great job!",
    "C": "Good effort!",
    "D": "Keep practising!",
    "F": "Try again!",
}


def randomInt(level):
    # Return a random integer within the range for the given difficulty level
    if level not in DIFFICULTY_RANGES:
        raise ValueError(f"Unknown difficulty level: {level}")
    low, high = DIFFICULTY_RANGES[level]
    return random.randint(low, high)


def decideOperation():
    # Randomly choose between addition and subtraction with equal probability
    return random.choice(["+", "-"])


def getGrade(score):
    # Convert raw points into percentage and match the first qualifying grade band
    percentage = (score / MAX_SCORE) * 100
    for minimum, grade in GRADE_BANDS:
        if percentage >= minimum:
            return grade
    return "F"


def find_background_image():
     # Check known file names/folders first, then fall back to any file named "background" in the base or resources folder
    for candidate in BG_IMAGE_CANDIDATES:
        if candidate.exists():
            return candidate
    for folder in (BASE_DIR, BASE_DIR / "resources"):
        if folder.exists() and folder.is_dir():
            for p in sorted(folder.iterdir()):
                if (
                    p.is_file()
                    and p.stem.lower() == "background"
                    and p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp")
                ):
                    return p
    return None


class StatsStore:
    # Handles loading,saving and updating quiz statistics in a JSON file.
    def __init__(self, path):
        self.path = Path(path)
        self.data = self.defaultData()
        self.load()

    @staticmethod
    def defaultData():
        return {
            "games_played": 0,
            "questions_answered": 0,
            "correct_answers": 0,
            "best_streak": 0,
            "best_scores": {level: 0 for level in DIFFICULTY_RANGES},
        }

    def load(self):
        # Merge saved data with defaults to ensure all keys exist,even if the file is missing or corrupted.
        try:
            if self.path.exists():
                with self.path.open("r", encoding="utf-8") as f:
                    loaded = json.load(f)
                defaults = self.defaultData()
                defaults.update(loaded)
                if not isinstance(defaults.get("best_scores"), dict):
                    defaults["best_scores"] = {level: 0 for level in DIFFICULTY_RANGES}
                for level in DIFFICULTY_RANGES:
                    defaults["best_scores"].setdefault(level, 0)
                self.data = defaults
        except (OSError, json.JSONDecodeError, TypeError):
            self.data = self.defaultData()

    def save(self):
        # Write updated stats to disk without crashing gameplay if permission fails
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("w", encoding="utf-8") as f:
                json.dump(self.data, f, indent=4)
        except OSError as err:
            messagebox.showwarning(
                "Statistics Save Warning",
                f"Quiz progress will continue, but statistics could not be saved.\n\n{err}",
            )

    def reset(self):
        # Clear all stats and save immediately
        self.data = self.defaultData()
        self.save()

    def record_game(self, level, score, questions_answered, correct_answers, best_streak):
        # Update stats after a game session and return whether the score was a new personal best for that level.
        prev_best = self.data["best_scores"].get(level, 0)
        is_new_best = score > prev_best and score > 0
        self.data["games_played"] += 1
        self.data["questions_answered"] += questions_answered
        self.data["correct_answers"] += correct_answers
        self.data["best_streak"] = max(self.data["best_streak"], best_streak)
        self.data["best_scores"][level] = max(prev_best, score)
        self.save()
        return is_new_best
    class MathsQuiz:
    # Main Tkinter GUI controller managing screens,timers,scoring, and user interactions.    
     def __init__(self, root):
        self.root = root
        self.root.title("Maths Quiz")
        self.root.configure(bg=BG_DARK)
        self.root.minsize(780, 620)
        
# Try to maximize the window on startup, but fall back to a fixed size if the platform doesn't support it.
        try:
            self.root.state("zoomed")
        except tk.TclError:
            self.root.geometry("1040x700")

        self.stats = StatsStore(STATS_FILE)
        self.timed_mode = False
        self.level = None
        self.score = 0
        self.question_number = 0
        self.attempt = 1
        self.current_a = 0
        self.current_b = 0
        self.current_operation = "+"
        self.current_answer = 0
        self.questions = []
        self.streak = 0
        self.session_best_streak = 0
        self.correct_this_game = 0
        self.questions_answered_this_game = 0
        self.is_new_best = False
        self.time_left = 0
        self.timer_job = None
        self.feedback_job = None
        self.ring_job = None
        self.bg_photo = None
        self.bg_label = None
        self._last_size = (0, 0)

        self.root.bind("<Escape>", lambda e: self.show_menu() if self.level else None)
        self.root.bind("1", lambda e: self.start_quiz("Easy") if self.level is None else None)
        self.root.bind("2", lambda e: self.start_quiz("Moderate") if self.level is None else None)
        self.root.bind("3", lambda e: self.start_quiz("Advanced") if self.level is None else None)
        self.root.bind("t", lambda e: self.toggle_timed_mode())
        self.root.bind("T", lambda e: self.toggle_timed_mode())
        self.root.bind("<Configure>", self.on_resize)

        self.root.update_idletasks()
        self.show_menu()

    def on_resize(self, event):
        # Only resize the background when the main window itself changes size
        if event.widget is not self.root:
            return
        size = (event.width, event.height)
        if size == self._last_size or event.width < 200 or event.height < 200:
            return
        self._last_size = size
        self.apply_background()

    def clear_screen(self):
        # Cancel scheduled timers and destroy current widgets before switching screens
        for job_attr in ("timer_job", "feedback_job", "ring_job"):
            job = getattr(self, job_attr, None)
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except tk.TclError:
                    pass
                setattr(self, job_attr, None)
        for child in self.root.winfo_children():
            child.destroy()
        self.bg_label = None
        self.bg_photo = None

    def apply_background(self):
        """Render background cleanly edge-to-edge with zero top or side gap."""
        bg_path = find_background_image()
        if Image is None or ImageTk is None or bg_path is None:
            self.root.configure(bg=BG_DARK)
            return
        try:
            self.root.update_idletasks()
            w = max(self.root.winfo_width(), self.root.winfo_reqwidth(), 780)
            h = max(self.root.winfo_height(), self.root.winfo_reqheight(), 620)
            img = Image.open(bg_path).convert("RGB")
            cw, ch = img.size
            mx, my = int(cw * 0.04), int(ch * 0.04)
            img = img.crop((mx, my, cw - mx, ch - my))
            fitted = ImageOps.fit(img, (w, h), centering=(0.5, 0.5))
            self.bg_photo = ImageTk.PhotoImage(fitted, master=self.root)
            if self.bg_label is None:
                self.bg_label = tk.Label(
                    self.root,
                    image=self.bg_photo,
                    bg=BG_DARK,
                    bd=0,
                    highlightthickness=0,
                )
            else:
                self.bg_label.configure(image=self.bg_photo, bg=BG_DARK)
            self.bg_label.place(x=-4, y=-4, width=w + 8, height=h + 8)
            self.bg_label.lower()
        except Exception:
            self.bg_photo = None

    def make_card(self, width=540, height=580):
        # Build a centred card container with fixed dimensions
        card = tk.Frame(
            self.root,
            bg=CARD_BG,
            highlightbackground=CARD_BORDER,
            highlightthickness=1,
            width=width,
            height=height,
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)
        return card

    def show_menu(self):
        # Render the main menu with difficulty buttons, timed toggle, and stats
        self.level = None
        self.clear_screen()
        self.apply_background()

        card = self.make_card(540, 580)

        tk.Label(
            card, text="Maths Quiz", bg=CARD_BG, fg=TEXT_WHITE,
            font=(FONT, 26, "bold")
        ).pack(pady=(26, 2))
        tk.Label(
            card, text="10 questions  •  Up to 2 attempts per question  •  Max 100 pts",
            bg=CARD_BG, fg=TEXT_MUTED, font=(FONT, 10)
        ).pack(pady=(0, 16))

        tk.Label(
            card, text="SELECT DIFFICULTY", bg=CARD_BG, fg=ACCENT_GOLD,
            font=(FONT, 9, "bold")
        ).pack(pady=(0, 8))

        for idx, lvl in enumerate(LEVELS, start=1):
            col, hov, desc = LEVEL_COLOURS[lvl]
            best = self.stats.data["best_scores"].get(lvl, 0)
            btn = tk.Button(
                card,
                text=f"{idx}.  {lvl}   —   {desc}   ({best}/100)",
                command=lambda s=lvl: self.start_quiz(s),
                bg=col,
                activebackground=hov,
                fg=TEXT_WHITE,
                activeforeground=TEXT_WHITE,
                font=(FONT, 11, "bold"),
                relief="flat",
                bd=0,
                cursor="hand2",
                pady=11,
            )
            btn.bind("<Enter>", lambda e, b=btn, h=hov: b.configure(bg=h))
            btn.bind("<Leave>", lambda e, b=btn, c=col: b.configure(bg=c))
            btn.pack(fill="x", padx=44, pady=5)

        mode_label = "Timed Mode: ON  (Press T)" if self.timed_mode else "Timed Mode: OFF  (Press T)"
        mode_bg = ACCENT_PURPLE if self.timed_mode else CARD_SURFACE
        mode_hov = ACCENT_PURPLE_HOVER if self.timed_mode else BTN_DARK_HOVER
        mode_btn = tk.Button(
            card,
            text=mode_label,
            command=self.toggle_timed_mode,
            bg=mode_bg,
            activebackground=mode_hov,
            fg=TEXT_WHITE,
            activeforeground=TEXT_WHITE,
            font=(FONT, 10, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            pady=9,
        )
        mode_btn.pack(fill="x", padx=44, pady=(16, 14))

        d = self.stats.data
        acc = round(d["correct_answers"] / d["questions_answered"] * 100) if d["questions_answered"] else 0
        summary = tk.Frame(
            card, bg=CARD_SURFACE, highlightbackground=CARD_BORDER,
            highlightthickness=1, padx=14, pady=10
        )
        summary.pack(fill="x", padx=44, pady=(0, 14))
        tk.Label(
            summary,
            text=f"Games: {d['games_played']}  •  Accuracy: {acc}%  •  Best Streak: {d['best_streak']}",
            bg=CARD_SURFACE, fg=TEXT_WHITE, font=(FONT, 9, "bold")
        ).pack(side="left")
        tk.Button(
            summary,
            text="Reset",
            command=self.reset_stats,
            bg="#D90429",
            activebackground="#9F1239",
            fg=TEXT_WHITE,
            activeforeground=TEXT_WHITE,
            font=(FONT, 8, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=10,
            pady=3,
        ).pack(side="right")

        tk.Button(
            card,
            text="Quit",
            command=self.root.destroy,
            bg="#D90429",
            activebackground="#9F1239",
            fg=TEXT_WHITE,
            activeforeground=TEXT_WHITE,
            font=(FONT, 9, "bold"),
            relief="flat",
            bd=0,
            cursor="hand2",
            padx=20,
            pady=6,
        ).pack()

    def toggle_timed_mode(self):
        # Switch timed mode on/off and refresh the menu if it is visible
        self.timed_mode = not self.timed_mode
        if self.level is None:
            self.show_menu()

    def reset_stats(self):
        # Confirm with the user before clearing saved lifetime stats
        if messagebox.askyesno("Reset Statistics", "Reset all saved quiz statistics?"):
            self.stats.reset()
            self.show_menu()

    def start_quiz(self, level):
        # Initialise per-game tracking values and load the first question
        self.level = level
        self.score = 0
        self.question_number = 0
        self.attempt = 1
        self.streak = 0
        self.session_best_streak = 0
        self.correct_this_game = 0
        self.questions_answered_this_game = 0
        self.is_new_best = False
        self.questions = []
        self.show_question_screen()
        self.displayProblem()

    def show_question_screen(self):
        # Set up the active quiz layout (progress bar, timer, question, entry, HUD)
        self.clear_screen()
        self.apply_background()

        card = self.make_card(560, 520)

        top = tk.Frame(card, bg=CARD_BG)
        top.pack(fill="x", padx=28, pady=(20, 4))
        mode_tag = f"{self.level}  •  Timed" if self.timed_mode else f"{self.level} Level"
        tk.Label(
            top, text=mode_tag, bg=CARD_BG, fg=ACCENT_GOLD, font=(FONT, 11, "bold")
        ).pack(side="left")
        tk.Button(
            top, text="Menu (ESC)", command=self.show_menu,
            bg=BTN_DARK, activebackground=BTN_DARK_HOVER, fg=TEXT_MUTED,
            activeforeground=TEXT_WHITE, font=(FONT, 8, "bold"),
            relief="flat", bd=0, cursor="hand2", padx=10, pady=4
        ).pack(side="right")

        self.progress_label = tk.Label(
            card, text="", bg=CARD_BG, fg=TEXT_MUTED, font=(FONT, 10)
        )
        self.progress_label.pack(pady=(6, 6))

        self.progress_canvas = tk.Canvas(
            card, width=460, height=8, bg=BG_DARK, highlightthickness=0
        )
        self.progress_canvas.pack()
        self.progress_bar = self.progress_canvas.create_rectangle(
            0, 0, 0, 8, fill=ACCENT_PURPLE, outline=""
        )

        self.timer_label = tk.Label(
            card, text="", bg=CARD_BG, fg=ACCENT_GOLD, font=(FONT, 11, "bold")
        )
        self.timer_label.pack(pady=(12, 2))

        self.question_label = tk.Label(
            card, text="", bg=CARD_BG, fg=TEXT_WHITE, font=(FONT, 32, "bold")
        )
        self.question_label.pack(pady=(6, 14))

        self.answer_entry = tk.Entry(
            card, font=(FONT, 20, "bold"), justify="center", width=11,
            bg=TEXT_WHITE, fg=BG_DARK, insertbackground=BG_DARK, relief="flat", bd=0
        )
        self.answer_entry.pack(ipady=10, pady=4)
        self.answer_entry.bind("<Return>", lambda e: self.submit_answer())

        self.feedback_label = tk.Label(
            card, text="Enter a whole number and press Enter.",
            bg=CARD_BG, fg=TEXT_MUTED, font=(FONT, 10)
        )
        self.feedback_label.pack(pady=10)

        self.submit_btn = tk.Button(
            card, text="Submit Answer", command=self.submit_answer,
            bg=ACCENT_PURPLE, activebackground=ACCENT_PURPLE_HOVER,
            fg=TEXT_WHITE, activeforeground=TEXT_WHITE,
            font=(FONT, 11, "bold"), relief="flat", bd=0, cursor="hand2",
            padx=28, pady=10
        )
        self.submit_btn.pack(pady=4)

        hud = tk.Frame(card, bg=CARD_BG)
        hud.pack(fill="x", side="bottom", padx=28, pady=(0, 18))
        self.score_label = tk.Label(
            hud, text="Score: 0", bg=CARD_BG, fg=TEXT_WHITE, font=(FONT, 11, "bold")
        )
        self.score_label.pack(side="left")
        self.streak_label = tk.Label(
            hud, text="Streak: 0", bg=CARD_BG, fg=ACCENT_GOLD, font=(FONT, 11, "bold")
        )
        self.streak_label.pack(side="right")

    def displayProblem(self):
        # Generate the next arithmetic problem and reset attempt/input state
        for job_attr in ("timer_job", "feedback_job"):
            job = getattr(self, job_attr, None)
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except tk.TclError:
                    pass
                setattr(self, job_attr, None)

        if self.question_number >= NUM_QUESTIONS:
            self.finish_quiz()
            return

        self.question_number += 1
        self.attempt = 1
        self.current_a = randomInt(self.level)
        self.current_b = randomInt(self.level)
        self.current_operation = decideOperation()

        if self.current_operation == "-" and self.current_a < self.current_b:
            self.current_a, self.current_b = self.current_b, self.current_a

        self.current_answer = (
            self.current_a + self.current_b
            if self.current_operation == "+"
            else self.current_a - self.current_b
        )

        self.progress_label.config(
            text=f"Question {self.question_number} of {NUM_QUESTIONS}  •  Attempt 1 of 2"
        )
        self.progress_canvas.coords(
            self.progress_bar, 0, 0, int((self.question_number / NUM_QUESTIONS) * 460), 8
        )
        self.question_label.config(
            text=f"{self.current_a}  {self.current_operation}  {self.current_b}  ="
        )
        self.feedback_label.config(text="Enter a whole number and press Enter.", fg=TEXT_MUTED)
        self.answer_entry.config(state="normal")
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.focus_set()
        self.submit_btn.config(state="normal")
        self.score_label.config(text=f"Score: {self.score}")
        self.streak_label.config(text=f"Streak: {self.streak}")

        if self.timed_mode:
            self.time_left = TIME_LIMITS[self.level]
            self.timer_label.config(text=f"Time left: {self.time_left}s", fg=ACCENT_GOLD)
            self.tick_timer()
        else:
            self.timer_label.config(text="")

    def tick_timer(self):
        # Count down one second at a time and highlight low time in rose
        if not self.timed_mode or self.level is None:
            return
        self.timer_label.config(
            text=f"Time left: {self.time_left}s",
            fg=ACCENT_ROSE if self.time_left <= 5 else ACCENT_GOLD,
        )
        if self.time_left <= 0:
            self.handle_timeout()
            return
        self.time_left -= 1
        self.timer_job = self.root.after(1000, self.tick_timer)

    def handle_timeout(self):
        # Lock input when time runs out, log 0 points, and advance
        self.submit_btn.config(state="disabled")
        self.answer_entry.config(state="disabled")
        self.streak = 0
        self.questions_answered_this_game += 1
        self.questions.append({
            "num": self.question_number,
            "expression": f"{self.current_a} {self.current_operation} {self.current_b}",
            "user_answer": "Time up",
            "correct_answer": self.current_answer,
            "points": 0,
            "status": "Timed out",
        })
        self.feedback_label.config(
            text=f"Time's up! The answer was {self.current_answer}.", fg=ACCENT_ROSE
        )
        self.streak_label.config(text="Streak: 0")
        self.feedback_job = self.root.after(1300, self.displayProblem)