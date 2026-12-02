"""
Sports Equipment Issue Manager
Milestone 2 - Computational Thinking and Programming (2026CSAE100)

Run: python sports_equipment_manager.py
Keep equipment.csv, students.csv and transactions.csv in the same folder.
"""

import csv
import math
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
EQUIPMENT_FILE = BASE_DIR / "equipment.csv"
STUDENTS_FILE = BASE_DIR / "students.csv"
TRANSACTIONS_FILE = BASE_DIR / "transactions.csv"
REPORT_FILE = BASE_DIR / "report.txt"

TIME_FORMAT = "%Y-%m-%d %H:%M"
GRACE_MINUTES = 15
FINE_PER_HOUR = 10
MAINTENANCE_ISSUE_THRESHOLD = 10
MAINTENANCE_DAMAGE_THRESHOLD = 2
RESTOCK_THRESHOLD = 1

EQUIPMENT_FIELDS = [
    "item_id", "name", "total_stock", "available", "loan_hours",
    "times_issued", "damage_count"
]
STUDENT_FIELDS = ["student_id", "name", "score", "items_held"]
TRANSACTION_FIELDS = [
    "txn_id", "student_id", "item_id", "issue_time", "return_time",
    "fine", "condition", "id_card_kept"
]


@dataclass
class Equipment:
    item_id: str
    name: str
    total_stock: int
    available: int
    loan_hours: int
    times_issued: int
    damage_count: int


@dataclass
class Student:
    student_id: str
    name: str
    score: int
    items_held: int


@dataclass
class Transaction:
    txn_id: str
    student_id: str
    item_id: str
    issue_time: str
    return_time: str = ""
    fine: str = ""
    condition: str = ""
    id_card_kept: str = "Yes"


def read_csv(path, required_fields):
    """Load CSV rows as dictionaries; missing files produce an empty list."""
    if not path.exists():
        return []
    with path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or not set(required_fields).issubset(reader.fieldnames):
            raise ValueError(f"{path.name} has an incorrect or incomplete header.")
        return list(reader)


def write_csv(path, rows, fields):
    """Save dictionaries to CSV using a fixed column order."""
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def load_data():
    equipment = read_csv(EQUIPMENT_FILE, EQUIPMENT_FIELDS)
    students = read_csv(STUDENTS_FILE, STUDENT_FIELDS)
    transactions = read_csv(TRANSACTIONS_FILE, TRANSACTION_FIELDS)
    return equipment, students, transactions


def save_data(equipment, students, transactions):
    write_csv(EQUIPMENT_FILE, equipment, EQUIPMENT_FIELDS)
    write_csv(STUDENTS_FILE, students, STUDENT_FIELDS)
    write_csv(TRANSACTIONS_FILE, transactions, TRANSACTION_FIELDS)


def find_record(records, key, value):
    """Return the first matching dictionary or None."""
    for record in records:
        if record.get(key) == value:
            return record
    return None


def parse_time(value):
    return datetime.strptime(value.strip(), TIME_FORMAT)


def allowed_item_limit(score):
    """Rule-based borrowing limit based on reliability score."""
    if score >= 70:
        return 3
    if score >= 40:
        return 2
    return 1


def calculate_fine(issue_time, return_time, loan_hours):
    """Return Rs. 0 inside grace period, otherwise Rs. 10 per started overdue hour."""
    if return_time < issue_time:
        raise ValueError("Return time cannot be earlier than issue time.")
    minutes_used = (return_time - issue_time).total_seconds() / 60
    overdue_minutes = minutes_used - loan_hours * 60
    if overdue_minutes <= GRACE_MINUTES:
        return 0
    return math.ceil(overdue_minutes / 60) * FINE_PER_HOUR


def next_transaction_id(transactions):
    numbers = []
    for transaction in transactions:
        txn_id = transaction.get("txn_id", "")
        if txn_id.startswith("T") and txn_id[1:].isdigit():
            numbers.append(int(txn_id[1:]))
    return "T" + str(max(numbers, default=0) + 1).zfill(3)


