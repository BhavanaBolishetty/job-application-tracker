#  Job Application Tracker

A simple and practical **Job Application Tracker** built with **Streamlit + SQLite** to help students and job seekers manage their applications efficiently.

---

##  Features

- Add new job applications
- Track company, role, status, dates, and notes
- Filter applications by status
- Sort by applied date, follow-up date, company, or status
- Update application status, notes, and follow-up dates
- Delete applications
- Follow-up reminders with email alerts
- Persistent storage using SQLite

---

##  Tech Stack

- **Python**
- **Streamlit**
- **SQLite**
- **Pandas**
- **SMTP (Email Alerts)**

---

##  Project Structure

```
job-app-tracker/
│
├── tracker.py
├── requirements.txt
├── README.md
├── data/
│ └── job_tracker.db

```

##  Installation & Run
```
1. Clone repository
   
git clone https://github.com/BhavanaBolishetty/job-application-tracker.git
cd job-app-tracker

2. Create virtual environment
   
python -m venv venv
venv\Scripts\activate   # Windows

3️. Install dependencies

pip install -r requirements.txt

4️. Run the app

streamlit run tracker.py

```
📧 Email Alerts

The app sends follow-up reminders via email for due applications.

⚠️ Configure your own email and app password before running.
