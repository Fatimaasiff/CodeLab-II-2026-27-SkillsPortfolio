import os
import tkinter as tk
from tkinter import ttk, messagebox

# Window icon (title bar + taskbar) stored inside the code as a base64 PNG, so no extra file is needed.
# To change the icon: replace everything between the triple quotes with your own base64 PNG text.
ICON_DATA = """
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
"""

DARK = "#0C2C47"
MID = "#2D5652"
LIGHT = "#97D3CD"
SOFT = "#D3E3DC"
PALE = "#E4F2EA"
BG = "#EFEAE6"
YELLOW = "#E2A54D"
SIDE_HOVER = "#17405F"
WHITE = "#FFFFFF"
INK = "#10283B"
MUTED = "#6B7F86"
DANGER = "#B3261E"
OK = "#1E7B45"

FONT = "Segoe UI"
SERIF = "Georgia"
MAX_COURSE, MAX_EXAM = 20, 100
MAX_TOTAL = 3 * MAX_COURSE + MAX_EXAM


class Student:
    def __init__(self, code, name, c1, c2, c3, exam):
        self.code, self.name = int(code), name.strip()
        self.c1, self.c2, self.c3, self.exam = int(c1), int(c2), int(c3), int(exam)

    @property
    def coursework(self):
        return self.c1 + self.c2 + self.c3

    @property
    def total(self):
        return self.coursework + self.exam

    @property
    def percentage(self):
        return self.total / MAX_TOTAL * 100

    @property
    def grade(self):
        p = self.percentage
        if p >= 70:
            return "A"
        if p >= 60:
            return "B"
        if p >= 50:
            return "C"
        if p >= 40:
            return "D"
        return "F"

    def to_line(self):
        return f"{self.code},{self.name},{self.c1},{self.c2},{self.c3},{self.exam}"


def find_data_file():
    here = os.path.dirname(os.path.abspath(__file__))
    for p in (os.path.join(here, "studentMarks.txt"),
              os.path.join(here, "resources", "studentMarks.txt"),
              os.path.join(os.getcwd(), "studentMarks.txt"),
              os.path.join(os.getcwd(), "resources", "studentMarks.txt")):
        if os.path.exists(p):
            return p
    return os.path.join(here, "studentMarks.txt")


def load_students(path):
    students = []
    with open(path, "r", encoding="utf-8") as f:
        lines = [ln.strip() for ln in f if ln.strip()]
    for ln in lines[1:]:  # first line is the count
        parts = [p.strip() for p in ln.split(",")]
        if len(parts) != 6:
            continue
        try:
            students.append(Student(*parts))
        except ValueError:
            continue
    return students


def save_students(path, students):
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"{len(students)}\n")
        for s in students:
            f.write(s.to_line() + "\n")


def validate_form(v, students, ignore_code=None):
    name = v["name"].strip()
    if not name:
        return None, "Please enter the student's name."
    if "," in name:
        return None, "The name cannot contain a comma."
    try:
        code = int(v["code"])
    except ValueError:
        return None, "Student number must be a whole number."
    if not 1000 <= code <= 9999:
        return None, "Student number must be between 1000 and 9999."
    if any(s.code == code and s.code != ignore_code for s in students):
        return None, f"Student number {code} already exists."
    marks = []
    for key, label, hi in (("c1", "Course mark 1", MAX_COURSE), ("c2", "Course mark 2", MAX_COURSE),
                           ("c3", "Course mark 3", MAX_COURSE), ("exam", "Exam mark", MAX_EXAM)):
        try:
            m = int(v[key])
        except ValueError:
            return None, f"{label} must be a whole number."
        if not 0 <= m <= hi:
            return None, f"{label} must be between 0 and {hi}."
        marks.append(m)
    return Student(code, name, *marks), None


def make_entry(parent, var, width=30):
    """Styled text box."""
    return tk.Entry(parent, textvariable=var, width=width, bg=PALE, fg=INK,
                    insertbackground=INK, relief="flat", font=(FONT, 11),
                    highlightbackground=SOFT, highlightcolor=MID, highlightthickness=1)


ALL_COLS = ("name", "code", "coursework", "exam", "total", "pct", "grade")


