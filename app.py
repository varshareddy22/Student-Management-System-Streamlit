import json
from pathlib import Path
import streamlit as st

DATA_FILE = Path("students.json")


# ---------------- OOP: Classes, Inheritance and Polymorphism ----------------
class Person:
    def __init__(self, name, age):
        self.name = name
        self.age = age

    def get_role(self):
        return "Person"


class Student(Person):
    def __init__(self, student_id, name, age, course, email, marks):
        super().__init__(name, age)
        self.student_id = student_id
        self.course = course
        self.email = email
        self.marks = marks

    # Polymorphism: overriding the parent class method
    def get_role(self):
        return "Student"

    def to_dict(self):
        return {
            "student_id": self.student_id,
            "name": self.name,
            "age": self.age,
            "course": self.course,
            "email": self.email,
            "marks": self.marks,
            "role": self.get_role(),
        }


# ---------------- File Handling ----------------
def load_students():
    try:
        if not DATA_FILE.exists():
            return []
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
            if not isinstance(data, list):
                raise ValueError("Student data file must contain a list.")
            return data
    except (json.JSONDecodeError, OSError, ValueError) as error:
        st.error(f"Could not read student data: {error}")
        return []


def save_students(students):
    try:
        with DATA_FILE.open("w", encoding="utf-8") as file:
            json.dump(students, file, indent=4)
    except OSError as error:
        st.error(f"Could not save student data: {error}")


# ---------------- Input Validation / Exception Handling ----------------
def validate_student(student_id, name, age, course, email, marks, students, old_id=None):
    student_id = student_id.strip()
    name = name.strip()
    course = course.strip()
    email = email.strip()

    if not student_id or not name or not course or not email:
        raise ValueError("Please fill in all fields.")
    if not age.isdigit() or not 1 <= int(age) <= 100:
        raise ValueError("Age must be a number between 1 and 100.")
    if not marks.replace(".", "", 1).isdigit():
        raise ValueError("Marks must be a valid number.")
    if not 0 <= float(marks) <= 100:
        raise ValueError("Marks must be between 0 and 100.")
    if "@" not in email or "." not in email.split("@")[-1]:
        raise ValueError("Please enter a valid email address.")

    for student in students:
        if student["student_id"].lower() == student_id.lower() and student["student_id"] != old_id:
            raise ValueError("This Student ID already exists.")

    return Student(student_id, name, int(age), course, email, float(marks)).to_dict()


# ---------------- Streamlit User Interface ----------------
st.set_page_config(page_title="Student Management System", page_icon="🎓", layout="wide")

st.title("🎓 Interactive Student Management System")
st.caption("Mini Project | Python + Streamlit")
st.write("Add, view, update, delete and search student records.")

students = load_students()

# Dashboard counts
c1, c2, c3 = st.columns(3)
c1.metric("Total Students", len(students))
c2.metric("Courses", len(set(s["course"] for s in students)))
average = sum(s["marks"] for s in students) / len(students) if students else 0
c3.metric("Average Marks", f"{average:.1f}")

st.divider()

menu = st.sidebar.radio(
    "MAIN MENU",
    ["Dashboard", "Add Student", "View / Search Students", "Update Student", "Delete Student"]
)

if menu == "Dashboard":
    st.subheader("Welcome!")
    st.info("Use the menu on the left to manage student records.")
    if students:
        st.subheader("Recent Student Records")
        st.dataframe(students[-5:][::-1], use_container_width=True, hide_index=True)
    else:
        st.warning("No student records yet. Select 'Add Student' to create the first record.")

elif menu == "Add Student":
    st.subheader("➕ Add New Student")
    with st.form("add_student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        student_id = col1.text_input("Student ID *", placeholder="e.g. MCA001")
        name = col2.text_input("Student Name *")
        age = col1.text_input("Age *", placeholder="e.g. 21")
        course = col2.text_input("Course *", placeholder="e.g. MCA")
        email = col1.text_input("Email *")
        marks = col2.text_input("Marks (0–100) *", placeholder="e.g. 85")
        submitted = st.form_submit_button("Add Student", type="primary")

    if submitted:
        try:
            new_student = validate_student(student_id, name, age, course, email, marks, students)
            students.append(new_student)
            save_students(students)
            st.success("Student record added successfully!")
            st.rerun()
        except ValueError as error:
            st.error(str(error))

elif menu == "View / Search Students":
    st.subheader("🔍 View and Search Student Records")
    search_text = st.text_input("Search by Student ID, name or course")
    filtered = [
        s for s in students
        if search_text.lower() in s["student_id"].lower()
        or search_text.lower() in s["name"].lower()
        or search_text.lower() in s["course"].lower()
    ]
    if filtered:
        st.dataframe(filtered, use_container_width=True, hide_index=True)
    else:
        st.info("No matching student records found.")

elif menu == "Update Student":
    st.subheader("✏️ Update Student Record")
    if not students:
        st.info("No student records available to update.")
    else:
        ids = [s["student_id"] for s in students]
        selected_id = st.selectbox("Select Student ID", ids)
        old = next(s for s in students if s["student_id"] == selected_id)

        with st.form("update_student_form"):
            col1, col2 = st.columns(2)
            name = col1.text_input("Student Name", value=old["name"])
            age = col2.text_input("Age", value=str(old["age"]))
            course = col1.text_input("Course", value=old["course"])
            email = col2.text_input("Email", value=old["email"])
            marks = col1.text_input("Marks", value=str(old["marks"]))
            submitted = st.form_submit_button("Save Changes", type="primary")

        if submitted:
            try:
                updated = validate_student(
                    selected_id, name, age, course, email, marks, students, old_id=selected_id
                )
                for index, student in enumerate(students):
                    if student["student_id"] == selected_id:
                        students[index] = updated
                        break
                save_students(students)
                st.success("Student record updated successfully!")
                st.rerun()
            except ValueError as error:
                st.error(str(error))

elif menu == "Delete Student":
    st.subheader("🗑️ Delete Student Record")
    if not students:
        st.info("No student records available to delete.")
    else:
        ids = [s["student_id"] for s in students]
        selected_id = st.selectbox("Select Student ID to delete", ids)
        selected = next(s for s in students if s["student_id"] == selected_id)
        st.write(f"**Name:** {selected['name']}  |  **Course:** {selected['course']}")
        confirm = st.checkbox("I confirm that I want to delete this record.")
        if st.button("Delete Student", type="primary", disabled=not confirm):
            students = [s for s in students if s["student_id"] != selected_id]
            save_students(students)
            st.success("Student record deleted successfully!")
            st.rerun()

st.divider()
st.caption("Student Management System | Developed using Python, OOP, JSON File Handling and Streamlit")
