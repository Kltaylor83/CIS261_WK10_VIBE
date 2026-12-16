"""Student Grade Calculator."""

import os


DATA_FILE = "student_grades.txt"


class ExitRequested(Exception):
    """Raised when the user enters ESC at a prompt."""


def calculate_grade(average):
    """Return a letter grade for an average score."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def prompt_input(message):
    """Read input and allow ESC to exit from any prompt."""
    value = input(message).strip()
    if value.lower() == "esc" or value == "\x1b":
        raise ExitRequested
    return value


def prompt_score(test_number):
    """Prompt for one test score between 0 and 100."""
    while True:
        value = prompt_input(f"Test {test_number} score (0-100): ")
        try:
            score = float(value)
        except ValueError:
            print("Please enter a valid number.")
            continue
        if 0 <= score <= 100:
            return score
        print("Scores must be between 0 and 100.")


def add_student(students):
    """Prompt for and add a student record."""
    print("\nAdd Student (enter ESC at any prompt to exit)")
    name = prompt_input("Student name: ")
    student_id = prompt_input("Student ID: ")
    if not name or not student_id:
        print("Name and ID cannot be blank. Student was not added.")
        return
    if "|" in name or "|" in student_id:
        print("Name and ID cannot contain the | character. Student was not added.")
        return

    scores = [prompt_score(number) for number in range(1, 4)]
    average = sum(scores) / len(scores)
    students.append(
        {
            "name": name,
            "id": student_id,
            "test1": scores[0],
            "test2": scores[1],
            "test3": scores[2],
            "average": average,
            "grade": calculate_grade(average),
        }
    )
    print(f"Added {name} successfully.")


def display_students(students):
    """Display all student records in a formatted table."""
    if not students:
        print("\nNo student records to display.")
        return

    headers = ("Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student["name"],
            student["id"],
            f'{student["test1"]:.2f}',
            f'{student["test2"]:.2f}',
            f'{student["test3"]:.2f}',
            f'{student["average"]:.2f}',
            student["grade"],
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    print()
    print(" | ".join(header.ljust(widths[index]) for index, header in enumerate(headers)))
    print("-+-".join("-" * width for width in widths))
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_statistics(students):
    """Calculate and display class average and the highest and lowest averages."""
    if not students:
        print("\nNo student records available for statistics.")
        return

    highest = max(students, key=lambda student: student["average"])
    lowest = min(students, key=lambda student: student["average"])
    class_average = sum(student["average"] for student in students) / len(students)
    print(f"\nHighest average: {highest['average']:.2f} ({highest['name']})")
    print(f"Lowest average:  {lowest['average']:.2f} ({lowest['name']})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students):
    """Find students by an exact, case-insensitive name match."""
    name = prompt_input("\nEnter the student name to search for: ")
    matches = [
        student for student in students
        if student["name"].casefold() == name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student found with the name '{name}'.")


def load_students(filename=DATA_FILE):
    """Load student records, skipping malformed entries with a warning."""
    students = []
    try:
        with open(filename, "r", encoding="utf-8") as data_file:
            for line_number, line in enumerate(data_file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Warning: skipped malformed record on line {line_number}.")
                    continue
                name, student_id, *score_fields, _saved_average, _saved_grade = fields
                try:
                    scores = [float(score) for score in score_fields]
                except ValueError:
                    print(f"Warning: skipped invalid scores on line {line_number}.")
                    continue
                if (
                    not name
                    or not student_id
                    or any("|" in value for value in (name, student_id))
                    or any(score < 0 or score > 100 for score in scores)
                ):
                    print(f"Warning: skipped invalid record on line {line_number}.")
                    continue
                average = sum(scores) / len(scores)
                students.append(
                    {
                        "name": name,
                        "id": student_id,
                        "test1": scores[0],
                        "test2": scores[1],
                        "test3": scores[2],
                        "average": average,
                        "grade": calculate_grade(average),
                    }
                )
    except FileNotFoundError:
        print(f"No saved records found. Records will be saved to {filename}.")
    except OSError as error:
        print(f"Could not load student records: {error}")
    return students


def save_students(students, filename=DATA_FILE):
    """Save all student records using the required pipe-delimited format."""
    try:
        with open(filename, "w", encoding="utf-8") as data_file:
            for student in students:
                data_file.write(
                    f'{student["name"]}|{student["id"]}|'
                    f'{student["test1"]:.2f}|{student["test2"]:.2f}|'
                    f'{student["test3"]:.2f}|{student["average"]:.2f}|'
                    f'{student["grade"]}\n'
                )
    except OSError as error:
        print(f"Could not save student records: {error}")
        return False
    return True


def main():
    """Run the Student Grade Calculator menu."""
    students = load_students()
    print(f"Loaded {len(students)} student record(s).")
    try:
        while True:
            print("\n=== Student Grade Calculator ===")
            print("1. Add a student")
            print("2. Display all students")
            print("3. Show class statistics")
            print("4. Search by student name")
            print("Enter ESC to save and exit.")
            choice = prompt_input("Choose an option: ").lower()

            if choice == "1":
                add_student(students)
            elif choice == "2":
                display_students(students)
            elif choice == "3":
                display_statistics(students)
            elif choice == "4":
                search_student(students)
            else:
                print("Please choose 1, 2, 3, 4, or ESC.")
    except ExitRequested:
        print("\nSaving student records...")
    finally:
        if save_students(students):
            print(f"Saved {len(students)} student record(s) to {os.path.abspath(DATA_FILE)}.")
        print("Goodbye!")


if __name__ == "__main__":
    main()