def make_button(parent, text, command, style="primary"):
    palette = {
        "primary": (DARK, WHITE, MID),
        "ghost": (SOFT, DARK, LIGHT),
        "danger": (DANGER, WHITE, DANGER),
    }
    bg, fg, hover = palette.get(style, palette["primary"])
    btn = tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                    activebackground=hover, activeforeground=fg,
                    relief="flat", bd=0, padx=22, pady=10, cursor="hand2",
                    font=(FONT, 10, "bold"))
    btn.bind("<Enter>", lambda e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg))
    return btn


HEADINGS = {"name": "Student name", "code": "Student no.", "coursework": "Coursework",
            "exam": "Exam", "total": "Total", "pct": "Overall %", "grade": "Grade"}


def make_tree(parent, cols=("name", "code", "coursework", "exam", "total", "pct", "grade"),
              height=12, select=False, compact=False):
    """Table with a scrollbar. Returns (frame, tree)."""
    wrap = tk.Frame(parent, bg=WHITE)
    tree = ttk.Treeview(wrap, columns=cols, show="headings", height=height,
                        style="Student.Treeview",
                        selectmode="browse" if select else "none")
    for c in cols:
        tree.heading(c, text=HEADINGS.get(c, c.title()))
        if c == "name":
            tree.column(c, width=160 if compact else 220, anchor="w")
        else:
            tree.column(c, width=70 if compact else 110, anchor="center")
    sb = ttk.Scrollbar(wrap, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    tree.tag_configure("odd", background=PALE)
    tree.tag_configure("fail", foreground=DANGER)
    return wrap, tree


def fill_tree(tree, rows):
    tree.delete(*tree.get_children())
    for i, s in enumerate(rows):
        values = {"name": s.name, "code": s.code, "coursework": s.coursework,
                  "exam": s.exam, "total": s.total,
                  "pct": f"{s.percentage:.1f}%", "grade": s.grade}
        tags = ("odd",) if i % 2 else ()
        if s.grade == "F":
            tags += ("fail",)
        tree.insert("", "end", iid=str(s.code),
                    values=[values[c] for c in tree["columns"]], tags=tags)


def card(parent):
    """White box with a thin border."""
    return tk.Frame(parent, bg=WHITE, highlightbackground=SOFT, highlightthickness=1)


def draw_logo(parent, size=44):
    """Small round logo for the sidebar."""
    c = tk.Canvas(parent, width=size, height=size, bg=DARK, highlightthickness=0)
    c.create_oval(2, 2, size - 2, size - 2, fill=YELLOW, outline="")
    c.create_text(size / 2, size / 2, text="S", fill=DARK, font=(SERIF, 18, "bold"))
    return c


class Picker(tk.Frame):
    """Searchable list of students (search by name or number)."""

    def __init__(self, parent, app, on_select=None, cols=("name", "code", "pct", "grade"), height=12):
        super().__init__(parent, bg=WHITE)
        self.app, self.on_select = app, on_select
        top = tk.Frame(self, bg=WHITE)
        top.pack(fill="x", pady=(0, 10))
        tk.Label(top, text="Search", bg=WHITE, fg=MUTED, font=(FONT, 10)).pack(side="left", padx=(0, 8))
        self.q = tk.StringVar()
        self.q.trace_add("write", lambda *_: self.refresh())
        make_entry(top, self.q, 30).pack(side="left", fill="x", expand=True, ipady=5)
        wrap, self.tree = make_tree(self, cols, height, select=True, compact=len(cols) < 6)
        wrap.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", lambda e: self.on_select and self.on_select(self.selected()))
        self.refresh()

    def refresh(self, keep=None):
        term = self.q.get().strip().lower()
        rows = [s for s in self.app.students if term in s.name.lower() or term in str(s.code)]
        fill_tree(self.tree, rows)
        if keep is not None and self.tree.exists(str(keep)):
            self.tree.selection_set(str(keep))

    def selected(self):
        sel = self.tree.selection()
        return self.app.by_code(int(sel[0])) if sel else None


class App(tk.Tk):
    NAV = [
        ("1", "View all students", "show_all"),
        ("2", "Individual record", "show_individual"),
        ("3", "Highest total score", "show_highest"),
        ("4", "Lowest total score", "show_lowest"),
        ("5", "Sort records", "show_sort"),
        ("9", "Charts & analytics", "show_charts"),
        ("6", "Add a student", "show_add"),
        ("7", "Delete a student", "show_delete"),
        ("8", "Update a student", "show_update"),
    ]

    def __init__(self):
        super().__init__()
        self.title("Student Manager")
        self.set_window_icon()
        self.geometry("1280x800")
        self.minsize(1100, 700)
        self.configure(bg=BG)
        self.path = find_data_file()
        self.students = []
        try:
            self.students = load_students(self.path)
        except OSError:
            messagebox.showwarning("Data file not found",
                                   f"Could not read:\n{self.path}\n\nStarting with an empty class. "
                                   "The file will be created when you add a student.")
        self._style()
        self._build()
        self.navigate("show_all")

    def set_window_icon(self):
        # Build the icon from the base64 text above and apply it to every window of the app
        try:
            self.icon = tk.PhotoImage(data="".join(ICON_DATA.split()))
            self.iconphoto(True, self.icon)
        except tk.TclError as err:
            print(f"Could not set the window icon: {err}")

    def by_code(self, code):
        return next((s for s in self.students if s.code == code), None)

    def persist(self):
        try:
            save_students(self.path, self.students)
        except OSError as e:
            messagebox.showerror("Save failed", str(e))

    def average(self):
        return sum(s.percentage for s in self.students) / len(self.students) if self.students else 0.0

    def _style(self):
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("Student.Treeview", background=WHITE, fieldbackground=WHITE, foreground=INK,
                     rowheight=34, borderwidth=0, font=(FONT, 10))
        st.configure("Student.Treeview.Heading", background=DARK, foreground=WHITE, relief="flat",
                     font=(FONT, 10, "bold"), padding=(8, 9))
        st.map("Student.Treeview.Heading", background=[("active", MID)])
        st.map("Student.Treeview", background=[("selected", LIGHT)], foreground=[("selected", INK)])
        st.configure("TCombobox", fieldbackground=PALE, background=SOFT, foreground=INK, padding=6)
        st.configure("Vertical.TScrollbar", background=SOFT, troughcolor=PALE, bordercolor=PALE,
                     arrowcolor=DARK)
        self.option_add("*TCombobox*Listbox.font", (FONT, 10))

    def _build(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        side = tk.Frame(self, bg=DARK, width=250)
        side.grid(row=0, column=0, sticky="ns")
        side.grid_propagate(False)

        brand = tk.Frame(side, bg=DARK)
        brand.pack(fill="x", padx=22, pady=(28, 26))
        draw_logo(brand).pack(side="left")
        txt = tk.Frame(brand, bg=DARK)
        txt.pack(side="left", padx=12)
        tk.Label(txt, text="Student", bg=DARK, fg=WHITE, font=(SERIF, 16, "bold")).pack(anchor="w")
        tk.Label(txt, text="MANAGER  \u2022  DASHBOARD", bg=DARK, fg=LIGHT, font=(FONT, 7, "bold")).pack(anchor="w")

        self.nav_items = {}
        for i, (num, label, method) in enumerate(self.NAV):
            if i == 0:
                tk.Label(side, text="OVERVIEW", bg=DARK, fg=LIGHT, font=(FONT, 8, "bold")
                         ).pack(anchor="w", padx=26, pady=(4, 6))
            if i == 6:
                tk.Label(side, text="MANAGE", bg=DARK, fg=LIGHT, font=(FONT, 8, "bold")
                         ).pack(anchor="w", padx=26, pady=(18, 6))
            outer = tk.Frame(side, bg=DARK, cursor="hand2")
            outer.pack(fill="x", pady=1)
            strip = tk.Frame(outer, bg=DARK, width=4)
            strip.pack(side="left", fill="y")
            row = tk.Frame(outer, bg=DARK, cursor="hand2")
            row.pack(side="left", fill="x", expand=True, padx=(10, 12))
            n = tk.Label(row, text=num, bg=DARK, fg=LIGHT, font=(FONT, 10, "bold"), width=2)
            n.pack(side="left", padx=(10, 4), pady=9)
            t = tk.Label(row, text=label, bg=DARK, fg=WHITE, font=(FONT, 11), anchor="w")
            t.pack(side="left", fill="x", expand=True)
            for w in (outer, row, n, t):
                w.bind("<Button-1>", lambda e, m=method: self.navigate(m))
                w.bind("<Enter>", lambda e, m=method: self._nav_hover(m, True))
                w.bind("<Leave>", lambda e, m=method: self._nav_hover(m, False))
            self.nav_items[method] = (row, n, t, strip, outer)

        tk.Label(side, text="Marks out of 160\nCoursework 3 x 20  +  Exam 100", bg=DARK, fg=LIGHT,
                 font=(FONT, 9), justify="left").pack(side="bottom", anchor="w", padx=26, pady=22)

        main = tk.Frame(self, bg=BG)
        main.grid(row=0, column=1, sticky="nsew", padx=30, pady=24)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(2, weight=1)

        head = tk.Frame(main, bg=BG)
        head.grid(row=0, column=0, sticky="ew")
        self.title_lbl = tk.Label(head, text="", bg=BG, fg=DARK, font=(SERIF, 24, "bold"))
        self.title_lbl.pack(anchor="w")
        self.sub_lbl = tk.Label(head, text="", bg=BG, fg=MUTED, font=(FONT, 11))
        self.sub_lbl.pack(anchor="w")

        self.kpi_row = tk.Frame(main, bg=BG)
        self.kpi_row.grid(row=1, column=0, sticky="ew", pady=18)
        for i in range(4):
            self.kpi_row.columnconfigure(i, weight=1, uniform="k")
        self.kpis = []
        accents = (DARK, YELLOW, MID, LIGHT)
        for i, a in enumerate(accents):
            c = card(self.kpi_row)
            c.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 8, 0 if i == 3 else 8))
            tk.Frame(c, bg=a, width=5).pack(side="left", fill="y")
            body = tk.Frame(c, bg=WHITE)
            body.pack(side="left", fill="both", expand=True, padx=16, pady=12)
            t = tk.Label(body, bg=WHITE, fg=MUTED, font=(FONT, 9, "bold"), anchor="w")
            v = tk.Label(body, bg=WHITE, fg=DARK, font=(SERIF, 22, "bold"), anchor="w")
            s = tk.Label(body, bg=WHITE, fg=MUTED, font=(FONT, 9), anchor="w")
            t.pack(fill="x"); v.pack(fill="x"); s.pack(fill="x")
            self.kpis.append((t, v, s))

        self.content = tk.Frame(main, bg=BG)
        self.content.grid(row=2, column=0, sticky="nsew")
        self.refresh_kpis()

    def _nav_hover(self, method, on):
        if method == self.current:
            return
        bg = SIDE_HOVER if on else DARK
        row, n, lbl, strip, outer = self.nav_items[method]
        for w in (row, n, lbl):
            w.config(bg=bg)

    current = None

    def _nav_active(self, method):
        self.current = method
        for m, (row, n, lbl, strip, outer) in self.nav_items.items():
            active = m == method
            bg = SIDE_HOVER if active else DARK
            for w in (row, n, lbl):
                w.config(bg=bg)
            strip.config(bg=YELLOW if active else DARK)
            n.config(fg=YELLOW if active else LIGHT)

    def refresh_kpis(self):
        s = self.students
        hi = max(s, key=lambda x: x.total) if s else None
        lo = min(s, key=lambda x: x.total) if s else None
        data = [
            ("STUDENTS", str(len(s)), "in the class"),
            ("CLASS AVERAGE", f"{self.average():.1f}%", "mean overall percentage"),
            ("HIGHEST", f"{hi.percentage:.1f}%" if hi else "-", hi.name if hi else ""),
            ("LOWEST", f"{lo.percentage:.1f}%" if lo else "-", lo.name if lo else ""),
        ]
        for (t, v, sub), (a, b, c) in zip(self.kpis, data):
            t.config(text=a); v.config(text=b); sub.config(text=c)

    def navigate(self, method):
        self._nav_active(method)
        for w in self.content.winfo_children():
            w.destroy()
        getattr(self, method)()

    def header(self, title, sub):
        self.title_lbl.config(text=title)
        self.sub_lbl.config(text=sub)

    def panel(self):
        p = card(self.content)
        p.pack(fill="both", expand=True)
        inner = tk.Frame(p, bg=WHITE)
        inner.pack(fill="both", expand=True, padx=22, pady=20)
        return inner

    def summary_bar(self, parent, students):
        bar = tk.Frame(parent, bg=PALE, highlightbackground=SOFT, highlightthickness=1)
        avg = (sum(s.percentage for s in students) / len(students)) if students else 0
        tk.Label(bar, text=f"Students in class:  {len(students)}", bg=PALE, fg=DARK,
                 font=(FONT, 11, "bold")).pack(side="left", padx=18, pady=10)
        tk.Label(bar, text=f"Average percentage:  {avg:.1f}%", bg=PALE, fg=DARK,
                 font=(FONT, 11, "bold")).pack(side="right", padx=18, pady=10)
        return bar

    def record_card(self, parent, s):
        c = tk.Frame(parent, bg=WHITE, highlightbackground=SOFT, highlightthickness=1)
        top = tk.Frame(c, bg=WHITE)
        top.pack(fill="x", padx=22, pady=(18, 6))
        tk.Label(top, text=s.name, bg=WHITE, fg=DARK, font=(SERIF, 20, "bold")).pack(side="left")
        badge = tk.Label(top, text=f"Grade {s.grade}", bg=DANGER if s.grade == "F" else YELLOW,
                         fg=WHITE if s.grade == "F" else DARK,
                         font=(FONT, 11, "bold"), padx=14, pady=4)
        badge.pack(side="right")
        tk.Label(c, text=f"Student number {s.code}", bg=WHITE, fg=MUTED, font=(FONT, 10)
                 ).pack(anchor="w", padx=22)

        stats = tk.Frame(c, bg=WHITE)
        stats.pack(fill="x", padx=18, pady=16)
        items = [("Coursework", f"{s.coursework} / 60"),
                 ("Exam", f"{s.exam} / 100"),
                 ("Total", f"{s.total} / {MAX_TOTAL}"),
                 ("Overall", f"{s.percentage:.1f}%")]
        for i, (k, v) in enumerate(items):
            stats.columnconfigure(i, weight=1, uniform="s")
            box = tk.Frame(stats, bg=PALE)
            box.grid(row=0, column=i, sticky="ew", padx=4)
            tk.Label(box, text=k.upper(), bg=PALE, fg=MUTED, font=(FONT, 8, "bold")).pack(pady=(10, 0))
            tk.Label(box, text=v, bg=PALE, fg=DARK, font=(FONT, 14, "bold")).pack(pady=(2, 10))

        bar = tk.Canvas(c, height=12, bg=WHITE, highlightthickness=0)
        bar.pack(fill="x", padx=22, pady=(0, 20))

        def draw(_e=None):
            bar.delete("all")
            w = bar.winfo_width()
            bar.create_rectangle(0, 0, w, 12, fill=SOFT, outline=SOFT)
            bar.create_rectangle(0, 0, w * min(s.percentage, 100) / 100, 12,
                                 fill=DANGER if s.grade == "F" else MID, outline="")
        bar.bind("<Configure>", draw)
        return c

    def show_all(self):
        self.header("All student records", "Every student with marks, overall percentage and grade")
        p = self.panel()
        self.summary_bar(p, self.students).pack(side="bottom", fill="x", pady=(14, 0))
        wrap, tree = make_tree(p, height=14)
        wrap.pack(fill="both", expand=True)
        fill_tree(tree, self.students)

    def show_individual(self):
        self.header("Individual record", "Search by name or student number, then select a student")
        p = self.panel()
        p.columnconfigure(0, weight=5, uniform="c")
        p.columnconfigure(1, weight=6, uniform="c")
        p.rowconfigure(0, weight=1)
        right = tk.Frame(p, bg=WHITE)
        right.grid(row=0, column=1, sticky="nsew", padx=(24, 0))
        placeholder = tk.Label(right, text="Select a student on the left\nto see their record",
                               bg=PALE, fg=MUTED, font=(FONT, 12))
        placeholder.pack(fill="both", expand=True)

        def selected(s):
            for w in right.winfo_children():
                w.destroy()
            if s:
                self.record_card(right, s).pack(fill="x")

        picker = Picker(p, self, on_select=selected, cols=("name", "code", "pct", "grade"), height=14)
        picker.grid(row=0, column=0, sticky="nsew")

    def _extreme(self, highest):
        word = "Highest" if highest else "Lowest"
        self.header(f"{word} total score", f"The student with the {word.lower()} overall mark")
        p = self.panel()
        if not self.students:
            tk.Label(p, text="No students to show.", bg=WHITE, fg=MUTED, font=(FONT, 12)).pack(pady=40)
            return
        target = (max if highest else min)(s.total for s in self.students)
        winners = [s for s in self.students if s.total == target]
        for s in winners:
            self.record_card(p, s).pack(fill="x", pady=(0, 12))
        if len(winners) > 1:
            tk.Label(p, text=f"{len(winners)} students share this score.", bg=WHITE, fg=MUTED,
                     font=(FONT, 10)).pack(anchor="w")

    def show_highest(self):
        self._extreme(True)

    def show_lowest(self):
        self._extreme(False)

    def show_sort(self):
        self.header("Sort records", "Order the class by any field, ascending or descending")
        p = self.panel()
        ctl = tk.Frame(p, bg=WHITE)
        ctl.pack(fill="x", pady=(0, 14))
        tk.Label(ctl, text="Sort by", bg=WHITE, fg=MUTED, font=(FONT, 10)).pack(side="left", padx=(0, 8))
        keys = {"Student name": lambda s: s.name.lower(), "Student number": lambda s: s.code,
                "Coursework": lambda s: s.coursework, "Exam mark": lambda s: s.exam,
                "Overall percentage": lambda s: s.total}
        field = tk.StringVar(value="Overall percentage")
        cb = ttk.Combobox(ctl, textvariable=field, values=list(keys), state="readonly", width=20)
        cb.pack(side="left", padx=(0, 20))
        order = tk.StringVar(value="desc")
        for text, val in (("Ascending", "asc"), ("Descending", "desc")):
            tk.Radiobutton(ctl, text=text, value=val, variable=order, bg=WHITE, fg=INK, selectcolor=PALE,
                           activebackground=WHITE, font=(FONT, 10), command=lambda: apply()
                           ).pack(side="left", padx=6)
        holder = tk.Frame(p, bg=WHITE)
        holder.pack(side="bottom", fill="x")
        wrap, tree = make_tree(p, height=14)
        wrap.pack(fill="both", expand=True)

        def apply(_e=None):
            rows = sorted(self.students, key=keys[field.get()], reverse=order.get() == "desc")
            fill_tree(tree, rows)
            for w in holder.winfo_children():
                w.destroy()
            self.summary_bar(holder, rows).pack(fill="x", pady=(14, 0))
        cb.bind("<<ComboboxSelected>>", apply)
        apply()

    def show_charts(self):
        self.header("Charts & analytics", "Visual breakdown of grade counts and student percentages")
        p = self.panel()
        if not self.students:
            tk.Label(p, text="No student records available to plot.", bg=WHITE, fg=MUTED,
                     font=(FONT, 12)).pack(pady=40)
            return

        p.columnconfigure(0, weight=5, uniform="g")
        p.columnconfigure(1, weight=6, uniform="g")
        p.rowconfigure(0, weight=1)

        left_box = tk.Frame(p, bg=PALE, highlightbackground=SOFT, highlightthickness=1)
        left_box.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        tk.Label(left_box, text="GRADE DISTRIBUTION", bg=PALE, fg=MUTED,
                 font=(FONT, 9, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        grade_canvas = tk.Canvas(left_box, bg=PALE, highlightthickness=0)
        grade_canvas.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        right_box = tk.Frame(p, bg=PALE, highlightbackground=SOFT, highlightthickness=1)
        right_box.grid(row=0, column=1, sticky="nsew", padx=(12, 0))
        tk.Label(right_box, text="STUDENT OVERALL PERCENTAGES", bg=PALE, fg=MUTED,
                 font=(FONT, 9, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        pct_canvas = tk.Canvas(right_box, bg=PALE, highlightthickness=0)
        pct_canvas.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        grades = ("A", "B", "C", "D", "F")
        grade_colors = {"A": MID, "B": LIGHT, "C": YELLOW, "D": SOFT, "F": DANGER}
        counts = {g: sum(1 for s in self.students if s.grade == g) for g in grades}
        max_c = max(max(counts.values()), 1)
        total_n = len(self.students)

        def draw_grades(_e=None):
            grade_canvas.delete("all")
            w = max(grade_canvas.winfo_width(), 220)
            h = max(grade_canvas.winfo_height(), 220)
            pad_l, pad_r, pad_t, pad_b = 34, 16, 26, 36
            plot_w = max(w - pad_l - pad_r, 60)
            plot_h = max(h - pad_t - pad_b, 60)
            base_y = pad_t + plot_h

            grade_canvas.create_line(pad_l, base_y, w - pad_r, base_y, fill=MUTED)
            slot_w = plot_w / len(grades)
            bar_w = min(max(slot_w * 0.55, 18), 54)

            for idx, g in enumerate(grades):
                cnt = counts[g]
                share = (cnt / total_n) * 100
                bar_h = (cnt / max_c) * (plot_h - 14)
                cx = pad_l + (idx + 0.5) * slot_w
                x0 = cx - bar_w / 2
                x1 = cx + bar_w / 2
                y0 = base_y - bar_h

                grade_canvas.create_rectangle(x0, y0, x1, base_y,
                                              fill=grade_colors[g], outline=DARK)
                grade_canvas.create_text(cx, max(y0 - 11, pad_t - 6),
                                         text=f"{cnt} ({share:.0f}%)",
                                         fill=INK, font=(FONT, 8, "bold"))
                grade_canvas.create_text(cx, base_y + 15, text=g,
                                         fill=DARK, font=(FONT, 10, "bold"))

        ordered = sorted(self.students, key=lambda s: s.percentage, reverse=True)

        def draw_percentages(_e=None):
            pct_canvas.delete("all")
            w = max(pct_canvas.winfo_width(), 240)
            h = max(pct_canvas.winfo_height(), 220)
            name_w = 115
            right_margin = 46
            top_pad = 14
            bottom_pad = 24
            bar_area_w = max(w - name_w - right_margin, 60)
            avail_h = max(h - top_pad - bottom_pad, 40)
            row_h = avail_h / max(len(ordered), 1)
            bar_h = min(max(row_h * 0.62, 10), 26)

            # 40% pass mark guide line
            pass_x = name_w + (40.0 / 100.0) * bar_area_w
            pct_canvas.create_line(pass_x, top_pad - 6, pass_x, h - bottom_pad,
                                   fill=MUTED, dash=(3, 3))
            pct_canvas.create_text(pass_x, h - 10, text="40% pass",
                                   fill=MUTED, font=(FONT, 8))

            for idx, s in enumerate(ordered):
                cy = top_pad + (idx + 0.5) * row_h
                y0 = cy - bar_h / 2
                y1 = cy + bar_h / 2
                fill_w = max((min(s.percentage, 100.0) / 100.0) * bar_area_w, 2)
                color = DANGER if s.grade == "F" else (MID if s.percentage >= 70 else LIGHT)

                label = s.name if len(s.name) <= 15 else s.name[:14] + "…"
                pct_canvas.create_text(name_w - 8, cy, text=label, anchor="e",
                                       fill=INK, font=(FONT, 9))
                pct_canvas.create_rectangle(name_w, y0, name_w + bar_area_w, y1,
                                            fill=WHITE, outline=SOFT)
                pct_canvas.create_rectangle(name_w, y0, name_w + fill_w, y1,
                                            fill=color, outline="")
                pct_canvas.create_text(name_w + bar_area_w + 6, cy,
                                       text=f"{s.percentage:.1f}%", anchor="w",
                                       fill=DARK, font=(FONT, 8, "bold"))

        grade_canvas.bind("<Configure>", draw_grades)
        pct_canvas.bind("<Configure>", draw_percentages)

    def build_form(self, parent):
        form = tk.Frame(parent, bg=WHITE)
        vars_ = {k: tk.StringVar() for k in ("name", "code", "c1", "c2", "c3", "exam")}
        fields = [("Student name", "name", 0, 0, 2), ("Student number (1000-9999)", "code", 1, 0, 2),
                  ("Course mark 1 (/20)", "c1", 2, 0, 1), ("Course mark 2 (/20)", "c2", 2, 1, 1),
                  ("Course mark 3 (/20)", "c3", 3, 0, 1), ("Exam mark (/100)", "exam", 3, 1, 1)]
        for label, key, r, c, span in fields:
            f = tk.Frame(form, bg=WHITE)
            f.grid(row=r, column=c, columnspan=span, sticky="ew", padx=(0, 14), pady=7)
            tk.Label(f, text=label, bg=WHITE, fg=MUTED, font=(FONT, 9, "bold")).pack(anchor="w")
            make_entry(f, vars_[key], 30 if span == 2 else 14).pack(fill="x", ipady=7, pady=(4, 0))
        form.columnconfigure(0, weight=1)
        form.columnconfigure(1, weight=1)
        msg = tk.Label(form, text="", bg=WHITE, font=(FONT, 10), anchor="w")
        msg.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        form.vars, form.msg = vars_, msg
        return form

    @staticmethod
    def form_values(form):
        return {k: v.get() for k, v in form.vars.items()}

    @staticmethod
    def form_message(form, text, ok=False):
        form.msg.config(text=text, fg=OK if ok else DANGER)

    def show_add(self):
        self.header("Add a student", "Create a new record. It is saved to studentMarks.txt immediately")
        p = self.panel()
        form = self.build_form(p)
        form.pack(anchor="nw", fill="x", ipadx=0)
        form.config(width=520)

        def add():
            s, err = validate_form(self.form_values(form), self.students)
            if err:
                return self.form_message(form, err)
            self.students.append(s)
            self.persist()
            self.refresh_kpis()
            for v in form.vars.values():
                v.set("")
            self.form_message(form, f"Added {s.name} ({s.code}) - {s.percentage:.1f}%, grade {s.grade}.", True)

        btns = tk.Frame(p, bg=WHITE)
        btns.pack(anchor="w", pady=(16, 0))
        make_button(btns, "Add student", add).pack(side="left")
        make_button(btns, "Clear", lambda: [v.set("") for v in form.vars.values()], "ghost"
                    ).pack(side="left", padx=10)

    def show_delete(self):
        self.header("Delete a student", "Select a student by name or number, then remove the record")
        p = self.panel()
        info = tk.Label(p, text="No student selected", bg=WHITE, fg=MUTED, font=(FONT, 11))
        picker = Picker(p, self, on_select=lambda s: info.config(
            text=f"Selected: {s.name} ({s.code})" if s else "No student selected"),
            cols=ALL_COLS, height=12)
        picker.pack(fill="both", expand=True)
        bottom = tk.Frame(p, bg=WHITE)
        bottom.pack(fill="x", pady=(14, 0))
        info.pack(in_=bottom, side="left")

        def delete():
            s = picker.selected()
            if not s:
                return messagebox.showinfo("Delete", "Please select a student first.")
            if messagebox.askyesno("Confirm delete", f"Permanently delete {s.name} ({s.code})?"):
                self.students.remove(s)
                self.persist()
                self.refresh_kpis()
                picker.refresh()
                info.config(text=f"Deleted {s.name}.")
        make_button(bottom, "Delete selected", delete, "danger").pack(side="right")

    def show_update(self):
        self.header("Update a student", "Select a student, edit any field and save the changes")
        p = self.panel()
        p.columnconfigure(0, weight=5, uniform="c")
        p.columnconfigure(1, weight=6, uniform="c")
        p.rowconfigure(0, weight=1)
        state = {"student": None}
        right = tk.Frame(p, bg=WHITE)
        right.grid(row=0, column=1, sticky="nsew", padx=(24, 0))
        form = self.build_form(right)
        form.pack(fill="x")

        def pick(s):
            state["student"] = s
            if s:
                for k, v in zip(("name", "code", "c1", "c2", "c3", "exam"),
                                (s.name, s.code, s.c1, s.c2, s.c3, s.exam)):
                    form.vars[k].set(str(v))
                self.form_message(form, f"Editing {s.name}", True)

        picker = Picker(p, self, on_select=pick, cols=("name", "code", "pct", "grade"), height=14)
        picker.grid(row=0, column=0, sticky="nsew")

        def save():
            old = state["student"]
            if not old:
                return self.form_message(form, "Select a student from the list first.")
            new, err = validate_form(self.form_values(form), self.students, ignore_code=old.code)
            if err:
                return self.form_message(form, err)
            self.students[self.students.index(old)] = new
            state["student"] = new
            self.persist()
            self.refresh_kpis()
            picker.refresh(keep=new.code)
            self.form_message(form, f"Saved changes for {new.name}.", True)
        make_button(right, "Save changes", save).pack(anchor="w", pady=(16, 0))


if __name__ == "__main__":
    # Windows: give the app its own ID so the taskbar shows our icon instead of Python's
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("fatima.studentmanager.dashboard")
    except Exception:
        pass

    App().mainloop()