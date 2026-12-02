import tkinter as tk
import random
import os

CARD_BG = "#f0f9ff"
BLUE = "#0369a1"
GREY = "#6b7280"
FONT = "Helvetica"


def loadJokes():
    """Read randomJokes.txt and return a list of (setup, punchline) pairs."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "randomJokes.txt")
    jokes = []
    try:
        with open(path, encoding="utf-8") as file:
            for line in file:
                line = line.strip()
                if "?" in line:
                    setup, punchline = line.split("?", 1)
                    jokes.append((setup + "?", punchline))
    except FileNotFoundError:
        pass
    return jokes


def drawBackground():
    """Draw the background picture: blue gradient, rings and joke symbols."""
    for y in range(600):
        r = 10 + int(10 * y / 600)
        g = 30 + int(110 * y / 600)
        b = 80 + int(120 * y / 600)
        canvas.create_line(0, y, 800, y, fill=f"#{r:02x}{g:02x}{b:02x}")

    for x1, y1, x2, y2 in [(-120, -120, 260, 260), (560, 330, 960, 730),
                           (620, -160, 920, 140), (-80, 420, 200, 700)]:
        canvas.create_oval(x1, y1, x2, y2, outline="#2a7ab8", width=3)
        canvas.create_oval(x1 + 30, y1 + 30, x2 - 30, y2 - 30, outline="#2f86c6", width=2)

    for _ in range(22):
        canvas.create_text(random.randint(0, 800), random.randint(0, 600),
                           text=random.choice(["?", "!", "HA", "HA HA", ":)", "LOL"]),
                           font=(FONT, random.randint(22, 48), "bold"),
                           fill=random.choice(["#2a7ab8", "#3b93d4", "#5aa9e0"]))


def makeButton(parent, text, command, colour, hover, width=22):
    button = tk.Button(parent, text=text, command=command, bg=colour, fg="white",
                       activebackground=hover, activeforeground="white",
                       disabledforeground="#e5e7eb", font=(FONT, 14, "bold"),
                       relief="flat", bd=0, width=width, pady=8, cursor="hand2")
    # hover effect (only while the button is enabled)
    button.bind("<Enter>", lambda e: button.config(bg=hover) if button["state"] == "normal" else None)
    button.bind("<Leave>", lambda e: button.config(bg=colour))
    return button


def tellJoke():
    """Pick a random joke and show its setup."""
    global currentJoke
    if not jokes:
        setupLabel.config(text="Could not find randomJokes.txt")
        return
    newJoke = random.choice(jokes)
    while newJoke == currentJoke and len(jokes) > 1:
        newJoke = random.choice(jokes)
    currentJoke = newJoke

    setupLabel.config(text=currentJoke[0])
    punchlineLabel.config(text="")
    punchlineBtn.config(state="normal")
    nextBtn.config(state="normal")


def showPunchline():
    punchlineLabel.config(text=currentJoke[1])
    punchlineBtn.config(state="disabled")


jokes = loadJokes()
currentJoke = None

root = tk.Tk()
root.title("Alexa Joke Assistant")
root.geometry("800x600")
root.resizable(False, False)

canvas = tk.Canvas(root, width=800, height=600, highlightthickness=0)
canvas.pack()
drawBackground()

card = tk.Frame(root, bg=CARD_BG)
card.pack_propagate(False)
card.place(relx=0.5, rely=0.5, anchor="center", width=580, height=500)

tk.Label(card, text="ALEXA JOKES", font=(FONT, 32, "bold"),
         bg=CARD_BG, fg=BLUE).pack(pady=(30, 0))
tk.Label(card, text="Your personal joke-telling assistant", font=(FONT, 12),
         bg=CARD_BG, fg=GREY).pack(pady=(0, 15))

startBtn = makeButton(card, "Alexa tell me a Joke", tellJoke, "#0ea5e9", "#0284c7", width=26)
startBtn.pack()

setupLabel = tk.Label(card, text="Press the button and I'll tell you a joke!",
                      font=(FONT, 18, "bold"), bg=CARD_BG, fg="#1e293b",
                      wraplength=500, height=3)
setupLabel.pack(pady=(20, 0))
punchlineLabel = tk.Label(card, text="", font=(FONT, 16, "italic"), bg=CARD_BG,
                          fg="#ea580c", wraplength=500, height=3)
punchlineLabel.pack()

row = tk.Frame(card, bg=CARD_BG)
row.pack(pady=(10, 0))
punchlineBtn = makeButton(row, "Show Punchline", showPunchline, "#f59e0b", "#d97706", width=16)
punchlineBtn.config(state="disabled")
punchlineBtn.pack(side="left", padx=6)
nextBtn = makeButton(row, "Next Joke", tellJoke, "#22c55e", "#16a34a", width=12)
nextBtn.config(state="disabled")
nextBtn.pack(side="left", padx=6)

makeButton(card, "Quit", root.destroy, "#ef4444", "#dc2626", width=12).pack(pady=18)

root.mainloop()