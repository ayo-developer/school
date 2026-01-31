import streamlit as st
import sqlite3
import pandas as pd

# ================= DATABASE =================
conn = sqlite3.connect("school.db", check_same_thread=False)
c = conn.cursor()

# Create tables
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    username TEXT,
    password TEXT,
    role TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS admissions (
    name TEXT,
    email TEXT,
    class TEXT
)
""")

c.execute("""
CREATE TABLE IF NOT EXISTS results (
    student TEXT,
    subject TEXT,
    score INTEGER
)
""")

# Default admin
c.execute("SELECT * FROM users WHERE role='admin'")
if not c.fetchone():
    c.execute("INSERT INTO users VALUES ('admin', 'admin123', 'admin')")
    conn.commit()

# ================= CSS =================
st.markdown("""
<style>
body {
    background-color: #f5f7fa;
}
.big-title {
    font-size: 40px;
    font-weight: bold;
    color: #1f4aff;
}
.card {
    background: white;
    padding: 20px;
    border-radius: 15px;
    box-shadow: 0px 4px 10px rgba(0,0,0,0.1);
}
</style>
""", unsafe_allow_html=True)

# ================= LOGIN =================
def login():
    st.markdown("<div class='big-title'>🎓 School Portal Login</div>", unsafe_allow_html=True)
    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        if user:
            st.session_state.user = user
            st.success("Login successful")
            st.rerun()
        else:
            st.error("Invalid login")

# ================= STUDENT DASHBOARD =================
def student_dashboard(username):
    st.title(f"🎓 Welcome {username}")

    menu = st.sidebar.radio("Menu", ["Check Results", "Apply for Admission"])

    if menu == "Check Results":
        st.subheader("📊 Your Results")
        df = pd.read_sql("SELECT subject, score FROM results WHERE student=?", conn, params=(username,))
        if df.empty:
            st.warning("No results found")
        else:
            st.dataframe(df)

    if menu == "Apply for Admission":
        st.subheader("🧾 Admission Form")
        with st.form("admission"):
            name = st.text_input("Full Name")
            email = st.text_input("Email")
            clas = st.selectbox("Class", ["Primary", "JSS", "SSS"])
            submit = st.form_submit_button("Submit")

            if submit:
                c.execute("INSERT INTO admissions VALUES (?,?,?)", (name, email, clas))
                conn.commit()
                st.success("Application submitted!")

# ================= ADMIN DASHBOARD =================
def admin_dashboard():
    st.title("🏫 Admin Dashboard")

    menu = st.sidebar.radio("Admin Menu", ["Admissions", "Add Results", "View Results"])

    if menu == "Admissions":
        st.subheader("🧾 Admission Applications")
        df = pd.read_sql("SELECT * FROM admissions", conn)
        st.dataframe(df)

    if menu == "Add Results":
        st.subheader("➕ Add Student Result")
        student = st.text_input("Student Username")
        subject = st.text_input("Subject")
        score = st.number_input("Score", 0, 100)

        if st.button("Save Result"):
            c.execute("INSERT INTO results VALUES (?,?,?)", (student, subject, score))
            conn.commit()
            st.success("Result saved")

    if menu == "View Results":
        st.subheader("📊 All Results")
        df = pd.read_sql("SELECT * FROM results", conn)
        st.dataframe(df)

# ================= MAIN =================
if "user" not in st.session_state:
    login()
else:
    user = st.session_state.user
    role = user[2]

    st.sidebar.button("Logout", on_click=lambda: st.session_state.clear())

    if role == "student":
        student_dashboard(user[0])
    else:
        admin_dashboard()
