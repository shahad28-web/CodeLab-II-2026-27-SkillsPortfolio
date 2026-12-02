import tkinter as tk
from tkinter import ttk, messagebox
import random
import os

FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "studentMarks.txt")

SIDE_BG = "#134e4a"
SIDE_HOVER = "#0f766e"
SIDE_ACTIVE = "#14b8a6"
CONTENT_BG = "#f0fdfa"
TEAL = "#0d9488"
TEAL_HOVER = "#0f766e"
DARK = "#134e4a"
GREY = "#64748b"
FONT = "Helvetica"

# table headings, widths and alignment
COLUMN_INFO = [("Name", 160, "w"), ("Number", 65, "center"),
               ("Coursework (/60)", 115, "center"), ("Exam (/100)", 80, "center"),
               ("Total (/160)", 85, "center"), ("Percentage", 80, "center"),
               ("Grade", 55, "center")]

FIELDS = ["Student Name", "Student Number (1000-9999)", "Coursework 1 (out of 20)",
          "Coursework 2 (out of 20)", "Coursework 3 (out of 20)", "Exam Mark (out of 100)"]

students = []
menuButtons = []
activeButton = None


# ---------- data handling ----------
def loadStudents():
    """Read studentMarks.txt and return a list of student dictionaries."""
    data = []
    try:
        with open(FILE_PATH, encoding="utf-8") as file:
            lines = file.read().splitlines()
    except FileNotFoundError:
        return data
    for line in lines[1:]:                      # first line is the class size
        parts = line.strip().split(",")
        if len(parts) == 6:
            try:
                data.append({"code": int(parts[0]), "name": parts[1].strip(),
                             "marks": [int(parts[2]), int(parts[3]), int(parts[4])],
                             "exam": int(parts[5])})
            except ValueError:
                continue
    return data


def saveStudents():
    """Write every student back to studentMarks.txt."""
    with open(FILE_PATH, "w", encoding="utf-8") as file:
        file.write(f"{len(students)}\n")
        for s in students:
            m = s["marks"]
            file.write(f"{s['code']},{s['name']},{m[0]},{m[1]},{m[2]},{s['exam']}\n")


def calcTotal(s):
    return sum(s["marks"]) + s["exam"]


def calcPercentage(s):
    return calcTotal(s) / 160 * 100


def calcGrade(percentage):
    if percentage >= 70:
        return "A"
    if percentage >= 60:
        return "B"
    if percentage >= 50:
        return "C"
    if percentage >= 40:
        return "D"
    return "F"


# ---------- shared widgets ----------
def drawBackground():
    """Draw the background picture: a teal gradient, rings and grade symbols."""
    for y in range(680):
        r = 15 + int(2 * y / 680)
        g = 23 + int(71 * y / 680)
        b = 42 + int(47 * y / 680)
        canvas.create_line(0, y, 1000, y, fill=f"#{r:02x}{g:02x}{b:02x}")

    for x1, y1, x2, y2 in [(-140, -140, 280, 280), (700, 380, 1100, 780),
                           (760, -160, 1060, 140), (-100, 480, 220, 800)]:
        canvas.create_oval(x1, y1, x2, y2, outline="#1f6f6a", width=3)
        canvas.create_oval(x1 + 30, y1 + 30, x2 - 30, y2 - 30, outline="#1a5f5b", width=2)

    for _ in range(24):
        canvas.create_text(random.randint(0, 1000), random.randint(0, 680),
                           text=random.choice(["A", "B", "C", "D", "F", "%", "70%", "100"]),
                           font=(FONT, random.randint(22, 50), "bold"),
                           fill=random.choice(["#1d6b66", "#23807a", "#2b948d"]))


def makeButton(parent, text, command, colour, hover, width=16):
    button = tk.Button(parent, text=text, command=command, bg=colour, fg="white",
                       activebackground=hover, activeforeground="white",
                       font=(FONT, 12, "bold"), relief="flat", bd=0,
                       width=width, pady=7, cursor="hand2")
    button.bind("<Enter>", lambda e: button.config(bg=hover))
    button.bind("<Leave>", lambda e: button.config(bg=colour))
    return button