def issue_item(equipment, students, transactions, student_id, item_id,
               issue_time, id_card_kept):
    student = find_record(students, "student_id", student_id)
    item = find_record(equipment, "item_id", item_id)
    if student is None:
        return False, "Student ID not found."
    if item is None:
        return False, "Equipment ID not found."
    if not id_card_kept:
        return False, "Issue refused: student ID card must be kept as mortgage."
    if int(item["available"]) <= 0:
        return False, "Item is currently unavailable."

    held = sum(
        1 for txn in transactions
        if txn["student_id"] == student_id and txn["return_time"] == ""
    )
    limit = allowed_item_limit(int(student["score"]))
    if held >= limit:
        return False, f"Issue limit reached. Current score permits {limit} item(s)."

    item["available"] = str(int(item["available"]) - 1)
    item["times_issued"] = str(int(item["times_issued"]) + 1)
    student["items_held"] = str(held + 1)

    txn = {
        "txn_id": next_transaction_id(transactions),
        "student_id": student_id,
        "item_id": item_id,
        "issue_time": issue_time.strftime(TIME_FORMAT),
        "return_time": "",
        "fine": "",
        "condition": "",
        "id_card_kept": "Yes"
    }
    transactions.append(txn)
    due = issue_time + timedelta(hours=int(item["loan_hours"]))
    return True, f'{item["name"]} issued to {student["name"]}. Due by {due.strftime(TIME_FORMAT)}.'


def return_item(equipment, students, transactions, student_id, item_id,
                return_time, condition):
    if condition not in ("good", "damaged"):
        return False, "Condition must be 'good' or 'damaged'.", 0

    student = find_record(students, "student_id", student_id)
    item = find_record(equipment, "item_id", item_id)
    if student is None or item is None:
        return False, "Student ID or equipment ID not found.", 0

    open_txn = next((
        txn for txn in transactions
        if txn["student_id"] == student_id
        and txn["item_id"] == item_id
        and txn["return_time"] == ""
    ), None)
    if open_txn is None:
        return False, "No active issue record found for this student and item.", 0

    issue_time = parse_time(open_txn["issue_time"])
    try:
        fine = calculate_fine(issue_time, return_time, int(item["loan_hours"]))
    except ValueError as error:
        return False, str(error), 0

    open_txn["return_time"] = return_time.strftime(TIME_FORMAT)
    open_txn["fine"] = str(fine)
    open_txn["condition"] = condition
    item["available"] = str(int(item["available"]) + 1)
    student["items_held"] = str(max(0, int(student["items_held"]) - 1))

    if fine > 0:
        student["score"] = str(max(0, int(student["score"]) - 5))
    else:
        student["score"] = str(min(100, int(student["score"]) + 2))
    if condition == "damaged":
        item["damage_count"] = str(int(item["damage_count"]) + 1)
        student["score"] = str(max(0, int(student["score"]) - 10))

    return True, f'{item["name"]} returned. Fine: Rs. {fine}. Please return the student ID card.', fine


def add_equipment(equipment, item_id, name, stock, loan_hours):
    if not item_id or not name:
        return False, "Item ID and name cannot be empty."
    if find_record(equipment, "item_id", item_id):
        return False, "This item ID already exists."
    if stock <= 0 or loan_hours <= 0:
        return False, "Stock and loan hours must be positive."
    equipment.append({
        "item_id": item_id, "name": name, "total_stock": str(stock),
        "available": str(stock), "loan_hours": str(loan_hours),
        "times_issued": "0", "damage_count": "0"
    })
    return True, "Equipment added successfully."


