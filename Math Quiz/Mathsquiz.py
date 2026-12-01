import tkinter as tk
import random

TOTAL_QUESTIONS = 10
BAR_WIDTH = 440

CARD_BG = "#fdf4ff"
PURPLE = "#6d28d9"
GREY = "#6b7280"
GREEN = "#16a34a"
RED = "#dc2626"
ORANGE = "#ea580c"
FONT = "Helvetica"

# name, description, min number, max number, button colour
LEVELS = {
    1: ("Easy", "single digit", 1, 9, "#22c55e"),
    2: ("Moderate", "double digit", 10, 99, "#f59e0b"),
    3: ("Advanced", "4 digit", 1000, 9999, "#ef4444"),
}

# game state
level = 1
score = 0
questionNum = 0
attempt = 1
correctAnswer = 0
locked = False
pendingJob = None


def randomInt(level):
    """Return a random number sized for the chosen difficulty level."""
    return random.randint(LEVELS[level][2], LEVELS[level][3])


def decideOperation():
    """Randomly return '+' or '-'."""
    return random.choice(["+", "-"])


def drawBackground():
    """Draw the background picture: a purple gradient, rings and maths symbols."""
    for y in range(600):
        r = 24 + int(116 * y / 600)
        g = 20 + int(20 * y / 600)
        b = 70 + int(90 * y / 600)
        canvas.create_line(0, y, 800, y, fill=f"#{r:02x}{g:02x}{b:02x}")

    for x1, y1, x2, y2 in [(-120, -120, 260, 260), (560, 330, 960, 730),
                           (620, -160, 920, 140), (-80, 420, 200, 700)]:
        canvas.create_oval(x1, y1, x2, y2, outline="#6a4bbf", width=3)
        canvas.create_oval(x1 + 30, y1 + 30, x2 - 30, y2 - 30, outline="#5a3fa8", width=2)

    for _ in range(24):
        canvas.create_text(random.randint(0, 800), random.randint(0, 600),
                           text=random.choice(["+", "-", "×", "÷", "=", "3", "7", "9"]),
                           font=(FONT, random.randint(22, 50), "bold"),
                           fill=random.choice(["#7a5bd0", "#9a6ee0", "#b57cd8"]))


def clearCard():
    for widget in card.winfo_children():
        widget.destroy()


def makeButton(parent, text, command, colour, width=28):
    return tk.Button(parent, text=text, command=command, bg=colour, fg="white",
                     activebackground=colour, activeforeground="white",
                     font=(FONT, 14, "bold"), relief="flat", bd=0,
                     width=width, pady=8, cursor="hand2")


def displayMenu():
    """Show the difficulty level menu."""
    clearCard()
    tk.Label(card, text="MATHS QUIZ", font=(FONT, 36, "bold"),
             bg=CARD_BG, fg=PURPLE).pack(pady=(40, 0))
    tk.Label(card, text="+  -  =", font=(FONT, 20), bg=CARD_BG,
             fg="#c084fc").pack()
    tk.Label(card, text="DIFFICULTY LEVEL", font=(FONT, 14, "bold"),
             bg=CARD_BG, fg=GREY).pack(pady=(25, 12))

    for number, (name, desc, low, high, colour) in LEVELS.items():
        makeButton(card, f"{number}. {name}  ({desc})",
                   lambda n=number: startQuiz(n), colour).pack(pady=7)


def startQuiz(chosenLevel):
    global level, score, questionNum, progress, bar
    global questionLabel, scoreLabel, problemLabel, entry, submitBtn, feedbackLabel

    level = chosenLevel
    score = 0
    questionNum = 0
    clearCard()

    header = tk.Frame(card, bg=CARD_BG)
    header.pack(fill="x", padx=45, pady=(30, 8))
    questionLabel = tk.Label(header, font=(FONT, 13, "bold"), bg=CARD_BG, fg=GREY)
    questionLabel.pack(side="left")
    scoreLabel = tk.Label(header, text="Score: 0", font=(FONT, 16, "bold"),
                          bg=CARD_BG, fg=PURPLE)
    scoreLabel.pack(side="right")

    progress = tk.Canvas(card, width=BAR_WIDTH, height=10, bg="#e9d5ff",
                         highlightthickness=0)
    progress.pack()
    bar = progress.create_rectangle(0, 0, 0, 10, fill=PURPLE, width=0)

    tk.Label(card, text=f"{LEVELS[level][0]} mode", font=(FONT, 11),
             bg=CARD_BG, fg=GREY).pack(pady=(15, 0))
    problemLabel = tk.Label(card, font=(FONT, 44, "bold"), bg=CARD_BG, fg="#1e1b4b")
    problemLabel.pack(pady=15)

    entry = tk.Entry(card, font=(FONT, 26), justify="center", width=10,
                     relief="flat", highlightthickness=3,
                     highlightbackground="#d8b4fe", highlightcolor=PURPLE)
    entry.pack(ipady=6)
    entry.bind("<Return>", submitAnswer)

    submitBtn = makeButton(card, "Submit", submitAnswer, PURPLE, width=14)
    submitBtn.pack(pady=18)
    feedbackLabel = tk.Label(card, font=(FONT, 14, "bold"), bg=CARD_BG)
    feedbackLabel.pack()

    makeButton(card, "← Back to Menu", backToMenu, GREY, width=16).pack(pady=(15, 0))

    nextQuestion()


