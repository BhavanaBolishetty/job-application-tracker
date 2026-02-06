import os
import sqlite3
import smtplib
from email.mime.text import MIMEText
import streamlit as st
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

conn = sqlite3.connect("data/job_tracker.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company TEXT,
    position TEXT,
    company_url TEXT,
    status TEXT,
    applied_date TEXT,
    follow_up_date TEXT,
    notes TEXT
)
""")
conn.commit()

def load_data():
    return pd.read_sql("SELECT * FROM applications", conn)

def insert_application(data):
    cursor.execute("""
        INSERT INTO applications 
        (company, position, company_url, status, applied_date, follow_up_date, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, data)
    conn.commit()

def update_application(app_id, status, follow_up_date, notes):
    cursor.execute("""
        UPDATE applications
        SET status = ?, follow_up_date = ?, notes = ?
        WHERE id = ?
    """, (status, follow_up_date, notes, app_id))
    conn.commit()


def delete_application(app_id):
    cursor.execute("DELETE FROM applications WHERE id = ?", (app_id,))
    conn.commit()


def send_email_alert(subject, body):
    sender = os.getenv("EMAIL_SENDER")
    password = os.getenv("EMAIL_PASSWORD")
    receiver = os.getenv("EMAIL_RECEIVER")


    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = receiver

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender, password)
        server.send_message(msg)
        server.quit()
    except Exception as e:
        st.error(f"Email error: {e}")

st.set_page_config("Job Application Tracker", layout="wide")
st.title("🖥️ Job Application Tracker")

df = load_data()

with st.expander("➕ Add New Application"):
    with st.form("add_form", clear_on_submit=True):
        company = st.text_input("Company")
        position = st.text_input("Position")
        notes = st.text_area("Notes")

        STATUS_OPTIONS = [
            "Applied",
            "Recruiter Call",
            "Online Assessment",
            "Technical Interview",
            "Managerial Round",
            "HR Round",
            "Offer",
            "Rejected",
            "Withdrawn"
        ]

        status = st.selectbox("Status", STATUS_OPTIONS)
        company_url = st.text_input("Company Careers / Job URL")
        applied_date = st.date_input("Applied Date", value=datetime.today())
        follow_up_date = st.date_input("Follow-Up Date")

        submitted = st.form_submit_button("Add Application")

        if submitted:
            insert_application((
                company,
                position,
                company_url,
                status,
                applied_date.isoformat(),
                follow_up_date.isoformat(),
                notes
            ))
            st.success("Application added successfully!")
            st.rerun()



st.subheader("📋 Your Applications")



# FILTER
filter_status = st.selectbox(
    "Filter by status",
    ["All"] + STATUS_OPTIONS
)

if filter_status == "All":
    filtered_df = df
else:
    filtered_df = df[df["status"] == filter_status]


# SORT
SORT_OPTIONS = {
    "Applied Date": "applied_date",
    "Follow-Up Date": "follow_up_date",
    "Company": "company",
    "status": "status"
}

sort_label = st.selectbox("Sort by", list(SORT_OPTIONS.keys()))
sort_col = SORT_OPTIONS[sort_label]


sort_order = st.radio("Order", ["Descending", "Ascending"])

ascending = sort_order == "Ascending"

try:
    st.dataframe(
        filtered_df.sort_values(by=sort_col, ascending=ascending),
        column_config={
            "company_url": st.column_config.LinkColumn("Job Link")
        },
        width="stretch"
    )
except Exception:
    st.dataframe(filtered_df, width="stretch")


st.subheader("✏️ Edit or Delete Application")

if len(df) > 0:
    selected_id = st.selectbox(
        "Select Application",
        df["id"],
        format_func=lambda x: f"ID {x} - {df[df['id']==x]['company'].values[0]}"
    )

    selected = df[df["id"] == selected_id].iloc[0]

    # -------- UPDATE FORM --------
    with st.form("edit_form", clear_on_submit=True):
        updated_status = st.selectbox(
            "Update status",
            STATUS_OPTIONS,
            index=STATUS_OPTIONS.index(selected["status"])
        )

        updated_follow_up = st.date_input(
            "Update Follow-Up Date",
            value=pd.to_datetime(selected["follow_up_date"]).date()
            if selected["follow_up_date"] else datetime.today().date()
        )

        updated_notes = st.text_area(
            "Update notes",
            value=selected["notes"]
        )

        update_clicked = st.form_submit_button("Update")

        if update_clicked:
            update_application(
                selected_id,
                updated_status,
                updated_follow_up.isoformat(),
                updated_notes
            )
            st.success("Updated successfully")
            st.rerun()

    # -------- DELETE BUTTON --------
    st.markdown("---")

    if st.button("🗑️ Delete Application", type="secondary"):
        delete_application(selected_id)
        st.warning("Application deleted")
        st.rerun()



if "email_sent" not in st.session_state:
    st.session_state["email_sent"] = False

st.subheader("⏰ Follow-Up Alerts")

today = pd.Timestamp(datetime.today().date())
df["follow_up_date"] = pd.to_datetime(df["follow_up_date"], errors="coerce")

overdue = df[df["follow_up_date"] < today]
today_due = df[df["follow_up_date"] == today]

if not today_due.empty:
    st.warning("⏰ Follow-ups due today")
    st.dataframe(today_due)

if overdue.empty and today_due.empty:
    st.success("✅ No follow-ups pending")

if not overdue.empty or not today_due.empty:
    message = ""

    if not today_due.empty:
        if all(col in today_due.columns for col in ["company", "position"]):
            pretty_df = today_due.rename(columns={
                "company": "Company",
                "position": "Position"
            })

            message += pretty_df[["Company", "Position"]].to_string(index=False)


    if message.strip() and not st.session_state["email_sent"]:
        send_email_alert("📌 Job Follow-Up Reminder", message)
        st.session_state["email_sent"] = True