def addHeading(title, subtitle):
    tk.Label(content, text=title, font=(FONT, 22, "bold"),
             bg=CONTENT_BG, fg=DARK).pack(anchor="w")
    tk.Label(content, text=subtitle, font=(FONT, 11),
             bg=CONTENT_BG, fg=GREY).pack(anchor="w", pady=(0, 12))


def addSummary(text):
    tk.Label(content, text=text, font=(FONT, 12, "bold"), bg="#ccfbf1", fg=DARK,
             padx=12, pady=8, anchor="w").pack(fill="x", pady=(12, 0))


def makeTable(rows):
    """Create a table. Tables with 10 or more rows get a scrollbar and fill the space."""
    frame = tk.Frame(content, bg=CONTENT_BG)
    tree = ttk.Treeview(frame, columns=[c[0] for c in COLUMN_INFO], show="headings",
                        height=rows, selectmode="browse")
    for name, width, anchor in COLUMN_INFO:
        tree.heading(name, text=name)
        tree.column(name, width=width, anchor=anchor)
    tree.tag_configure("odd", background="#e6f7f4")
    tree.tag_configure("even", background="white")
    tree.pack(side="left", fill="both", expand=True)

    if rows >= 10:
        scroll = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        frame.pack(fill="both", expand=True)
    else:
        frame.pack(fill="x")
    return tree


def fillTable(tree, studentList):
    tree.delete(*tree.get_children())
    for i, s in enumerate(studentList):
        percentage = calcPercentage(s)
        row = (s["name"], s["code"], sum(s["marks"]), s["exam"], calcTotal(s),
               f"{percentage:.1f}%", calcGrade(percentage))
        tree.insert("", "end", values=row, tags=("even" if i % 2 == 0 else "odd",))


def makeCombo(values):
    combo = ttk.Combobox(content, values=values, state="readonly",
                         font=(FONT, 12), width=40)
    combo.pack(anchor="w", pady=(0, 12))
    return combo


def studentChoices():
    return [f"{s['name']} ({s['code']})" for s in students]


def getSelected(combo):
    index = combo.current()
    return students[index] if index >= 0 else None


def makeForm():
    form = tk.Frame(content, bg=CONTENT_BG)
    form.pack(anchor="w")
    entries = []
    for row, text in enumerate(FIELDS):
        tk.Label(form, text=text, font=(FONT, 12), bg=CONTENT_BG, fg=DARK,
                 width=26, anchor="w").grid(row=row, column=0, pady=6)
        entry = tk.Entry(form, font=(FONT, 12), width=28, relief="flat",
                         highlightthickness=2, highlightbackground="#99f6e4",
                         highlightcolor=TEAL)
        entry.grid(row=row, column=1, pady=6, ipady=4)
        entries.append(entry)
    return entries


def readForm(entries, ignore=None):
    """Validate the form. Return a student dictionary, or None if something is wrong."""
    name = entries[0].get().strip()
    if name == "" or "," in name:
        messagebox.showerror("Invalid name", "Please enter a name (commas are not allowed).")
        return None
    try:
        code = int(entries[1].get())
        marks = [int(e.get()) for e in entries[2:5]]
        exam = int(entries[5].get())
    except ValueError:
        messagebox.showerror("Invalid input", "The student number and all marks must be whole numbers.")
        return None

    if not 1000 <= code <= 9999:
        messagebox.showerror("Invalid number", "The student number must be between 1000 and 9999.")
        return None
    if any(s["code"] == code and s is not ignore for s in students):
        messagebox.showerror("Duplicate number", "That student number is already in use.")
        return None
    if any(m < 0 or m > 20 for m in marks):
        messagebox.showerror("Invalid marks", "Each coursework mark must be between 0 and 20.")
        return None
    if not 0 <= exam <= 100:
        messagebox.showerror("Invalid marks", "The exam mark must be between 0 and 100.")
        return None
    return {"code": code, "name": name, "marks": marks, "exam": exam}


