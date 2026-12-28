import csv
import json
from pathlib import Path

from internet_search import choose_item, draw_screen, pause
from menu import BOLD, CYAN, GREEN, PINK, RESET, YELLOW

CSV_FILE = Path(__file__).with_name("todo_list.csv")

todos = []

# The CRUD functions below work on any list of todos. "items" is either the
# main todos list or one todo's subtasks, and "label" is the word to show
# on screen ("To-Do" or "Subtask").


def load_todos():
    if CSV_FILE.exists():
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            todos.clear()
            for todo in csv.DictReader(file):
                # Files saved before subtasks existed have no subtasks column.
                todo["subtasks"] = json.loads(todo.get("subtasks") or "[]")
                todos.append(todo)


def save_todos():
    # A CSV cell can only hold text, so each subtask list is saved as JSON.
    rows = [{**todo, "subtasks": json.dumps(todo["subtasks"])} for todo in todos]

    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["name", "due_date", "status", "subtasks"]
        )
        writer.writeheader()
        writer.writerows(rows)


def create_todo(items, label):
    todo = {
        "name": input(YELLOW + f"Enter {label.lower()} name: " + RESET),
        "due_date": input(YELLOW + "Enter due date: " + RESET),
        "status": "To do"
    }
    if items is todos:
        todo["subtasks"] = []

    items.append(todo)
    save_todos()

    print(GREEN + f"{label} created successfully!" + RESET)


def read_todos(items, label):
    if not items:
        print(PINK + f"No {label.lower()}s found." + RESET)
        return

    for index, todo in enumerate(items, start=1):
        print(CYAN + BOLD + f"\n{label} #{index}" + RESET)
        print(PINK + "Name: " + RESET + todo["name"])
        print(PINK + "Due date: " + RESET + todo["due_date"])
        print(PINK + "Status: " + RESET + todo["status"])

        if todo.get("subtasks"):
            print(PINK + "Subtasks:" + RESET)
            for subtask in todo["subtasks"]:
                print(f"  - {subtask['name']} ({subtask['due_date']}): {subtask['status']}")


def choose_todo(items, label, action):
    """Show the items and return the one the user picks, or None."""
    read_todos(items, label)
    if not items:
        return None
    return choose_item(items, label.lower(), action)


def update_todo(items, label):
    todo = choose_todo(items, label, "update")
    if todo is None:
        return

    todo["name"] = input(YELLOW + "Enter new name: " + RESET)
    todo["due_date"] = input(YELLOW + "Enter new due date: " + RESET)
    done = input(YELLOW + f"Is this {label.lower()} done? (y/n): " + RESET).strip().lower()
    todo["status"] = "Done" if done == "y" else "To do"
    save_todos()

    print(GREEN + f"{label} updated successfully!" + RESET)


def delete_todo(items, label):
    todo = choose_todo(items, label, "delete")
    if todo is None:
        return

    # Compare with "is" so an identical todo is never deleted by mistake.
    items[:] = [item for item in items if item is not todo]
    save_todos()

    print(GREEN + f"{label} deleted successfully!" + RESET)


def show_todos(title, items, label):
    """Run the menu for the main todos list or for one todo's subtasks."""
    options = [f"Create {label}", f"View {label}s", f"Update {label}", f"Delete {label}"]
    if items is todos:
        options.append("Manage Subtasks")
    options.append("Back")

    while True:
        choice = draw_screen(title, options)

        if choice == "1":
            create_todo(items, label)
        elif choice == "2":
            read_todos(items, label)
        elif choice == "3":
            update_todo(items, label)
        elif choice == "4":
            delete_todo(items, label)
        elif choice == str(len(options)):
            break
        elif choice == "5":
            todo = choose_todo(items, label, "manage")
            if todo is not None:
                show_todos("SUBTASKS: " + todo["name"], todo["subtasks"], "Subtask")
                continue
        else:
            print(PINK + f"Oops! That's not an option. Please pick 1-{len(options)}." + RESET)

        pause()


def todo_list():
    load_todos()
    show_todos("TO-DO LIST", todos, "To-Do")


if __name__ == "__main__":
    todo_list()
