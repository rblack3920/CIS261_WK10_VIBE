#Reginald Black
#CIS261
#VIBE Coding

import csv
import math
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path


DATA_FILE = Path("student_grades.txt")
FILE_FIELDS = [
    "name",
    "student_id",
    "test_1",
    "test_2",
    "test_3",
    "average_score",
    "letter_grade",
]


def calculate_average(scores):
    return sum(scores) / len(scores)


def calculate_grade(average):
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


@dataclass
class Student:
    name: str
    student_id: str
    test_scores: list[float]
    average: float = field(init=False)
    grade: str = field(init=False)

    def __post_init__(self):
        if len(self.test_scores) != 3:
            raise ValueError("A student must have exactly three test scores.")
        self.test_scores = [float(score) for score in self.test_scores]
        if any(not 0 <= score <= 100 for score in self.test_scores):
            raise ValueError("Test scores must be between 0 and 100.")
        self.average = calculate_average(self.test_scores)
        self.grade = calculate_grade(self.average)


def get_test_score(test_number):
    while True:
        try:
            score = float(input(f"Enter score for Test {test_number} (0-100): "))
            if 0 <= score <= 100:
                return score
            print("Scores must be between 0 and 100.")
        except ValueError:
            print("Enter a valid number.")


def add_student(records):
    name = input("Enter student name: ").strip()
    if not name:
        print("Student name cannot be blank.")
        return

    student_id = input("Enter student ID: ").strip()
    if not student_id:
        print("Student ID cannot be blank.")
        return
    if any(record.student_id == student_id for record in records):
        print("A record for that student ID already exists.")
        return

    scores = [get_test_score(test_number) for test_number in range(1, 4)]
    records.append(Student(name, student_id, scores))
    print(f"Record added for {name}.")


def display_records(records):
    if not records:
        print("No student records found.")
        return

    headers = [
        "Student ID",
        "Student Name",
        "Test 1",
        "Test 2",
        "Test 3",
        "Average",
        "Grade",
    ]
    rows = []
    for student in sorted(
        records, key=lambda item: (item.name.casefold(), item.student_id)
    ):
        rows.append([
            student.student_id,
            student.name,
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        ])

    widths = [
        max(len(header), *(len(row[index]) for row in rows))
        for index, header in enumerate(headers)
    ]
    header_line = "| " + " | ".join(
        f"{header:<{widths[index]}}" for index, header in enumerate(headers)
    ) + " |"
    row_format = "| " + " | ".join(
        f"{{:<{width}}}" for width in widths
    ) + " |"
    border = "+-" + "-+-".join("-" * width for width in widths) + "-+"

    print(border)
    print(header_line)
    print(border)
    for row in rows:
        print(row_format.format(*row))
    print(border)


def show_class_statistics(records):
    if not records:
        print("No student records available for class statistics.")
        return

    highest = max(student.average for student in records)
    lowest = min(student.average for student in records)
    class_average = calculate_average(
        [student.average for student in records]
    )
    highest_names = ", ".join(
        student.name for student in records if student.average == highest
    )
    lowest_names = ", ".join(
        student.name for student in records if student.average == lowest
    )

    print(f"Highest average: {highest:.2f} ({highest_names})")
    print(f"Lowest average: {lowest:.2f} ({lowest_names})")
    print(f"Class average: {class_average:.2f}")


def search_student(records):
    search_name = input("Enter student name to search: ").strip().casefold()
    matches = [
        student for student in records
        if student.name.casefold() == search_name
    ]
    if not matches:
        print("Student not found.")
        return
    display_records(matches)


def save_records(records, file_path=DATA_FILE):
    with file_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=FILE_FIELDS, delimiter="|", lineterminator="\n"
        )
        for student in records:
            writer.writerow({
                "name": student.name,
                "student_id": student.student_id,
                "test_1": f"{student.test_scores[0]:.2f}",
                "test_2": f"{student.test_scores[1]:.2f}",
                "test_3": f"{student.test_scores[2]:.2f}",
                "average_score": f"{student.average:.2f}",
                "letter_grade": student.grade,
            })


