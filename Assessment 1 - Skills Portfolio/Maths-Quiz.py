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