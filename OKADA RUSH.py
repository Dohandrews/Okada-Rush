
"""
OKADA RUSH

Name:Doh Andrews Delali
Index No:2526400687

"""


import tkinter as tk
import random

# ==================================================
# OKADA RUSH - RESPONSIVE EDITION
# ==================================================

root = tk.Tk()
root.title("OKADA RUSH - Ultimate Edition")
root.configure(bg="#07111f")
root.state("zoomed")

# Automatically calculate game size from screen size
SCREEN_W = root.winfo_screenwidth()
SCREEN_H = root.winfo_screenheight()

CELL = max(48, min(80, (SCREEN_H - 250) // 9,
                   (SCREEN_W - 80) // 9))

LANES = 9
ROWS = max(7, min(10, (SCREEN_H - 250) // CELL))

WIDTH = CELL * LANES
HEIGHT = CELL * ROWS

PLAYER_ROW = ROWS - 2

START_SPEED = 240
SPAWN_EVERY = 3
START_LIVES = 3
HIGH_SCORE_FILE = "okada_highscore.txt"

BG = "#07111f"
PANEL = "#102238"
ROAD = "#182b40"
GOLD = "#ffd600"
WHITE = "#ffffff"
BLUE = "#00bfff"
GREEN = "#00e676"
RED = "#ff1744"

CAR_COLOURS = [
    "#fbc02d", "#e53935", "#1e88e5",
    "#8e24aa", "#fb8c00", "#00897b",
    "#f5f5f5", "#6d4c41", "#d81b60"
]

KEYS = {
    "left": -1, "a": -1,
    "right": 1, "d": 1
}

# ==================================================
# GAME LOGIC
# ==================================================

def move_down(items):
    return [(lane, row + 1) for lane, row in items]


def on_road(items):
    return [(lane, row) for lane, row in items if row < ROWS]


def clamp_lane(lane):
    return max(0, min(LANES - 1, lane))


def spawn_cars(count):
    count = min(count, LANES)
    return [(lane, 0) for lane in random.sample(range(LANES), count)]


def cars_per_spawn(level):
    if level >= 6:
        return 3
    if level >= 3:
        return 2
    return 1


def level_for(score):
    return score // 10 + 1


def speed_for(level):
    return max(85, START_SPEED - (level - 1) * 12)


def load_high_score():
    try:
        with open(HIGH_SCORE_FILE, "r") as f:
            return int(f.read().strip())
    except (FileNotFoundError, ValueError):
        return 0


def save_high_score(value):
    with open(HIGH_SCORE_FILE, "w") as f:
        f.write(str(value))


# ==================================================
# GAME VARIABLES
# ==================================================

player_lane = LANES // 2
cars = []
coins = []
shields = []

score = 0
level = 1
lives = START_LIVES
shield_count = 0
tick = 0

high_score = load_high_score()

running = False
paused = False
loop_id = None

# ==================================================
# INTERFACE
# ==================================================

tk.Label(
    root,
    text="OKADA RUSH",
    font=("Segoe UI", 30, "bold"),
    fg=GOLD,
    bg=BG
).pack(pady=(8, 0))

tk.Label(
    root,
    text="DODGE TRAFFIC  •  COLLECT COINS  •  SURVIVE",
    font=("Segoe UI", 11, "bold"),
    fg="#90a4ae",
    bg=BG
).pack(pady=(0, 8))

info_panel = tk.Frame(root, bg=PANEL, padx=15, pady=7)
info_panel.pack(fill="x", padx=20, pady=(0, 8))

score_label = tk.Label(
    info_panel, text="",
    font=("Consolas", 12, "bold"),
    fg=WHITE, bg=PANEL
)
score_label.pack()

lives_label = tk.Label(
    info_panel, text="",
    font=("Segoe UI", 12, "bold"),
    fg=RED, bg=PANEL
)
lives_label.pack()

shield_label = tk.Label(
    info_panel, text="",
    font=("Segoe UI", 12, "bold"),
    fg=BLUE, bg=PANEL
)
shield_label.pack()

canvas = tk.Canvas(
    root,
    width=WIDTH,
    height=HEIGHT,
    bg=ROAD,
    highlightthickness=3,
    highlightbackground=GOLD
)
canvas.pack(padx=10, pady=3)

tk.Label(
    root,
    text="← → or A / D: MOVE     P: PAUSE     SPACE: START",
    font=("Segoe UI", 10, "bold"),
    fg=WHITE,
    bg=BG
).pack(pady=(5, 2))

tk.Label(
    root,
    text="SPECIAL FEATURE: BLUE SHIELDS PROTECT YOU FROM ONE CRASH!",
    font=("Segoe UI", 10, "bold"),
    fg=BLUE,
    bg=BG
).pack(pady=(0, 5))

# ==================================================
# DRAW ROAD
# ==================================================

def draw_road():
    canvas.delete("road")

    for lane in range(1, LANES):
        x = lane * CELL

        for y in range(0, HEIGHT, 40):
            canvas.create_line(
                x, y, x, y + 20,
                fill="#526477",
                width=3,
                tags="road"
            )


# ==================================================
# SCORE DISPLAY
# ==================================================

def update_labels():
    score_label.config(
        text=f"SCORE: {score}     LEVEL: {level}     BEST: {high_score}"
    )

    lives_label.config(
        text="LIVES: " + ("♥ " * lives if lives > 0 else "0")
    )

    shield_label.config(
        text=f"SHIELDS: {shield_count}"
    )


# ==================================================
# DRAW MOTORCYCLE
# ==================================================

def draw_motorcycle():
    x = player_lane * CELL
    y = PLAYER_ROW * CELL

    # Protective shield
    if shield_count > 0:
        canvas.create_oval(
            x + 3, y + 2,
            x + CELL - 3, y + CELL - 2,
            outline=BLUE,
            width=4,
            tags="piece"
        )

    # Rear wheel
    canvas.create_oval(
        x + CELL * 0.25, y + CELL * 0.68,
        x + CELL * 0.75, y + CELL * 0.98,
        fill="#080808", outline=WHITE,
        width=2, tags="piece"
    )

    # Front wheel
    canvas.create_oval(
        x + CELL * 0.25, y + CELL * 0.02,
        x + CELL * 0.75, y + CELL * 0.32,
        fill="#080808", outline=WHITE,
        width=2, tags="piece"
    )

    # Motorcycle body
    canvas.create_polygon(
        x + CELL * 0.50, y + CELL * 0.15,
        x + CELL * 0.25, y + CELL * 0.40,
        x + CELL * 0.18, y + CELL * 0.70,
        x + CELL * 0.82, y + CELL * 0.70,
        x + CELL * 0.75, y + CELL * 0.40,
        fill=GREEN, outline=WHITE,
        width=2, tags="piece"
    )

    # Seat
    canvas.create_rectangle(
        x + CELL * 0.34, y + CELL * 0.42,
        x + CELL * 0.66, y + CELL * 0.65,
        fill="#17212b", outline=WHITE,
        tags="piece"
    )

    # Rider's body
    canvas.create_oval(
        x + CELL * 0.30, y + CELL * 0.18,
        x + CELL * 0.70, y + CELL * 0.50,
        fill="#1565c0", outline=WHITE,
        width=2, tags="piece"
    )

    # Rider's head
    canvas.create_oval(
        x + CELL * 0.36, y + CELL * 0.02,
        x + CELL * 0.64, y + CELL * 0.28,
        fill="#ffcc80", outline=WHITE,
        width=2, tags="piece"
    )

    # Red helmet
    canvas.create_arc(
        x + CELL * 0.34, y,
        x + CELL * 0.66, y + CELL * 0.25,
        start=0, extent=180,
        fill="#e53935", outline=WHITE,
        width=2, tags="piece"
    )

    # Handlebar
    canvas.create_line(
        x + CELL * 0.12, y + CELL * 0.35,
        x + CELL * 0.88, y + CELL * 0.35,
        fill=GOLD, width=5,
        tags="piece"
    )

    # Headlight
    canvas.create_oval(
        x + CELL * 0.40, y + CELL * 0.32,
        x + CELL * 0.60, y + CELL * 0.46,
        fill=GOLD, outline=WHITE,
        tags="piece"
    )


# ==================================================
# DRAW EVERYTHING
# ==================================================

def draw():
    canvas.delete("piece", "message")

    # Coins
    for lane, row in coins:
        x = lane * CELL
        y = row * CELL

        canvas.create_oval(
            x + CELL * 0.22, y + CELL * 0.22,
            x + CELL * 0.78, y + CELL * 0.78,
            fill=GOLD, outline="#ff9100",
            width=3, tags="piece"
        )

        canvas.create_text(
            x + CELL / 2, y + CELL / 2,
            text="$", fill="#5d4037",
            font=("Arial", max(12, CELL // 3), "bold"),
            tags="piece"
        )

    # Shields
    for lane, row in shields:
        x = lane * CELL
        y = row * CELL

        canvas.create_oval(
            x + CELL * 0.18, y + CELL * 0.18,
            x + CELL * 0.82, y + CELL * 0.82,
            fill=BLUE, outline=WHITE,
            width=2, tags="piece"
        )

        canvas.create_text(
            x + CELL / 2, y + CELL / 2,
            text="S", fill=WHITE,
            font=("Arial", max(12, CELL // 3), "bold"),
            tags="piece"
        )

    # Cars
    for lane, row in cars:
        x = lane * CELL
        y = row * CELL

        colour = CAR_COLOURS[lane % len(CAR_COLOURS)]

        canvas.create_rectangle(
            x + CELL * 0.12, y + CELL * 0.04,
            x + CELL * 0.88, y + CELL * 0.96,
            fill=colour, outline=WHITE,
            width=2, tags="piece"
        )

        canvas.create_rectangle(
            x + CELL * 0.24, y + CELL * 0.18,
            x + CELL * 0.76, y + CELL * 0.42,
            fill="#263238", outline="",
            tags="piece"
        )

        canvas.create_oval(
            x + CELL * 0.15, y + CELL * 0.78,
            x + CELL * 0.30, y + CELL * 0.92,
            fill="#ff5252", outline="",
            tags="piece"
        )

        canvas.create_oval(
            x + CELL * 0.70, y + CELL * 0.78,
            x + CELL * 0.85, y + CELL * 0.92,
            fill="#ff5252", outline="",
            tags="piece"
        )

    # Draw the Okada last so it stays visible
    draw_motorcycle()
    update_labels()


def show_message(title, subtitle):
    canvas.create_rectangle(
        10, HEIGHT // 2 - 50,
        WIDTH - 10, HEIGHT // 2 + 50,
        fill="#000000", outline=GOLD,
        width=3, tags="message"
    )

    canvas.create_text(
        WIDTH // 2, HEIGHT // 2 - 17,
        text=title, fill=GOLD,
        font=("Segoe UI", 20, "bold"),
        tags="message"
    )

    canvas.create_text(
        WIDTH // 2, HEIGHT // 2 + 20,
        text=subtitle, fill=WHITE,
        font=("Segoe UI", 10),
        tags="message"
    )


# ==================================================
# GAME CONTROL
# ==================================================

def start_game(event=None):
    global player_lane, cars, coins, shields
    global score, level, lives, shield_count
    global tick, running, paused, loop_id

    if loop_id is not None:
        try:
            root.after_cancel(loop_id)
        except tk.TclError:
            pass

    player_lane = LANES // 2

    cars = []
    coins = []
    shields = []

    score = 0
    level = 1
    lives = START_LIVES
    shield_count = 0
    tick = 0

    running = True
    paused = False
    loop_id = None

    canvas.configure(bg=ROAD)
    draw()
    loop_id = root.after(speed_for(level), game_loop)


def flash_screen():
    canvas.configure(bg=RED)
    root.after(120, lambda: canvas.configure(bg=ROAD))


def lose_life():
    global lives

    lives -= 1
    flash_screen()

    if lives <= 0:
        game_over()
        return False

    return True


def check_hits():
    global cars, coins, shields, score, shield_count

    # Coins
    remaining = []

    for lane, row in coins:
        if lane == player_lane and row == PLAYER_ROW:
            score += 5
        else:
            remaining.append((lane, row))

    coins[:] = remaining

    # Shields
    remaining = []

    for lane, row in shields:
        if lane == player_lane and row == PLAYER_ROW:
            shield_count += 1
        else:
            remaining.append((lane, row))

    shields[:] = remaining

    # Cars
    remaining = []
    crashed = False

    for lane, row in cars:
        if lane == player_lane and row == PLAYER_ROW:
            crashed = True
        else:
            remaining.append((lane, row))

    cars[:] = remaining

    if crashed:
        if shield_count > 0:
            shield_count -= 1
        elif not lose_life():
            return False

    return True


def game_loop():
    global cars, coins, shields
    global score, level, tick, loop_id

    if not running or paused:
        return

    tick += 1

    cars[:] = move_down(cars)
    coins[:] = move_down(coins)
    shields[:] = move_down(shields)

    # Score for cars that leave the road
    score += sum(1 for lane, row in cars if row >= ROWS)

    cars[:] = on_road(cars)
    coins[:] = on_road(coins)
    shields[:] = on_road(shields)

    # Spawn traffic and power-ups
    if tick % SPAWN_EVERY == 0:
        cars.extend(spawn_cars(cars_per_spawn(level)))

        if random.random() < 0.35:
            coins.append((random.randrange(LANES), 0))

        if random.random() < 0.10:
            shields.append((random.randrange(LANES), 0))

    level = level_for(score)

    if not check_hits():
        return

    draw()

    loop_id = root.after(speed_for(level), game_loop)


def on_key(event):
    global player_lane

    if not running or paused:
        return

    key = event.keysym.lower()

    if key in KEYS:
        player_lane = clamp_lane(player_lane + KEYS[key])
        draw()


def toggle_pause(event=None):
    global paused, loop_id

    if not running:
        return

    if not paused:
        paused = True

        if loop_id is not None:
            root.after_cancel(loop_id)
            loop_id = None

        show_message("PAUSED", "Press P to continue")

    else:
        paused = False
        canvas.delete("message")
        loop_id = root.after(speed_for(level), game_loop)


def game_over():
    global running, loop_id, high_score

    running = False

    if loop_id is not None:
        try:
            root.after_cancel(loop_id)
        except tk.TclError:
            pass

    loop_id = None

    new_record = score > high_score

    if new_record:
        high_score = score
        save_high_score(high_score)

    draw()

    title = "NEW HIGH SCORE!" if new_record else "GAME OVER"

    show_message(
        title,
        f"Score: {score}  |  SPACE to play again"
    )


# ==================================================
# BUTTONS
# ==================================================

buttons = tk.Frame(root, bg=BG)
buttons.pack(pady=5)

tk.Button(
    buttons,
    text="START / RESTART",
    command=start_game,
    bg=GOLD,
    fg=BG,
    font=("Segoe UI", 11, "bold"),
    relief="flat",
    padx=15,
    pady=7
).pack(side="left", padx=8)

tk.Button(
    buttons,
    text="PAUSE / RESUME",
    command=toggle_pause,
    bg="#1565c0",
    fg=WHITE,
    font=("Segoe UI", 11, "bold"),
    relief="flat",
    padx=15,
    pady=7
).pack(side="left", padx=8)

# ==================================================
# KEYBOARD
# ==================================================

root.bind("<Key>", on_key)
root.bind("<space>", start_game)
root.bind("p", toggle_pause)
root.bind("P", toggle_pause)

# ==================================================
# START SCREEN
# ==================================================

draw_road()
update_labels()

show_message(
    "OKADA RUSH",
    "Press SPACE or START to play"
)

root.mainloop()
