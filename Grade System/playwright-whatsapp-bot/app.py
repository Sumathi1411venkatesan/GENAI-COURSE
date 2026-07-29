import streamlit as st
import pandas as pd
import plotly.express as px

# -------------------------
# Page Configuration
# -------------------------
st.set_page_config(
    page_title="🎓 Student Grade Management",
    page_icon="🎓",
    layout="wide"
)

st.title("🎓 Student Grade Management System")
st.markdown("---")

# -------------------------
# Session State
# -------------------------
if "students" not in st.session_state:
    st.session_state.students = []

# -------------------------
# Sidebar
# -------------------------
st.sidebar.header("📚 Student Information")

name = st.sidebar.text_input("Student Name")

math = st.sidebar.number_input("Mathematics", min_value=0, max_value=100, value=0)
science = st.sidebar.number_input("Science", min_value=0, max_value=100, value=0)
english = st.sidebar.number_input("English", min_value=0, max_value=100, value=0)
social = st.sidebar.number_input("Social", min_value=0, max_value=100, value=0)
computer = st.sidebar.number_input("Computer", min_value=0, max_value=100, value=0)

if st.sidebar.button("➕ Add Student"):

    if name.strip() == "":
        st.sidebar.error("Please enter the student name.")
    else:
        total = math + science + english + social + computer
        percentage = total / 5

        # Grade Calculation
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
            grade = "F"

        # Pass/Fail
        status = "Pass" if percentage >= 35 else "Fail"

        student = {
            "Name": name,
            "Math": math,
            "Science": science,
            "English": english,
            "Social": social,
            "Computer": computer,
            "Total": total,
            "Percentage": round(percentage, 2),
            "Grade": grade,
            "Status": status
        }

        st.session_state.students.append(student)

        st.success(f"{name} added successfully!")

        if grade in ["A+", "A"]:
            st.balloons()

# -------------------------
# Display Student Records
# -------------------------
if st.session_state.students:

    df = pd.DataFrame(st.session_state.students)

    st.subheader("📋 Student Records")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Students", len(df))
    col2.metric("Average %", round(df["Percentage"].mean(), 2))
    col3.metric("Highest %", round(df["Percentage"].max(), 2))
    col4.metric("Lowest %", round(df["Percentage"].min(), 2))

    st.dataframe(df, use_container_width=True)

    st.markdown("---")

    # Search
    st.subheader("🔍 Search Student")

    search = st.text_input("Enter Student Name")

    if search:
        result = df[df["Name"].str.contains(search, case=False, na=False)]

        if not result.empty:
            st.dataframe(result, use_container_width=True)
        else:
            st.warning("Student not found.")

    st.markdown("---")

    # Grade Distribution Chart
    st.subheader("📈 Grade Distribution")

    fig = px.histogram(
        df,
        x="Grade",
        color="Grade",
        text_auto=True,
        title="Grade Distribution"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    # Download CSV
    csv = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📥 Download Report",
        data=csv,
        file_name="students.csv",
        mime="text/csv"
    )

    # Clear Records
    if st.button("🗑 Clear Records"):
        st.session_state.students = []
        st.rerun()

else:
    st.info("No student records available. Add students from the sidebar.")