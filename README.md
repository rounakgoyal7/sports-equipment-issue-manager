# Sports Equipment Issue Manager

### Issue, Return and Fine System for Campus Sports

## 1. Project Overview

The Sports Equipment Issue Manager is a Python-based application designed to manage sports equipment in a campus sports room. It helps staff maintain equipment records, issue items to students, track returns, calculate fines for late returns, and monitor equipment availability.

The system uses CSV files to store equipment, student, and transaction records.

## 2. Features

- **Equipment Management:** Add, view, and update sports equipment records.
- **Issue Management:** Issue equipment to registered students and check stock availability.
- **Return Management:** Record equipment returns and update available stock.
- **Fine Calculation:** Automatically calculate fines for late returns.
- **Student Reliability Score:** Update student scores based on their return behaviour and equipment condition.
- **Borrowing Limit:** Set borrowing limits according to student reliability scores.
- **ID Card Management:** Keep the student's ID card as a mortgage during equipment issuance.
- **Usage Analysis:** Identify frequently borrowed items and overdue transactions.
- **Maintenance Tracking:** Flag equipment that requires maintenance.
- **Restock Suggestions:** Identify equipment with low availability.
- **Summary Report:** Generate a report containing equipment statistics, fines, overdue loans, and maintenance information.

## 3. Technologies Used

- Python
- CSV (Comma-Separated Values)
- Python Standard Libraries:
  - csv
  - datetime
  - pathlib
  - dataclasses
  - math

## 4. Project Files

| File | Description |
|---|---|
| `sports_equipment_manager.py` | Main Python application |
| `equipment.csv` | Stores sports equipment records |
| `students.csv` | Stores student information and reliability scores |
| `transactions.csv` | Stores equipment issue and return records |
| `report.txt` | Generated summary report |

## 5. How to Run the Project

**Requirements:** Python 3 installed on your computer.

1. Download or clone this repository.
2. Keep all three CSV files in the same folder as the Python file.
3. Open the project folder in a terminal.
4. Run the following command:

```bash
python sports_equipment_manager.py
```

5. Select an option from the displayed menu to use the system.

## 6. Main Menu

The application provides the following options:

1. View Equipment
2. Add Equipment
3. Update Equipment
4. Issue Equipment
5. Return Equipment
6. Usage Analysis
7. Generate Summary Report
8. Exit

## 7. Data Storage

The project uses three CSV files to maintain records:

- Equipment records contain item IDs, names, stock, availability, and maintenance-related information.
- Student records contain student IDs, names, reliability scores, and currently held items.
- Transaction records maintain issue dates, return dates, fines, equipment condition, and ID card status.

## 8. Team Members

1. Rounak Goyal – Team Leader
2. Shubh Singh
3. Ayushi
4. Malay Krishna Yadav

## 9. Project Information

**Course:** Computational Thinking and Programming

**Course Code:** 2026CSAE100

**University:** Bennett University

**Academic Year:** 2026–27

---

This project was developed as part of the Python Project coursework to demonstrate programming concepts, file handling, data management, conditional logic, functions, and practical problem-solving using Python.