def update_equipment(equipment, item_id, new_name, new_total, new_loan_hours):
    item = find_record(equipment, "item_id", item_id)
    if item is None:
        return False, "Equipment ID not found."
    old_total = int(item["total_stock"])
    old_available = int(item["available"])
    already_issued = old_total - old_available
    if new_total < already_issued or new_total <= 0 or new_loan_hours <= 0:
        return False, "New stock must cover all currently issued units; values must be positive."
    item["name"] = new_name.strip() or item["name"]
    item["total_stock"] = str(new_total)
    item["available"] = str(new_total - already_issued)
    item["loan_hours"] = str(new_loan_hours)
    return True, "Equipment updated successfully."


def usage_analysis(equipment, students, transactions, now=None):
    """Summarize demand, open overdue loans, restock and maintenance needs."""
    now = now or datetime.now()
    ranking = sorted(
        equipment, key=lambda row: int(row["times_issued"]), reverse=True
    )
    overdue = []
    for txn in transactions:
        if txn["return_time"] == "":
            item = find_record(equipment, "item_id", txn["item_id"])
            if item:
                due = parse_time(txn["issue_time"]) + timedelta(hours=int(item["loan_hours"]))
                if (now - due).total_seconds() / 60 > GRACE_MINUTES:
                    overdue.append((txn, due))
    restock = [item for item in equipment if int(item["available"]) <= RESTOCK_THRESHOLD]
    maintenance = [
        item for item in equipment
        if int(item["damage_count"]) >= MAINTENANCE_DAMAGE_THRESHOLD
        or int(item["times_issued"]) >= MAINTENANCE_ISSUE_THRESHOLD
    ]
    return {
        "ranking": ranking, "overdue": overdue,
        "restock": restock, "maintenance": maintenance,
        "total_equipment_units": sum(int(x["total_stock"]) for x in equipment),
        "available_units": sum(int(x["available"]) for x in equipment),
        "total_transactions": len(transactions),
        "total_fines": sum(int(t["fine"] or 0) for t in transactions)
    }


def create_report(equipment, students, transactions, report_path=REPORT_FILE):
    analysis = usage_analysis(equipment, students, transactions)
    lines = [
        "SPORTS EQUIPMENT ISSUE MANAGER - SUMMARY REPORT",
        "=" * 52,
        f"Generated: {datetime.now().strftime(TIME_FORMAT)}",
        f"Equipment units (total): {analysis['total_equipment_units']}",
        f"Equipment units (available): {analysis['available_units']}",
        f"Recorded transactions: {analysis['total_transactions']}",
        f"Total fines recorded: Rs. {analysis['total_fines']}",
        "",
        "BORROWING FREQUENCY"
    ]
    for item in analysis["ranking"]:
        count = int(item["times_issued"])
        lines.append(f"{item['name']:<22} {count:>3} {'#' * count}")
    lines += ["", "OVERDUE ACTIVE LOANS"]
    if analysis["overdue"]:
        for txn, due in analysis["overdue"]:
            lines.append(f"{txn['txn_id']} | {txn['student_id']} | {txn['item_id']} | due {due}")
    else:
        lines.append("No overdue active loans at report time.")
    lines += ["", "RESTOCK SUGGESTIONS"]
    lines.extend([f"{x['name']} (available: {x['available']})" for x in analysis["restock"]] or ["No immediate restock flag."])
    lines += ["", "MAINTENANCE FLAGS"]
    lines.extend([f"{x['name']} (issued: {x['times_issued']}, damaged: {x['damage_count']})" for x in analysis["maintenance"]] or ["No maintenance flag."])
    report_path.write_text("\n".join(lines), encoding="utf-8")
    return "\n".join(lines)


def show_equipment(equipment):
    print("\n{:<6}{:<22}{:>7}{:>11}{:>8}".format("ID", "Equipment", "Total", "Available", "Hours"))
    print("-" * 54)
    for item in equipment:
        print("{:<6}{:<22}{:>7}{:>11}{:>8}".format(
            item["item_id"], item["name"], item["total_stock"],
            item["available"], item["loan_hours"]))


