import os
import tkinter as tk
from tkinter import ttk, messagebox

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
    """Return (Student, None) or (None, error message)."""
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
    """Flat button. style can be 'primary', 'ghost' or 'danger'."""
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
    """Put students into the table, matching whichever columns it has."""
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