import random
import time
import tkinter as tk
from collections import deque
from dataclasses import dataclass

# ivory theme colours
BG = "#f7f5ef"         # page
CARD = "#ffffff"       # boxes
TEXT = "#1f3d36"       # main text
SOFT = "#66756f"       # light text
ACCENT = "#1f5c4d"     # green for buttons and headings
ON_ACCENT = "#ffffff"  # text on green

# stores the score of one test
@dataclass
class Result:
    wpm: int
    accuracy: int
    mistakes: int
    seconds: int

# short sentences and longer paragraphs
prompts = [
    "My friends and I stayed late in the lab to finish our project on time.",
    "A cup of hot chai on a cold evening can make a long day feel better.",
    "Practice makes a person faster, so type a little every single day.",
    "Typing is a skill that grows with patience. Keep your eyes on the screen, "
    "relax your hands, and let accuracy come before speed.",
    "A good programmer writes small functions, tests them often, and fixes "
    "errors early. Clear code is easier to read, easy to share, and easy to improve.",
]
random.shuffle(prompts)           # random order once at the start
sentences = deque(prompts)        # queue: prompts then come one by one in order

history = []   # all results are saved here
sentence = ""
start_time = 0
duration = 60      # test length in seconds (30, 60 or 120)
time_left = 60
running = False   # True only while a test is going on

# gives a colour in between two colours (for the gradient)
def mix(colour1, colour2, amount):
    new_colour = "#"
    for i in (1, 3, 5):   # red, green, blue
        first = int(colour1[i:i + 2], 16)
        second = int(colour2[i:i + 2], 16)
        value = int(first + (second - first) * amount)
        new_colour += format(value, "02x")
    return new_colour

def write(x, y, text, size=13, color=None, font="Segoe UI"):
    return canvas.create_text(x, y, text=text, fill=color or TEXT,
                              font=(font, size), width=620, justify="center")

def button(x, y, text, command, main=False, width=220):
    global button_no
    button_no += 1
    tag = "button" + str(button_no)
    color = ACCENT if main else "#e3ebe6"   # light green
    text_color = ON_ACCENT if main else TEXT
    box = canvas.create_rectangle(x - width / 2, y - 22, x + width / 2, y + 22,
                                  fill=color, width=0, tags=tag)
    word = canvas.create_text(x, y, text=text, fill=text_color,
                              font=("Segoe UI", 12, "bold"), tags=tag)

    # change colour on mouse over, and run the function on click
    def paint(bg, fg):
        canvas.itemconfig(box, fill=bg)
        canvas.itemconfig(word, fill=fg)
        canvas.config(cursor="hand2" if bg == HOVER else "")

    canvas.tag_bind(tag, "<Enter>", lambda e: paint(HOVER, ON_ACCENT))
    canvas.tag_bind(tag, "<Leave>", lambda e: paint(color, text_color))
    canvas.tag_bind(tag, "<Button-1>", lambda e: command())

# every screen starts with this: clear, background, then title
def new_screen(title):
    global HOVER
    canvas.delete("all")
    for w in canvas.winfo_children():
        w.destroy()
    canvas.config(cursor="")
    HOVER = mix(ACCENT, TEXT, 0.25)
    for y in range(0, 620, 2):
        canvas.create_rectangle(0, y, 800, y + 2, width=0,
                                fill=mix(BG, CARD, y / 620))
    write(400, 62, title, 32, font="Georgia")
    canvas.create_line(360, 105, 440, 105, fill=ACCENT, width=3, capstyle="round")

def set_duration(seconds):
    global duration
    duration = seconds
    home()

def home():
    global running
    running = False
    new_screen("Typing Speed Test")
    write(400, 140, f"{duration} seconds, one prompt. How fast are you?", 13, SOFT)

    # main button
    button(400, 220, "Start Test", start_test, True, 280)

    # choose how long the test lasts (selected one is green)
    write(400, 285, "Test duration", 12, SOFT)
    for x, secs in [(280, 30), (400, 60), (520, 120)]:
        button(x, 330, f"{secs} sec", lambda s=secs: set_duration(s),
               duration == secs, 100)

    button(325, 410, "History", show_history, width=130)
    button(475, 410, "Exit", window.destroy, width=130)

