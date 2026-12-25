
import streamlit as st
import pandas as pd
from datetime import date

from database import (
    create_table,
    add_student,
    get_students,
    mark_attendance,
    get_attendance,
    add_payment,
    get_payments,
    update_student,
    delete_student,
    create_marks_table,
add_marks,
get_marks,
delete_marks,
get_student_fee_summary,
get_fee_summary
)

st.set_page_config(
    page_title="TutorFlow",
    page_icon="🎓",
    layout="wide"
)


st.markdown("""
<style>

/* Main application background */
.stApp {
    background-color: #f4f7fc;
    color: #1e293b;
}

/* Main content text */
[data-testid="stAppViewContainer"] {
    color: #1e293b;
}

/* Headings */
h1, h2, h3 {
    color: #172554 !important;
    font-weight: 700 !important;
}

/* Normal text */
p, label, .stMarkdown, [data-testid="stCaptionContainer"] {
    color: #334155;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #172554;
}

section[data-testid="stSidebar"] * {
    color: #ffffff !important;
}

/* Metric cards */
div[data-testid="stMetric"] {
    background-color: #ffffff;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #dbe3ef;
    box-shadow: 0 3px 10px rgba(0,0,0,0.05);
}

div[data-testid="stMetric"] label {
    color: #475569 !important;
}

div[data-testid="stMetricValue"] {
    color: #172554 !important;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background-color: #2563eb;
    color: white !important;
    border-radius: 9px;
    border: none;
    font-weight: 600;
    padding: 9px 18px;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background-color: #1d4ed8;
}

/* Input fields */
.stTextInput input,
.stNumberInput input,
.stDateInput input {
    background-color: white;
    color: #1e293b;
    border-radius: 8px;
}

/* Tables */
[data-testid="stDataFrame"] {
    border: 1px solid #dbe3ef;
    border-radius: 10px;
}

/* Hide default footer */
footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)



create_table()
create_marks_table()

today = date.today().isoformat()
current_month = date.today().strftime("%Y-%m")

# Sidebar
st.sidebar.title("🎓 TutorFlow")
st.sidebar.caption("Smart Tuition Management")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Students",
        "Attendance",
        "Fees",
        "Marks & Reports",
        "Parent Messages"
    ]
)
students = get_students()

# ================= DASHBOARD =================

if page == "Dashboard":

    st.title("🎓 TutorFlow Dashboard")
    st.write("Welcome to your tuition management workspace!")

    payments = get_payments(current_month)

    total_students = len(students)
    expected_fees = sum(s[5] or 0 for s in students)
    collected = sum(p[2] for p in payments)
    pending = max(expected_fees - collected, 0)

    c1, c2, c3 = st.columns(3)

    c1.metric("Total Students", total_students)
    c2.metric("Fees Collected This Month", f"₹{collected:,.2f}")
    c3.metric("Estimated Pending Fees", f"₹{pending:,.2f}")

    st.divider()

    st.subheader("Today's Attendance")

    attendance = get_attendance(today)

    present = sum(1 for a in attendance if a[3] == "Present")
    absent = sum(1 for a in attendance if a[3] == "Absent")

    a, b, c = st.columns(3)

    a.metric("Present", present)
    b.metric("Absent", absent)
    c.metric("Not Marked", max(total_students - len(attendance), 0))

    st.info("Use the sidebar to manage students, attendance and fees.")

# ================= STUDENTS =================


# ================= STUDENTS =================

elif page == "Students":

    st.title("👩‍🎓 Student Management")

    tab1, tab2, tab3 = st.tabs([
        "Register Student",
        "Edit Student",
        "Delete Student"
    ])

    # REGISTER STUDENT
    with tab1:

        st.subheader("Register New Student")

        with st.form("student_form"):

            name = st.text_input("Student Name")

            c1, c2 = st.columns(2)

            with c1:
                age = st.number_input(
                    "Age", min_value=3, max_value=100, value=10
                )
                student_class = st.text_input("Class")
                school = st.text_input("School Name")

            with c2:
                fees = st.number_input(
                    "Monthly Fees (₹)", min_value=0.0, value=1000.0
                )
                phone = st.text_input("Parent Phone Number")

            submitted = st.form_submit_button("Register Student")

            if submitted:
                if not name.strip() or not student_class.strip():
                    st.error("Enter student name and class.")

                elif len(phone.strip()) != 10 or not phone.strip().isdigit():
                    st.error("Enter a valid 10-digit phone number.")

                else:
                    add_student(
                        name.strip(), int(age), student_class.strip(),
                        school.strip(), fees, phone.strip()
                    )
                    st.success("Student registered successfully!")
                    st.rerun()

    students = get_students()

    # EDIT STUDENT
    with tab2:

        st.subheader("Update Student Information")

        if students:

            options = {
                f"{s[1]} (ID: {s[0]})": s for s in students
            }

            selected = st.selectbox(
                "Select student to edit",
                list(options.keys()),
                key="edit_student"
            )

            student = options[selected]

            with st.form("edit_student_form"):

                new_name = st.text_input("Student Name", value=student[1])
                new_age = st.number_input(
                    "Age", min_value=3, max_value=100,
                    value=int(student[2] or 10)
                )
                new_class = st.text_input(
                    "Class", value=student[3] or ""
                )
                new_school = st.text_input(
                    "School", value=student[4] or ""
                )
                new_fees = st.number_input(
                    "Monthly Fees",
                    min_value=0.0,
                    value=float(student[5] or 0)
                )
                new_phone = st.text_input(
                    "Parent Phone", value=student[6] or ""
                )

                update = st.form_submit_button("Save Changes")

                if update:
                    if not new_name.strip() or not new_class.strip():
                        st.error("Name and class are required.")

                    elif len(new_phone.strip()) != 10 or not new_phone.strip().isdigit():
                        st.error("Enter a valid 10-digit phone number.")

                    else:
                        update_student(
                            student[0],
                            new_name.strip(),
                            int(new_age),
                            new_class.strip(),
                            new_school.strip(),
                            new_fees,
                            new_phone.strip()
                        )
                        st.success("Student details updated!")
                        st.rerun()

        else:
            st.info("No students available to edit.")

    # DELETE STUDENT
    with tab3:

        st.subheader("Remove Student")

        if students:

            options = {
                f"{s[1]} (ID: {s[0]})": s[0] for s in students
            }

            selected = st.selectbox(
                "Select student to delete",
                list(options.keys()),
                key="delete_student"
            )

            st.warning(
                "Deleting a student also deletes their attendance "
                "and payment history. This cannot be undone."
            )

            confirm = st.checkbox(
                "I confirm that I want to delete this student."
            )

            if st.button("Delete Student", type="primary"):

                if confirm:
                    delete_student(options[selected])
                    st.success("Student deleted successfully!")
                    st.rerun()

                else:
                    st.error("Please confirm before deleting.")

        else:
            st.info("No students available to delete.")

    # STUDENT RECORDS
    st.divider()
    st.subheader("All Student Records")

    students = get_students()

    if students:

        search = st.text_input("Search student by name")

        filtered = [
            s for s in students
            if search.lower() in s[1].lower()
        ]

        df = pd.DataFrame(
            filtered,
            columns=[
                "ID", "Name", "Age", "Class",
                "School", "Monthly Fees", "Parent Phone"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No students registered yet.")


# ================= ATTENDANCE =================


elif page == "Attendance":

    st.title("📅 Attendance Management")
    st.write("Manage and view daily student attendance.")

    students = get_students()

    if students:

        attendance_date = st.date_input(
            "Select Attendance Date",
            value=date.today(),
            key="bulk_attendance_date"
        )

        date_string = attendance_date.isoformat()

        existing_records = get_attendance(date_string)

        existing_status = {
            record[0]: record[3]
            for record in existing_records
        }

        st.divider()
        st.subheader("📝 Mark Daily Attendance")

        with st.form("bulk_attendance_form"):

            attendance_choices = {}

            for student in students:

                student_id = student[0]
                student_name = student[1]
                student_class = student[3]

                current_status = existing_status.get(
                    student_name, "Not Marked"
                )

                options = ["Not Marked", "Present", "Absent"]

                default_index = options.index(current_status)

                col1, col2 = st.columns([2, 1])

                with col1:
                    st.write(
                        f"**{student_name}** - Class {student_class}"
                    )

                with col2:
                    attendance_choices[student_id] = st.selectbox(
                        "Status",
                        options,
                        index=default_index,
                        key=f"attendance_{student_id}"
                    )

            save_all = st.form_submit_button(
                "💾 Save All Attendance",
                use_container_width=True
            )

            if save_all:

                saved_count = 0

                for student_id, status in attendance_choices.items():

                    if status != "Not Marked":

                        mark_attendance(
                            student_id,
                            date_string,
                            status
                        )

                        saved_count += 1

                st.success(
                    f"Attendance saved for {saved_count} student(s)!"
                )

                st.rerun()

        st.divider()
        st.subheader("📊 Daily Attendance Summary")

        records = get_attendance(date_string)

        present_count = sum(
            1 for record in records if record[3] == "Present"
        )

        absent_count = sum(
            1 for record in records if record[3] == "Absent"
        )

        not_marked = len(students) - len(records)

        col1, col2, col3 = st.columns(3)

        col1.metric("Present", present_count)
        col2.metric("Absent", absent_count)
        col3.metric("Not Marked", not_marked)

        st.divider()
        st.subheader("📋 Attendance Register")

        if records:

            df = pd.DataFrame(
                records,
                columns=["Student", "Class", "Date", "Status"]
            )

            search = st.text_input("🔍 Search student")

            filtered_df = df[
                df["Student"].str.contains(
                    search, case=False, na=False
                )
            ]

            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True
            )

        else:
            st.info("No attendance records for this date.")

    else:
        st.warning("Register students before marking attendance.")
    


# ================= FEES =================

elif page == "Fees":

    st.title("💰 Advanced Fee Management")

    students = get_students()
    current_month = date.today().strftime("%Y-%m")

    fee_month = st.text_input(
        "Select Fee Month (YYYY-MM)",
        value=current_month
    )

    try:
        valid_month = date.fromisoformat(fee_month + "-01")
        fee_month = valid_month.strftime("%Y-%m")

        expected, collected, pending = get_fee_summary(fee_month)

        c1, c2, c3 = st.columns(3)

        c1.metric("Expected Fees", f"₹{expected:,.2f}")
        c2.metric("Collected", f"₹{collected:,.2f}")
        c3.metric("Outstanding", f"₹{pending:,.2f}")

        st.divider()

        st.subheader("Individual Student Fee Status")

        summary = get_student_fee_summary(fee_month)

        if summary:
            rows = []

            for s in summary:
                student_id, name, student_class, monthly_fee, paid = s

                monthly_fee = monthly_fee or 0
                balance = max(monthly_fee - paid, 0)

                if paid >= monthly_fee:
                    status = "Paid"
                elif paid > 0:
                    status = "Partially Paid"
                else:
                    status = "Pending"

                rows.append({
                    "Student": name,
                    "Class": student_class,
                    "Monthly Fee": monthly_fee,
                    "Paid": paid,
                    "Balance": balance,
                    "Status": status
                })

            df = pd.DataFrame(rows)

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        st.subheader("Record Student Payment")

        if students:

            options = {
                f"{s[1]} - Class {s[3]} (ID: {s[0]})": s
                for s in students
            }

            with st.form("advanced_payment_form"):

                selected = st.selectbox(
                    "Select Student",
                    list(options.keys())
                )

                student = options[selected]

                amount = st.number_input(
                    "Payment Amount (₹)",
                    min_value=1.0,
                    value=float(student[5] or 1000)
                )

                payment_date = st.date_input(
                    "Payment Date",
                    value=date.today()
                )

                save = st.form_submit_button("Record Payment")

                if save:

                    if not fee_month:
                        st.error("Select a valid fee month.")

                    else:
                        add_payment(
                            student[0],
                            amount,
                            payment_date.isoformat(),
                            fee_month
                        )

                        st.success("Payment recorded successfully!")
                        st.rerun()

        else:
            st.info("Register students before recording payments.")

        st.divider()

        st.subheader("Payment History")

        payments = get_payments(fee_month)

        if payments:
            df = pd.DataFrame(
                payments,
                columns=[
                    "Payment ID", "Student",
                    "Amount", "Payment Date", "Fee Month"
                ]
            )

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("No payments recorded for this month.")

    except ValueError:
        st.error("Please enter the month in YYYY-MM format.")

# ================= MARKS & REPORTS =================

elif page == "Marks & Reports":

    st.title("📊 Academic Performance")
    st.write("Manage examination marks and student progress.")

    students = get_students()

    if students:

        student_options = {
            f"{s[1]} - Class {s[3]} (ID: {s[0]})": s[0]
            for s in students
        }

        tab1, tab2 = st.tabs([
            "Enter Marks",
            "Student Reports"
        ])

        # ENTER MARKS
        with tab1:

            st.subheader("Add Examination Marks")

            with st.form("marks_form"):

                selected = st.selectbox(
                    "Select Student",
                    list(student_options.keys())
                )

                exam_name = st.text_input(
                    "Examination Name",
                    placeholder="Example: Unit Test 1"
                )

                subject = st.text_input(
                    "Subject",
                    placeholder="Example: Mathematics"
                )

                c1, c2 = st.columns(2)

                with c1:
                    total = st.number_input(
                        "Maximum Marks",
                        min_value=1.0,
                        value=100.0
                    )

                with c2:
                    obtained = st.number_input(
                        "Marks Obtained",
                        min_value=0.0,
                        value=0.0
                    )

                exam_date = st.date_input(
                    "Examination Date",
                    value=date.today()
                )

                save_marks = st.form_submit_button(
                    "Save Examination Marks"
                )

                if save_marks:

                    if not exam_name.strip() or not subject.strip():
                        st.error("Enter examination name and subject.")

                    elif obtained > total:
                        st.error(
                            "Obtained marks cannot exceed maximum marks."
                        )

                    else:
                        add_marks(
                            student_options[selected],
                            exam_name.strip(),
                            subject.strip(),
                            obtained,
                            total,
                            exam_date.isoformat()
                        )

                        st.success("Marks saved successfully!")
                        st.rerun()

        # STUDENT REPORTS
        with tab2:

            st.subheader("Individual Student Performance")

            selected = st.selectbox(
                "Choose Student",
                list(student_options.keys()),
                key="report_student"
            )

            student_id = student_options[selected]

            records = get_marks(student_id)

            if records:

                total_obtained = sum(r[4] for r in records)
                total_maximum = sum(r[5] for r in records)

                percentage = (
                    total_obtained / total_maximum * 100
                    if total_maximum else 0
                )

                if percentage >= 90:
                    grade = "A+"
                elif percentage >= 80:
                    grade = "A"
                elif percentage >= 70:
                    grade = "B"
                elif percentage >= 60:
                    grade = "C"
                elif percentage >= 50:
                    grade = "D"
                else:
                    grade = "Needs Improvement"

                c1, c2, c3 = st.columns(3)

                c1.metric("Marks Obtained", f"{total_obtained:g}")
                c2.metric("Overall Percentage", f"{percentage:.2f}%")
                c3.metric("Overall Grade", grade)

                st.progress(min(percentage / 100, 1.0))

                df = pd.DataFrame(
                    records,
                    columns=[
                        "ID", "Student", "Exam",
                        "Subject", "Obtained",
                        "Maximum", "Exam Date"
                    ]
                )

                df["Percentage"] = (
                    df["Obtained"] / df["Maximum"] * 100
                ).round(2)

                st.subheader("Subject-wise Performance")

                st.dataframe(
                    df,
                    use_container_width=True,
                    hide_index=True
                )

                st.subheader("Delete Incorrect Marks Entry")

                mark_ids = {
                    f"Record {r[0]} - {r[3]} - {r[2]}": r[0]
                    for r in records
                }

                selected_record = st.selectbox(
                    "Select record",
                    list(mark_ids.keys())
                )

                if st.button("Delete Marks Record"):
                    delete_marks(mark_ids[selected_record])
                    st.success("Marks record deleted!")
                    st.rerun()

            else:
                st.info("No examination marks available for this student.")

    else:
        st.warning("Register students before entering marks.")


elif page == "Parent Messages":
    st.header("💬 Parent Message Generator")
    st.write("Create ready-to-send messages for parents.")

    students = get_students()

    if not students:
        st.info("Register students first.")
    else:
        student_options = {
            f"{student[1]} - {student[3]}": student
            for student in students
        }

        selected_name = st.selectbox(
            "Select Student",
            list(student_options.keys())
        )

        student = student_options[selected_name]

        message_type = st.selectbox(
            "Choose Message Type",
            ["Fee Reminder", "Academic Progress", "General Information"]
        )

        if message_type == "Fee Reminder":
            fee_month = st.text_input("Fee Month")
            pending_amount = st.number_input(
                "Pending Fee Amount (₹)", min_value=0.0
            )

            message = f"""
Dear Parent,

This is a gentle reminder that the tuition fee of ₹{pending_amount:.2f}
for {fee_month} is pending for {student[1]}.

Kindly make the payment at your earliest convenience.

Thank you,
TutorFlow Tuition Management
"""

        elif message_type == "Academic Progress":
            exam_name = st.text_input("Exam Name")
            subject = st.text_input("Subject")
            obtained = st.number_input("Marks Obtained", min_value=0.0)
            total = st.number_input("Total Marks", min_value=1.0, value=100.0)

            percentage = (obtained / total) * 100

            message = f"""
Dear Parent,

Academic Progress Update for {student[1]}

Exam: {exam_name}
Subject: {subject}
Marks: {obtained}/{total}
Percentage: {percentage:.1f}%

Thank you,
TutorFlow Tuition Management
"""

        else:
            message = f"""
Dear Parent,

This is an update regarding {student[1]}.

Please contact the tuition teacher for further information.

Thank you,
TutorFlow Tuition Management
"""

        st.subheader("Message Preview")
        st.text_area("Generated Message", value=message.strip(), height=220)
        # ================= FOOTER =================

# ================= FOOTER =================

st.divider()
st.caption("TutorFlow | Smart Tuition Management System")