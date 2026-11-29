"""Módulo de gestión de calificaciones de estudiantes."""
from typing import Dict, List, Optional


def calculate_average(grades: List[float]) -> float:
    """Calculate the average of a list of grades.

    Args:
        grades: A list of numeric grades.

    Returns:
        The average grade as a float.

    Raises:
        ValueError: If the list of grades is empty.
    """
    # Check if the list is empty
    if not grades:
        raise ValueError("The list of grades cannot be empty.")
    # Calculate the total of all grades
    total_grades = sum(grades)
    # Return the average
    return total_grades / len(grades)


def find_highest_grade(grades: List[float]) -> Optional[float]:
    """Find the highest grade in a list.

    Args:
        grades: A list of numeric grades.

    Returns:
        The highest grade, or None if the list is empty.
    """
    # Initialize the highest grade
    highest_grade = None
    # Loop through each grade
    for current_grade in grades:
        # Check if this grade is higher
        if highest_grade is None or current_grade > highest_grade:
            highest_grade = current_grade
    # Return the result
    return highest_grade


def classify_student(average_grade: float) -> str:
    """Classify a student according to the average grade.

    Args:
        average_grade: The average grade of the student.

    Returns:
        A string describing the performance level.
    """
    # Define the classification thresholds
    if average_grade >= 18:
        return "excellent"
    if average_grade >= 14:
        return "good"
    if average_grade >= 11:
        return "satisfactory"
    return "needs improvement"


def build_report(students: Dict[str, List[float]]) -> Dict[str, str]:
    """Build a performance report for all students.

    Args:
        students: A mapping from student names to their grades.

    Returns:
        A mapping from student names to their classification.
    """
    # Initialize the report dictionary
    report_data: Dict[str, str] = {}
    # Iterate over every student
    for student_name, student_grades in students.items():
        try:
            student_average = calculate_average(student_grades)
            report_data[student_name] = classify_student(student_average)
        except ValueError:
            report_data[student_name] = "no data available"
    return report_data


def main() -> None:
    """Main function that demonstrates the usage of the module."""
    # Example usage of the module
    sample_students = {
        "Ana": [18.0, 17.5, 19.0],
        "Luis": [12.0, 13.5, 11.0],
        "Marta": [],
    }
    final_report = build_report(sample_students)
    for student_name, classification in final_report.items():
        print(f"{student_name}: {classification}")


if __name__ == "__main__":
    main()
