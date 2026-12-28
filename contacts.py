
import csv
from pathlib import Path

# --- Colors ---
CYAN = "\033[96m"
PINK = "\033[95m"
YELLOW = "\033[93m"
GREEN = "\033[92m"
BOLD = "\033[1m"
RESET = "\033[0m"

# --- CSV Storage ---
CSV_FILE = Path(__file__).with_name("contacts.csv")

contacts = []


# Load saved contacts from CSV
def load_contacts():
    if CSV_FILE.exists():
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            contacts.clear()
            contacts.extend(reader)


# Save contacts to CSV
def save_contacts():
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["name", "phone", "email"]
        )
        writer.writeheader()
        writer.writerows(contacts)


# Create a new contact
def create_contact():
    print(CYAN + BOLD + "\n--- CREATE CONTACT ---" + RESET)

    name = input(YELLOW + "Enter name: " + RESET)
    phone = input(YELLOW + "Enter phone: " + RESET)
    email = input(YELLOW + "Enter email: " + RESET)

    contact = {
        "name": name,
        "phone": phone,
        "email": email
    }

    contacts.append(contact)
    save_contacts()

    print(GREEN + "Contact created successfully!" + RESET)


# Display all contacts
def read_contacts():
    print(CYAN + BOLD + "\n--- SAVED CONTACTS ---" + RESET)

    if not contacts:
        print(PINK + "No contacts found." + RESET)
        return

    for index, contact in enumerate(contacts, start=1):
        print(CYAN + f"\nContact {index}" + RESET)
        print(f"Name: {contact['name']}")
        print(f"Phone: {contact['phone']}")
        print(f"Email: {contact['email']}")


# Update an existing contact
def update_contact():
    print(CYAN + BOLD + "\n--- UPDATE CONTACT ---" + RESET)

    if not contacts:
        print(PINK + "No contacts found." + RESET)
        return

    read_contacts()

    try:
        choice = int(input(
            YELLOW + "Select contact number: " + RESET
        ))

        if 1 <= choice <= len(contacts):
            contact = contacts[choice - 1]

            contact["name"] = input(
                YELLOW + "Enter new name: " + RESET
            )
            contact["phone"] = input(
                YELLOW + "Enter new phone: " + RESET
            )
            contact["email"] = input(
                YELLOW + "Enter new email: " + RESET
            )

            save_contacts()

            print(GREEN + "Contact updated successfully!" + RESET)

        else:
            print(PINK + "Invalid contact number." + RESET)

    except ValueError:
        print(PINK + "Please enter a valid number." + RESET)


# Delete an existing contact
def delete_contact():
    print(CYAN + BOLD + "\n--- DELETE CONTACT ---" + RESET)

    if not contacts:
        print(PINK + "No contacts found." + RESET)
        return

    read_contacts()

    try:
        choice = int(input(
            YELLOW + "Select contact number: " + RESET
        ))

        if 1 <= choice <= len(contacts):
            contacts.pop(choice - 1)
            save_contacts()

            print(GREEN + "Contact deleted successfully!" + RESET)

        else:
            print(PINK + "Invalid contact number." + RESET)

    except ValueError:
        print(PINK + "Please enter a valid number." + RESET)


# --- Contacts Controller ---
def contacts_menu():
    load_contacts()

    while True:
        print(CYAN + "\n╭──────────────────────────────╮" + RESET)
        print(CYAN + "│" + PINK + BOLD + "        CONTACTS MENU         " + RESET + CYAN + "│" + RESET)
        print(CYAN + "├──────────────────────────────┤" + RESET)
        print(CYAN + "│  1. Create Contact           │" + RESET)
        print(CYAN + "│" + PINK + "  2. View Contacts            " + RESET + CYAN + "│" + RESET)
        print(CYAN + "│" + YELLOW + "  3. Update Contact           " + RESET + CYAN + "│" + RESET)
        print(CYAN + "│" + GREEN + "  4. Delete Contact           " + RESET + CYAN + "│" + RESET)
        print(CYAN + "│  5. Return to Main Menu      │" + RESET)
        print(CYAN + "╰──────────────────────────────╯" + RESET)

        choice = input(
            YELLOW + "Choose an option (1-5): " + RESET
        ).strip()

        if choice == "1":
            create_contact()

        elif choice == "2":
            read_contacts()

        elif choice == "3":
            update_contact()

        elif choice == "4":
            delete_contact()

        elif choice == "5":
            break

        else:
            print(PINK + "Invalid option. Please try again." + RESET)


if __name__ == "__main__":
    contacts_menu()
