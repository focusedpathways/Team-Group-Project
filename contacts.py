import csv
from pathlib import Path

CSV_FILE = Path(__file__).with_name("contacts.csv")

contacts = []

def load_contacts():
    if CSV_FILE.exists():
        with open(CSV_FILE, "r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            contacts.clear()
            contacts.extend(reader)

def save_contacts():
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["name", "phone", "email"]
        )
        writer.writeheader()
        writer.writerows(contacts)


def create_contact():
    name = input("Enter contact name: ")
    phone = input("Enter phone number: ")
    email = input("Enter email address: ")

    contact = {
        "name": name,
        "phone": phone,
        "email": email
    }

    contacts.append(contact)
    save_contacts()

    print("Contact created successfully!")


def read_contacts():
    if not contacts:
        print("No contacts found.")
        return

    for index, contact in enumerate(contacts, start=1):
        print(f"\nContact #{index}")
        print(f"Name: {contact['name']}")
        print(f"Phone: {contact['phone']}")
        print(f"Email: {contact['email']}")

def update_contact():
    if not contacts:
        print("No contacts found.")
        return

    read_contacts()

    try:
        choice = int(input("Enter contact number to update: "))

        if 1 <= choice <= len(contacts):
            contact = contacts[choice - 1]

            contact["name"] = input("Enter new name: ")
            contact["phone"] = input("Enter new phone number: ")
            contact["email"] = input("Enter new email address: ")
            save_contacts()

            print("Contact updated successfully!")
        else:
            print("Invalid contact number.")

    except ValueError:
        print("Please enter a valid number.")

def delete_contact():
    if not contacts:
        print("No contacts found.")
        return

    read_contacts()

    try:
        choice = int(input("Enter contact number to delete: "))

        if 1 <= choice <= len(contacts):
            contacts.pop(choice - 1)
            save_contacts()
            print("Contact deleted successfully!")
        else:
            print("Invalid contact number.")

    except ValueError:
        print("Please enter a valid number.")

def contacts_menu():
    load_contacts()

    while True:
        print("\n===== CONTACTS MENU =====")
        print("1. Create Contact")
        print("2. View Contacts")
        print("3. Update Contact")
        print("4. Delete Contact")
        print("5. Return to Main Menu")

        choice = input("Select an option: ")

        if choice == "1":
            create_contact()
        elif choice == "2":
            read_contacts()
        elif choice == "3":
            update_contact()
        elif choice == "4":
            delete_contact()
        elif choice == "5":
            print("Returning to main menu...")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    contacts_menu()