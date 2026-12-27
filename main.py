from file_handler import initialize_file
from expense_manager import add_income, add_expense
from report_manager import (
    view_transactions,
    monthly_summary,
    export_report
)


def menu():

    initialize_file()

    while True:

        print("====== EXPENSE TRACKER CLI ======")
        print("1. Add Income")
        print("2. Add Expense")
        print("3. View Transactions")
        print("4. Monthly Summary")
        print("5. Export Report")
        print("6. Exit")

        choice = input("Enter Choice: ")

        if choice == "1":
            add_income()

        elif choice == "2":
            add_expense()

        elif choice == "3":
            view_transactions()

        elif choice == "4":
            monthly_summary()

        elif choice == "5":
            export_report()

        elif choice == "6":
            print("Thank You!")
            break

        else:
            print("Invalid Choice\n")


if __name__ == "__main__":
    menu()