# ---------- menu screens ----------
def showAll():
    addHeading("All Student Records", "Results for every student in the class")
    tree = makeTable(10)
    fillTable(tree, students)
    average = sum(calcPercentage(s) for s in students) / len(students) if students else 0
    addSummary(f"Number of students: {len(students)}      Average percentage: {average:.1f}%")


def viewOne():
    addHeading("Individual Student Record", "Choose a student to see their results")
    combo = makeCombo(studentChoices())
    tree = makeTable(3)

    def show(event=None):
        s = getSelected(combo)
        fillTable(tree, [s] if s else [])

    combo.bind("<<ComboboxSelected>>", show)
    if students:
        combo.current(0)
        show()


def showExtreme(word, function):
    addHeading(f"{word} Total Score", f"The student with the {word.lower()} overall mark")
    tree = makeTable(3)
    if not students:
        addSummary("There are no student records.")
        return
    value = function(calcTotal(s) for s in students)
    fillTable(tree, [s for s in students if calcTotal(s) == value])   # includes any ties
    addSummary(f"{word} total score: {value} out of 160")


def showHighest():
    showExtreme("Highest", max)


def showLowest():
    showExtreme("Lowest", min)


def sortRecords():
    addHeading("Sort Student Records", "Choose how to sort the records")
    options = tk.Frame(content, bg=CONTENT_BG)
    options.pack(anchor="w", pady=(0, 12))

    sortBy = ttk.Combobox(options, values=["Name", "Student Number", "Overall Percentage"],
                          state="readonly", font=(FONT, 12), width=20)
    sortBy.current(0)
    sortBy.pack(side="left")
    order = tk.StringVar(value="asc")
    for text, value in [("Ascending", "asc"), ("Descending", "desc")]:
        tk.Radiobutton(options, text=text, variable=order, value=value, bg=CONTENT_BG,
                       activebackground=CONTENT_BG, font=(FONT, 11)).pack(side="left", padx=8)

    tree = makeTable(10)

    def applySort():
        keys = {"Name": lambda s: s["name"].lower(),
                "Student Number": lambda s: s["code"],
                "Overall Percentage": calcPercentage}
        result = sorted(students, key=keys[sortBy.get()], reverse=(order.get() == "desc"))
        fillTable(tree, result)

    makeButton(options, "Sort", applySort, TEAL, TEAL_HOVER, width=8).pack(side="left", padx=8)
    applySort()


def addStudent():
    addHeading("Add a Student", "Fill in every field then press Add Student")
    entries = makeForm()

    def add():
        s = readForm(entries)
        if s:
            students.append(s)
            saveStudents()
            messagebox.showinfo("Student added", f"{s['name']} has been added.")
            for entry in entries:
                entry.delete(0, tk.END)

    makeButton(content, "Add Student", add, TEAL, TEAL_HOVER).pack(anchor="w", pady=(18, 0))


def deleteStudent():
    addHeading("Delete a Student", "Select a student to remove from the file")
    combo = makeCombo(studentChoices())
    tree = makeTable(3)

    def show(event=None):
        s = getSelected(combo)
        fillTable(tree, [s] if s else [])

    def delete():
        s = getSelected(combo)
        if s is None:
            messagebox.showwarning("No student", "Please select a student first.")
            return
        if messagebox.askyesno("Confirm delete", f"Delete {s['name']} ({s['code']})?"):
            students.remove(s)
            saveStudents()
            messagebox.showinfo("Deleted", f"{s['name']} has been deleted.")
            openScreen(activeButton, deleteStudent)

    combo.bind("<<ComboboxSelected>>", show)
    makeButton(content, "Delete Student", delete, "#dc2626", "#b91c1c").pack(anchor="w", pady=(15, 0))
    if students:
        combo.current(0)
        show()


