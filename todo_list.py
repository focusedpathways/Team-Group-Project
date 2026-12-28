import csv
from pathlib import Path

from internet_search import pause
from menu import (
    BOLD, CYAN, GREEN, PINK, RESET, WIDTH, YELLOW, clear_screen, phone_line
)

CSV_FILE = Path(__file__).with_name("todo_list.csv")

todos = []


def load_todos():
    if CSV_FILE.exists():
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            todos.clear()
            todos.extend(reader)


def save_todos():
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["name", "due_date", "status"]
        )
        writer.writeheader()
        writer.writerows(todos)


def create_todo():
    name = input(YELLOW + "Enter todo name: " + RESET)
    due_date = input(YELLOW + "Enter due date: " + RESET)

    todo = {
        "name": name,
        "due_date": due_date,
        "status": "To do"
    }

    todos.append(todo)
    save_todos()

    print(GREEN + "To-Do created successfully!" + RESET)


def read_todos():
    if not todos:
        print(PINK + "No todos found." + RESET)
        return

    for index, todo in enumerate(todos, start=1):
        print(CYAN + BOLD + f"\nTo-Do #{index}" + RESET)
        print(PINK + "Name: " + RESET + todo["name"])
        print(PINK + "Due date: " + RESET + todo["due_date"])
        print(PINK + "Status: " + RESET + todo["status"])


def choose_todo(action):
    """Show the todos and return the one the user picks, or None."""
    read_todos()
    if not todos:
        return None

    try:
        choice = int(input(YELLOW + f"Enter todo number to {action}: " + RESET))
    except ValueError:
        print(PINK + "Please enter a valid number." + RESET)
        return None

    if 1 <= choice <= len(todos):
        return todos[choice - 1]

    print(PINK + "Invalid todo number." + RESET)
    return None


def update_todo():
    todo = choose_todo("update")
    if todo is None:
        return

    todo["name"] = input(YELLOW + "Enter new name: " + RESET)
    todo["due_date"] = input(YELLOW + "Enter new due date: " + RESET)
    done = input(YELLOW + "Is this todo done? (y/n): " + RESET).strip().lower()
    todo["status"] = "Done" if done == "y" else "To do"
    save_todos()

    print(GREEN + "To-Do updated successfully!" + RESET)


def delete_todo():
    todo = choose_todo("delete")
    if todo is None:
        return

    # Compare with "is" so an identical todo is never deleted by mistake.
    todos[:] = [item for item in todos if item is not todo]
    save_todos()

    print(GREEN + "To-Do deleted successfully!" + RESET)


def show_todo_menu():
    """Draw the to-do screen in the phone frame and return the user's choice."""
    clear_screen()
    top = CYAN + "╭" + "─" * WIDTH + "╮" + RESET
    divider = CYAN + "├" + "─" * WIDTH + "┤" + RESET
    bottom = CYAN + "╰" + "─" * WIDTH + "╯" + RESET

    print()
    print(top)
    print(phone_line("TO-DO LIST".center(WIDTH), PINK + BOLD))
    print(divider)
    print(phone_line(""))
    print(phone_line("  1. Create To-Do", CYAN))
    print(phone_line("  2. View To-Dos", PINK))
    print(phone_line("  3. Update To-Do", YELLOW))
    print(phone_line("  4. Delete To-Do", GREEN))
    print(phone_line("  5. Back", CYAN))
    print(phone_line(""))
    print(bottom)
    print()
    return input(YELLOW + "Choose an option (1-5): " + RESET).strip()


def todo_list():
    load_todos()

    while True:
        choice = show_todo_menu()

        if choice == "1":
            create_todo()
        elif choice == "2":
            read_todos()
        elif choice == "3":
            update_todo()
        elif choice == "4":
            delete_todo()
        elif choice == "5":
            break
        else:
            print(PINK + "Oops! That's not an option. Please pick 1-5." + RESET)

        pause()


if __name__ == "__main__":
    todo_list()