def read_positive_int(prompt):
    while True:
        try:
            value = int(input(prompt).strip())
            if value > 0:
                return value
            print("Enter a positive whole number.")
        except ValueError:
            print("Invalid input. Enter a whole number.")


def read_datetime(prompt):
    while True:
        raw = input(prompt).strip()
        if not raw:
            return datetime.now().replace(second=0, microsecond=0)
        try:
            return parse_time(raw)
        except ValueError:
            print(f"Invalid date/time. Use {TIME_FORMAT}.")


def menu_issue(equipment, students, transactions):
    sid = input("Student ID: ").strip().upper()
    iid = input("Equipment ID: ").strip().upper()
    mortgage = input("Has the ID card been kept as mortgage? (y/n): ").strip().lower() == "y"
    issue_time = read_datetime(f"Issue time ({TIME_FORMAT}, Enter = now): ")
    ok, message = issue_item(equipment, students, transactions, sid, iid, issue_time, mortgage)
    print(message)
    if ok:
        save_data(equipment, students, transactions)


def menu_return(equipment, students, transactions):
    sid = input("Student ID: ").strip().upper()
    iid = input("Equipment ID: ").strip().upper()
    return_time = read_datetime(f"Return time ({TIME_FORMAT}, Enter = now): ")
    condition = input("Condition (good/damaged): ").strip().lower()
    ok, message, _ = return_item(equipment, students, transactions, sid, iid, return_time, condition)
    print(message)
    if ok:
        save_data(equipment, students, transactions)


def main():
    print("=== Sports Equipment Issue Manager ===")
    try:
        equipment, students, transactions = load_data()
    except (OSError, ValueError, csv.Error) as error:
        print("Unable to load project data:", error)
        return
    if not equipment or not students:
        print("Equipment or student data is empty. Check the CSV files.")
        return

    while True:
        print("""
1. View equipment
2. Add equipment
3. Update equipment
4. Issue equipment
5. Return equipment
6. Usage analysis
7. Generate summary report
8. Exit""")
        choice = input("Choose an option (1-8): ").strip()
        try:
            if choice == "1":
                show_equipment(equipment)
            elif choice == "2":
                iid = input("New item ID: ").strip().upper()
                name = input("Equipment name: ").strip()
                stock = read_positive_int("Total stock: ")
                hours = read_positive_int("Loan hours: ")
                ok, msg = add_equipment(equipment, iid, name, stock, hours)
                print(msg)
                if ok: save_data(equipment, students, transactions)
            elif choice == "3":
                iid = input("Equipment ID to update: ").strip().upper()
                name = input("New name (Enter to keep current): ")
                stock = read_positive_int("New total stock: ")
                hours = read_positive_int("New loan hours: ")
                ok, msg = update_equipment(equipment, iid, name, stock, hours)
                print(msg)
                if ok: save_data(equipment, students, transactions)
            elif choice == "4":
                menu_issue(equipment, students, transactions)
            elif choice == "5":
                menu_return(equipment, students, transactions)
            elif choice == "6":
                a = usage_analysis(equipment, students, transactions)
                print("\nMost borrowed items:")
                for item in a["ranking"]:
                    print(f"- {item['name']}: {item['times_issued']} issue(s)")
                print("Overdue active loans:", len(a["overdue"]))
                print("Restock flags:", ", ".join(x["name"] for x in a["restock"]) or "None")
                print("Maintenance flags:", ", ".join(x["name"] for x in a["maintenance"]) or "None")
                print("Recorded fines: Rs.", a["total_fines"])
            elif choice == "7":
                print(create_report(equipment, students, transactions))
                print(f"\nReport saved to {REPORT_FILE.name}.")
            elif choice == "8":
                print("Goodbye!")
                break
            else:
                print("Invalid choice. Enter a number from 1 to 8.")
        except (OSError, ValueError, KeyError) as error:
            print("Operation could not be completed:", error)


if __name__ == "__main__":
    main()
