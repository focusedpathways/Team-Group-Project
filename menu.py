"""
Team Phone - Terminal Phone Menu Interface (Team 1)

A neon retro phone drawn with print() and input().
Uses only Python's standard library.
"""

import os
from datetime import datetime

from internet_search import search_menu

# --- Colors -------------------------------------------------------------
# These are ANSI escape codes. Printing one changes the text color
# in the terminal until RESET is printed.
CYAN = "\033[96m"
PINK = "\033[95m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
BOLD = "\033[1m"
RESET = "\033[0m"

# Number of characters between the left and right borders of the phone.
WIDTH = 30


def clear_screen():
    """Clear the terminal (cls on Windows, clear on Mac/Linux)."""
    os.system("cls" if os.name == "nt" else "clear")


def show_welcome():
    """Show the big TEAM PHONE title and wait for Enter."""
    clear_screen()

    team = [
        "████████ ███████  █████  ███    ███",
        "   ██    ██      ██   ██ ████  ████",
        "   ██    █████   ███████ ██ ████ ██",
        "   ██    ██      ██   ██ ██  ██  ██",
        "   ██    ███████ ██   ██ ██      ██",
    ]
    phone = [
        "██████  ██   ██  ██████  ███    ██ ███████",
        "██   ██ ██   ██ ██    ██ ████   ██ ██     ",
        "██████  ███████ ██    ██ ██ ██  ██ █████  ",
        "██      ██   ██ ██    ██ ██  ██ ██ ██     ",
        "██      ██   ██  ██████  ██   ████ ███████",
    ]

    print()
    for line in team:
        print("  " + CYAN + BOLD + line + RESET)
    print()
    for line in phone:
        print("  " + PINK + BOLD + line + RESET)
    print()
    input("  " + YELLOW + "Press Enter to turn on your phone..." + RESET)


def phone_line(text, color=""):
    """
    Return one line of the phone, with borders on both sides.

    The trick for a straight right border: pad the plain text to WIDTH
    first, and only THEN add the color codes. Color codes are invisible
    on screen, so they must not be counted when padding.
    """
    padded = text.ljust(WIDTH)[:WIDTH]
    return CYAN + "│" + RESET + color + padded + RESET + CYAN + "│" + RESET


def show_menu():
    """Draw the phone, ask for an option and return it as a string."""
    clear_screen()

    # Status bar: time on the left, battery on the right.
    # The gap in the middle is calculated so the line is exactly WIDTH long.
    time_text = " " + datetime.now().strftime("%H:%M")
    battery_text = "[####] 100% "
    gap = WIDTH - len(time_text) - len(battery_text)
    status_bar = time_text + " " * gap + battery_text

    top = CYAN + "╭" + "─" * WIDTH + "╮" + RESET
    divider = CYAN + "├" + "─" * WIDTH + "┤" + RESET
    bottom = CYAN + "╰" + "─" * WIDTH + "╯" + RESET

    print()
    print(top)
    print(phone_line(status_bar, YELLOW))
    print(divider)
    print(phone_line("TEAM PHONE".center(WIDTH), PINK + BOLD))
    print(phone_line(""))
    print(phone_line("  1. Contacts", CYAN))
    print(phone_line("  2. Internet", PINK))
    print(phone_line("  3. Tasks", YELLOW))
    print(phone_line("  4. Power off", GREEN))
    print(phone_line(""))
    print(phone_line("( O )".center(WIDTH), CYAN))
    print(bottom)
    print()

    choice = input(YELLOW + "Choose an option (1-4): " + RESET)
    return choice.strip()


if __name__ == "__main__":
    options = {
        "1": "Contacts",
        "2": "Internet",
        "3": "Tasks",
        "4": "Power off",
    }

    show_welcome()

    while True:
        choice = show_menu()
        if choice == "2":
            search_menu()
        elif choice == "4":
            print(GREEN + "Powering off. Goodbye!" + RESET)
            break
        elif choice in options:
            # Contacts and Tasks are being built by other teams.
            print("You chose: " + choice + ". " + options[choice])
            input(YELLOW + "Press Enter to go back..." + RESET)
        else:
            print(PINK + "Oops! That's not an option. Please pick 1, 2, 3 or 4." + RESET)
            input(YELLOW + "Press Enter to try again..." + RESET)
