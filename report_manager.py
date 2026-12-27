from file_handler import read_transactions
import csv


def view_transactions():

    transactions = read_transactions()

    print("\n----- Transactions -----")

    print(f"{'Date':<15}{'Type':<12}{'Category':<15}{'Amount'}")

    for t in transactions:
        print(
            f"{t['Date']:<15}"
            f"{t['Type']:<12}"
            f"{t['Category']:<15}"
            f"{t['Amount']}"
        )

    print()


def monthly_summary():

    month = input("Enter Month (YYYY-MM): ")

    income = 0
    expense = 0

    transactions = read_transactions()

    for t in transactions:

        if t["Date"].startswith(month):

            amount = float(t["Amount"])

            if t["Type"] == "Income":
                income += amount
            else:
                expense += amount

    print("\n----- Monthly Summary -----")
    print("Income :", income)
    print("Expense:", expense)
    print("Balance:", income - expense)
    print()


def export_report():

    transactions = read_transactions()

    with open("expense_report.csv", "w", newline="") as file:

        writer = csv.writer(file)

        writer.writerow(["Date", "Type", "Category", "Amount"])

        for t in transactions:
            writer.writerow([
                t["Date"],
                t["Type"],
                t["Category"],
                t["Amount"]
            ])

    print("Report Exported Successfully!")