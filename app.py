import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from utils.integrations import call_sagemaker_endpoint, publish_sns_notification, log_to_wandb
from datetime import datetime, date
from utils import db  # add this import
from utils.mock_model import score_punch

# Load sample employees
EMPLOYEE_DATA = "data/sample_employees.csv"
employees = pd.read_csv(EMPLOYEE_DATA)

st.set_page_config(page_title="Amazon T&A AI Demo", layout="wide")

st.title("⏱️ Amazon MyTime / AtoZ AI Demo")
st.caption("Senior Program Manager Demo · Automating Punches, Scheduling & Notifications")


# -------------------------------
# Employee Kiosk
def employee_kiosk():
    st.subheader("👤 Employee Kiosk – Punch In/Out")

    employee = st.selectbox("Select Employee", employees["name"].tolist())
    punch_type = st.radio("Punch Type", ["Punch In", "Punch Out"])

    # initialize session_state
    if "punch_date" not in st.session_state:
        st.session_state["punch_date"] = date.today()
    if "punch_time" not in st.session_state:
        st.session_state["punch_time"] = datetime.now().time()

    punch_date = st.date_input("Punch Date", st.session_state["punch_date"], key="punch_date")
    punch_time = st.time_input("Punch Time", st.session_state["punch_time"], key="punch_time")

    if st.button("Submit Punch"):
        punch_datetime = datetime.combine(punch_date, punch_time)

        # map to "IN" or "OUT"
        punch_map = {"Punch In": "IN", "Punch Out": "OUT"}
        punch_code = punch_map[punch_type]

        score, reason = score_punch(employee, punch_code, punch_datetime)
        db.add_punch(employee, punch_type, punch_datetime, score, reason)

        st.success(f"✅ Recorded Punch for {employee} at {punch_datetime.strftime('%Y-%m-%d %H:%M:%S')}")
        st.metric("Anomaly Score", score)
        st.write("Reason:", reason)

    st.write("📜 Punch History")
    history = db.get_punches(employee)
    st.dataframe(history)



# -------------------------------
# Scheduler
# -------------------------------
def scheduler():
    st.subheader("📅 Scheduler – Generate Weekly Schedule")

    employees = db.get_employees()  # from your CSV or DB
    num_days = 7
    days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

    if st.button("Generate Schedule"):
        # Define standard shifts
        shifts = [
            ("Morning", "09:00", "17:00"),
            ("Afternoon", "13:00", "21:00"),
            ("Night", "21:00", "05:00")
        ]

        # Create schedule
        schedule_data = []
        for emp in employees["name"]:
            for i, day in enumerate(days):
                shift = shifts[np.random.randint(0, len(shifts))]
                schedule_data.append({
                    "Employee": emp,
                    "Day": day,
                    "Shift": shift[0],
                    "Start": shift[1],
                    "End": shift[2],
                })

        schedule_df = pd.DataFrame(schedule_data)

        # Save to DB (or CSV for now)
        db.save_schedule(schedule_df)

        st.success("✅ Weekly Schedule Generated and Saved!")
        st.dataframe(schedule_df)

        # Coverage chart
        coverage = schedule_df.groupby("Day").size()
        st.bar_chart(coverage)
    else:
        # Load last saved schedule
        schedule_df = db.get_schedule()
        if not schedule_df.empty:
            st.info("📂 Loaded existing schedule")
            st.dataframe(schedule_df)


# -------------------------------
# Manager Console
# -------------------------------
def manager_console():
    st.subheader("🛠️ Manager Console – Real-time Alerts")
    
    punches = db.get_punches()
    alerts = []

    for employee in db.get_employees()["name"]:
        emp_punches = punches[punches["employee"] == employee]
        if emp_punches.empty:
            alerts.append(f"{employee} – No-show")
        else:
            last_punch = emp_punches.iloc[-1]
            alerts.append(f"{employee} – {last_punch['reason']}")

    for alert in alerts:
        st.write(alert)

    # Generate unique filename with timestamp
    timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"weekly-report_{timestamp_str}.csv"

    # Save file locally as well
    punches.to_csv(f"data/{filename}", index=False)

    # Streamlit download button
    st.download_button(
        "Download Weekly Report",
        punches.to_csv(index=False),
        file_name=filename
    )


def schedule_report():
    """Generate a simple CSV report for managers"""
    return pd.DataFrame({
        "Employee": employees["name"].head(5),
        "Hours Worked": np.random.randint(30, 45, 5),
        "Overtime Risk": np.random.choice(["Low", "Medium", "High"], 5)
    })


# -------------------------------
# MLOps
# -------------------------------
def mlops():
    st.subheader("📊 MLOps Dashboard")

    punches = db.get_punches()
    
    if punches.empty:
        st.info("No punch data available yet.")
        return

    # Convert score column to numeric if not already
    punches['score'] = pd.to_numeric(punches['score'], errors='coerce')

    # Calculate metrics
    total = len(punches)
    # For demo: consider any score > 0.5 as "anomaly"
    predicted_anomaly = punches['score'] > 0.5
    actual_anomaly = punches['reason'].str.contains("Late|Early|Overtime", na=False)

    accuracy = round((predicted_anomaly == actual_anomaly).mean(), 2)
    precision = round(((predicted_anomaly & actual_anomaly).sum() / max(predicted_anomaly.sum(),1)), 2)
    recall = round(((predicted_anomaly & actual_anomaly).sum() / max(actual_anomaly.sum(),1)), 2)

    metrics = {
        "accuracy": accuracy,
        "precision": precision,
        "recall": recall
    }

    st.json(metrics)

    if st.button("Log Metrics to W&B (mock)"):
        log_to_wandb(metrics)
        st.success("Metrics logged to W&B mock.")



# -------------------------------
# Architecture
# -------------------------------
def architecture():
    st.subheader("🗂️ System Architecture")

    st.markdown("""
    **Event Flow:**
    1. **Employees punch in/out → EventBridge**  
       Captures punch events from employees and sends them as events into AWS (EventBridge as a traffic controller for events.).

    2. **EventBridge → AWS Lambda**  
       Triggers serverless functions (Lambda) whenever a new punch event arrives.

    3. **Lambda → SageMaker for anomaly detection**  
       Lambda invokes a machine learning model in SageMaker to check if the punch is late, early, or normal.

    4. **Results stored in DynamoDB, S3**  
       Stores structured data (like scores and reasons) in DynamoDB and raw logs/files in S3.

    5. **Notifications via SNS**  
       Sends real-time alerts (SMS, email, or push) to managers or employees based on punch anomalies.

    6. **Manager dashboards pull insights**  
       Dashboards (like this Streamlit app) query the database to show reports, metrics, and employee alerts.
    """)


# -------------------------------
# Requirements
# -------------------------------
def requirements():
    st.subheader("✅ Requirements & KPIs")

    st.markdown("""
    **Functional Requirements**
    - Punch anomaly detection
    - Personalized scheduling
    - Real-time notifications

    **Non-Functional Requirements**
    - Scalability on AWS
    - Data privacy (GDPR/PDPL compliance)
    - Audit logs

    **KPIs**
    - Improve employee experience by **20%**
    - Improve manager productivity by **35%**
    """)


# -------------------------------
# Tab Navigation
# -------------------------------
tabs = {
    "Employee Kiosk": employee_kiosk,
    "Scheduler": scheduler,
    "Manager Console": manager_console,
    "MLOps": mlops,
    "Architecture": architecture,
    "Requirements": requirements,
}

selection = st.sidebar.radio("Navigate", list(tabs.keys()))
tabs[selection]()