def start_test():
    global sentence, start_time, time_left, running, test_no, entry
    global text_box, timer_text, live_text, bar

    # queue: take from front, add again at the back
    sentence = sentences.popleft()
    sentences.append(sentence)

    start_time = time.time()
    time_left = duration
    running = True
    test_no += 1

    new_screen("Keep typing")
    timer_text = write(400, 140, f"{duration} seconds left", 15, ACCENT, "Georgia")
    bar = canvas.create_line(104, 166, 696, 166, fill=ACCENT, width=8,
                             capstyle="round")

    text_box = tk.Text(canvas, width=44, height=3, wrap="word", bg=CARD, fg=SOFT,
                       font=("Georgia", 15), relief="flat", bd=0,
                       highlightthickness=0, cursor="arrow")
    text_box.insert("1.0", sentence)
    text_box.config(state="disabled")
    text_box.tag_config("right", foreground=TEXT)
    text_box.tag_config("wrong", foreground="white", background="#c0392b")
    canvas.create_window(400, 270, window=text_box, width=600, height=110)

    entry = tk.Entry(canvas, width=58, font=("Segoe UI", 13), bg=CARD, fg=TEXT,
                     insertbackground=TEXT, relief="solid", bd=1,
                     highlightthickness=0)
    canvas.create_window(400, 395, window=entry, width=600, height=40)
    entry.focus()
    entry.bind("<KeyRelease>", lambda event: show_progress())
    entry.bind("<Return>", lambda event: finish())   # enter key also submits
    entry.bind("<<Paste>>", lambda event: "break")   # stops copy paste

    live_text = write(400, 455, "Start typing to see your speed", 12, SOFT)
    button(325, 520, "Back", home, width=130)
    button(475, 520, "Submit", finish, True, 130)
    window.after(200, countdown, test_no)

# colour the letters and update speed while typing
def show_progress():
    if not running:
        return
    typed = entry.get()
    text_box.tag_remove("right", "1.0", "end")
    text_box.tag_remove("wrong", "1.0", "end")
    for i, (a, b) in enumerate(zip(sentence, typed)):
        tag = "right" if a == b else "wrong"
        text_box.tag_add(tag, f"1.{i}", f"1.{i + 1}")
    result = check(sentence, typed, time.time() - start_time)
    canvas.itemconfig(live_text,
                      text=f"{result.wpm} WPM   {result.accuracy}% accuracy")

# runs 5 times a second, time left comes from the real clock
def countdown(number):
    global time_left
    # stop the old timer if that test is already over
    if not running or number != test_no:
        return
    time_left = max(duration - int(time.time() - start_time), 0)
    canvas.itemconfig(timer_text, text=f"{time_left} seconds left")
    if time_left == 0:
        finish()
    else:
        canvas.coords(bar, 104, 166, 104 + 592 * time_left / duration, 166)
        window.after(200, countdown, number)

def check(original, typed, seconds):
    correct = 0
    # match both strings letter by letter
    for a, b in zip(original, typed):
        if a == b:
            correct += 1

    mistakes = len(typed) - correct

    minutes = max(seconds, 1) / 60   # max() so we never divide by zero
    wpm = round((correct / 5) / minutes)   # 5 letters are counted as 1 word

    accuracy = 0
    if len(typed) > 0:
        accuracy = round(correct / len(typed) * 100)

    return Result(wpm, accuracy, mistakes, round(seconds))

def finish():
    global running
    if not running:
        return
    running = False

    seconds = min(time.time() - start_time, duration)
    result = check(sentence, entry.get(), seconds)
    history.append(result)

    new_screen("Your Result")
    write(400, 220, result.wpm, 72, ACCENT, "Georgia")
    write(400, 295, "words per minute", 13, SOFT)

    # three small stats under the speed
    for x, value, name in [(244, f"{result.accuracy}%", "Accuracy"),
                           (400, f"{result.seconds} sec", "Time"),
                           (556, result.mistakes, "Mistakes")]:
        write(x, 380, value, 24, font="Georgia")
        write(x, 418, name, 11, SOFT)

    button(325, 510, "Home", home, width=130)
    button(475, 510, "Try Again", start_test, True, 130)

def show_history():
    new_screen("History")
    columns = [160, 270, 390, 510, 620]
    for x, name in zip(columns, ["Test", "WPM", "Accuracy", "Mistakes", "Time"]):
        write(x, 170, name, 12, ACCENT)

    if not history:
        write(400, 300, "No tests yet. Your scores will show up here.", 13, SOFT)

    # only showing last 6 so it fits on the screen
    first = max(len(history) - 6, 0)
    for i, r in enumerate(history[first:]):
        y = 220 + i * 45
        values = [first + i + 1, r.wpm, f"{r.accuracy}%", r.mistakes,
                  f"{r.seconds}s"]
        for x, value in zip(columns, values):
            write(x, y, value)
    button(400, 540, "Home", home)

# program starts from here
window = tk.Tk()
window.title("Typing Speed Test")
window.geometry("800x620")
window.resizable(False, False)
canvas = tk.Canvas(window, width=800, height=620, highlightthickness=0)
canvas.pack()
button_no = 0
test_no = 0
home()

if __name__ == "__main__":
    window.mainloop()