def updateStudent():
    addHeading("Update a Student", "Select a student, edit their details and press Save Changes")
    combo = makeCombo(studentChoices())
    entries = makeForm()

    def fill(event=None):
        s = getSelected(combo)
        if s is None:
            return
        values = [s["name"], s["code"], *s["marks"], s["exam"]]
        for entry, value in zip(entries, values):
            entry.delete(0, tk.END)
            entry.insert(0, value)

    def save():
        s = getSelected(combo)
        if s is None:
            messagebox.showwarning("No student", "Please select a student first.")
            return
        newData = readForm(entries, ignore=s)
        if newData:
            s.update(newData)
            saveStudents()
            messagebox.showinfo("Updated", f"{s['name']}'s record has been updated.")
            openScreen(activeButton, updateStudent)

    combo.bind("<<ComboboxSelected>>", fill)
    makeButton(content, "Save Changes", save, TEAL, TEAL_HOVER).pack(anchor="w", pady=(18, 0))
    if students:
        combo.current(0)
        fill()


# ---------- window setup ----------
def openScreen(button, screen):
    """Highlight the chosen menu button, clear the content area and show the screen."""
    global activeButton
    activeButton = button
    for b in menuButtons:
        b.config(bg=SIDE_ACTIVE if b is button else SIDE_BG)
    for widget in content.winfo_children():
        widget.destroy()
    screen()


def hoverOn(button):
    if button is not activeButton:
        button.config(bg=SIDE_HOVER)


def hoverOff(button):
    button.config(bg=SIDE_ACTIVE if button is activeButton else SIDE_BG)


students = loadStudents()

root = tk.Tk()
root.title("Student Manager")
root.geometry("1000x680")
root.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")
style.configure("Treeview", rowheight=30, font=(FONT, 11), background="white",
                fieldbackground="white", foreground="#1e293b")
style.configure("Treeview.Heading", font=(FONT, 11, "bold"), background=DARK,
                foreground="white", relief="flat")
style.map("Treeview.Heading", background=[("active", TEAL)])
style.map("Treeview", background=[("selected", "#99f6e4")],
          foreground=[("selected", DARK)])

canvas = tk.Canvas(root, width=1000, height=680, highlightthickness=0)
canvas.pack()
drawBackground()

card = tk.Frame(root, bg=CONTENT_BG)
card.place(relx=0.5, rely=0.5, anchor="center", width=940, height=620)

sidebar = tk.Frame(card, bg=SIDE_BG, width=230)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

content = tk.Frame(card, bg=CONTENT_BG)
content.pack(side="right", fill="both", expand=True, padx=20, pady=20)

tk.Label(sidebar, text="STUDENT\nMANAGER", font=(FONT, 20, "bold"), bg=SIDE_BG,
         fg="white").pack(pady=(25, 15))

MENU = [("MENU", None),
        ("1   View all records", showAll),
        ("2   View one record", viewOne),
        ("3   Highest total score", showHighest),
        ("4   Lowest total score", showLowest),
        ("EXTENSION", None),
        ("5   Sort records", sortRecords),
        ("6   Add a student", addStudent),
        ("7   Delete a student", deleteStudent),
        ("8   Update a student", updateStudent)]

for text, screen in MENU:
    if screen is None:
        tk.Label(sidebar, text=text, font=(FONT, 9, "bold"), bg=SIDE_BG,
                 fg="#5eead4").pack(anchor="w", padx=18, pady=(12, 4))
        continue
    button = tk.Button(sidebar, text=text, font=(FONT, 12), bg=SIDE_BG, fg="white",
                       activebackground=SIDE_ACTIVE, activeforeground="white",
                       relief="flat", bd=0, anchor="w", padx=18, pady=7, cursor="hand2")
    button.config(command=lambda b=button, s=screen: openScreen(b, s))
    button.bind("<Enter>", lambda e, b=button: hoverOn(b))
    button.bind("<Leave>", lambda e, b=button: hoverOff(b))
    button.pack(fill="x")
    menuButtons.append(button)

quitButton = makeButton(sidebar, "Quit", root.destroy, "#ef4444", "#dc2626", width=12)
quitButton.pack(side="bottom", pady=20)

openScreen(menuButtons[0], showAll)
root.mainloop()