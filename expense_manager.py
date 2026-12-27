from file_handler import write_transaction


def add_income():
    date = input("Enter Date (YYYY-MM-DD): ")
    category = input("Enter Category: ")
    amount = float(input("Enter Amount: "))

    write_transaction([date, "Income", category, amount])

    print("Income Added Successfully!\n")


def add_expense():
    date = input("Enter Date (YYYY-MM-DD): ")
    category = input("Enter Category: ")
    amount = float(input("Enter Amount: "))

    write_transaction([date, "Expense", category, amount])

    print("Expense Added Successfully!\n")