def load_records(file_path=DATA_FILE):
    try:
        file = file_path.open("r", newline="", encoding="utf-8")
    except FileNotFoundError:
        return []

    records = []
    student_ids = set()
    try:
        with file:
            reader = csv.DictReader(file, fieldnames=FILE_FIELDS, delimiter="|")

            for line_number, row in enumerate(reader, start=1):
                if None in row or any(row.get(field) is None for field in FILE_FIELDS):
                    raise ValueError(f"Invalid record on line {line_number}.")

                name = row["name"].strip()
                student_id = row["student_id"].strip()
                if not name or not student_id:
                    raise ValueError(f"Name and student ID are required on line {line_number}.")
                if student_id in student_ids:
                    raise ValueError(f"Duplicate student ID on line {line_number}.")

                try:
                    scores = [
                        float(row["test_1"]),
                        float(row["test_2"]),
                        float(row["test_3"]),
                    ]
                    stored_average = float(row["average_score"])
                except ValueError as error:
                    raise ValueError(f"Invalid score or average on line {line_number}.") from error

                if any(score < 0 or score > 100 for score in scores):
                    raise ValueError(f"Score out of range on line {line_number}.")

                record = Student(name, student_id, scores)
                if not math.isclose(
                    stored_average, round(record.average, 2),
                    rel_tol=1e-9, abs_tol=1e-9
                ) or row["letter_grade"] != record.grade:
                    raise ValueError(f"Calculated values do not match on line {line_number}.")

                records.append(record)
                student_ids.add(student_id)
    except csv.Error as error:
        raise ValueError(f"Could not parse {file_path}: {error}") from error

    return records


def read_menu_choice():
    print("Choose an option (1-5) or press ESC to exit: ", end="", flush=True)
    if not sys.stdin.isatty():
        choice = input().strip()
        if choice == "\x1b" or choice.casefold() == "esc":
            return None
        return choice

    if os.name == "nt":
        import msvcrt

        while True:
            key = msvcrt.getwch()
            if key == "\x1b":
                print()
                return None
            if key in "\r\n":
                print()
                return ""
            if key in "12345":
                print(key)
                return key

    import termios
    import tty

    file_descriptor = sys.stdin.fileno()
    old_settings = termios.tcgetattr(file_descriptor)
    try:
        tty.setraw(file_descriptor)
        key = sys.stdin.read(1)
    finally:
        termios.tcsetattr(file_descriptor, termios.TCSADRAIN, old_settings)

    print()
    if key == "\x1b":
        return None
    return key if key in "12345" else ""


def main():
    try:
        records = load_records()
    except (OSError, ValueError) as error:
        print(f"Could not load student records: {error}")
        return

    print(f"Loaded {len(records)} student record(s).")
    menu = (
        "\nStudent Grade Manager\n"
        "1. Add new student\n"
        "2. Display all students\n"
        "3. Display class statistics\n"
        "4. Search student by name\n"
        "5. Save records"
    )

    while True:
        print(menu)
        choice = read_menu_choice()
        if choice is None:
            break
        if choice == "1":
            add_student(records)
        elif choice == "2":
            display_records(records)
        elif choice == "3":
            show_class_statistics(records)
        elif choice == "4":
            search_student(records)
        elif choice == "5":
            try:
                save_records(records)
                print(f"Records saved to {DATA_FILE}.")
            except OSError as error:
                print(f"Could not save student records: {error}")
        else:
            print("Please choose an option from 1 to 5, or press ESC to exit.")

    try:
        save_records(records)
        print(f"Records saved to {DATA_FILE}. Goodbye.")
    except OSError as error:
        print(f"Could not save student records: {error}")


if __name__ == "__main__":
    main()