def backToMenu():
    """Cancel the current quiz and return to the difficulty menu."""
    global pendingJob
    if pendingJob is not None:
        root.after_cancel(pendingJob)
        pendingJob = None
    displayMenu()


def nextQuestion():
    global questionNum
    questionNum += 1
    if questionNum > TOTAL_QUESTIONS:
        displayResults()
        return
    questionLabel.config(text=f"Question {questionNum}/{TOTAL_QUESTIONS}")
    displayProblem()


def displayProblem():
    """Create a new problem, show it and get ready for the user's answer."""
    global attempt, correctAnswer, locked
    attempt = 1
    locked = False

    num1 = randomInt(level)
    num2 = randomInt(level)
    operation = decideOperation()
    if operation == "+":
        correctAnswer = num1 + num2
    else:
        correctAnswer = num1 - num2

    problemLabel.config(text=f"{num1} {operation} {num2} =")
    entry.config(state="normal")
    entry.delete(0, tk.END)
    entry.focus_set()
    submitBtn.config(state="normal")
    feedbackLabel.config(text="You have 2 chances", fg=GREY)


def submitAnswer(event=None):
    global attempt, score
    if locked:
        return

    try:
        userAnswer = int(entry.get().strip())
    except ValueError:
        feedbackLabel.config(text="Please enter a whole number", fg=ORANGE)
        return

    if isCorrect(userAnswer, correctAnswer, attempt):
        if attempt == 1:
            score += 10
        else:
            score += 5
        scoreLabel.config(text=f"Score: {score}")
        finishQuestion()
    elif attempt == 1:
        attempt = 2
        entry.delete(0, tk.END)
    else:
        finishQuestion()


def isCorrect(userAnswer, correctAnswer, attempt):
    """Check the answer, show a message and return True or False."""
    if userAnswer == correctAnswer:
        points = 10 if attempt == 1 else 5
        feedbackLabel.config(text=f"Correct! +{points} points", fg=GREEN)
        return True
    if attempt == 1:
        feedbackLabel.config(text="Not quite - try once more!", fg=RED)
    else:
        feedbackLabel.config(text=f"Wrong! The answer was {correctAnswer}", fg=RED)
    return False


def finishQuestion():
    """Lock the inputs, fill the progress bar and move on after a short pause."""
    global locked, pendingJob
    locked = True
    entry.config(state="disabled")
    submitBtn.config(state="disabled")
    progress.coords(bar, 0, 0, questionNum / TOTAL_QUESTIONS * BAR_WIDTH, 10)
    pendingJob = root.after(1100, nextQuestion)


def displayResults():
    """Show the final score out of 100, the rank and the play again option."""
    clearCard()

    ranks = [(90, "A+", "Outstanding!", "#16a34a"),
             (80, "A", "Excellent work!", "#22c55e"),
             (70, "B", "Great job!", "#0ea5e9"),
             (60, "C", "Good effort!", "#f59e0b"),
             (50, "D", "Keep practising!", "#ea580c")]
    grade, message, colour = "F", "Don't give up, try again!", "#dc2626"
    for limit, g, m, c in ranks:
        if score > limit:
            grade, message, colour = g, m, c
            break

    tk.Label(card, text="QUIZ COMPLETE!", font=(FONT, 30, "bold"),
             bg=CARD_BG, fg=PURPLE).pack(pady=(40, 10))
    tk.Label(card, text="Your final score", font=(FONT, 13),
             bg=CARD_BG, fg=GREY).pack()
    tk.Label(card, text=f"{score} / 100", font=(FONT, 44, "bold"),
             bg=CARD_BG, fg="#1e1b4b").pack(pady=5)
    tk.Label(card, text=grade, font=(FONT, 52, "bold"),
             bg=CARD_BG, fg=colour).pack()
    tk.Label(card, text=message, font=(FONT, 14), bg=CARD_BG,
             fg=GREY).pack(pady=(0, 15))

    tk.Label(card, text="Would you like to play again?", font=(FONT, 12, "bold"),
             bg=CARD_BG, fg=GREY).pack()
    row = tk.Frame(card, bg=CARD_BG)
    row.pack(pady=10)
    makeButton(row, "Play Again", displayMenu, "#22c55e", width=11).pack(side="left", padx=8)
    makeButton(row, "Quit", root.destroy, "#ef4444", width=11).pack(side="left", padx=8)


root = tk.Tk()
root.title("Maths Quiz")
root.geometry("800x600")
root.resizable(False, False)

canvas = tk.Canvas(root, width=800, height=600, highlightthickness=0)
canvas.pack()
drawBackground()

card = tk.Frame(root, bg=CARD_BG)
card.pack_propagate(False)
card.place(relx=0.5, rely=0.5, anchor="center", width=540, height=470)

displayMenu()
root.mainloop()