import pandas as pd
from datetime import datetime
import os

DATA_DIR = "data"
DB_FILE = os.path.join(DATA_DIR, "punches.csv")
EMPLOYEE_FILE = os.path.join(DATA_DIR, "sample_employees.csv")
SCHEDULE_FILE = os.path.join(DATA_DIR, "schedule.csv")

# Ensure data folder & punches file exist
os.makedirs(DATA_DIR, exist_ok=True)
if not os.path.exists(DB_FILE):
    pd.DataFrame(
        columns=["employee", "punch_type", "punch_time", "timestamp", "score", "reason"]
    ).to_csv(DB_FILE, index=False)

def add_punch(employee, punch_type, punch_datetime, score=None, reason=None):
    df = pd.read_csv(DB_FILE)
    new_row = {
        "employee": employee,
        "punch_type": punch_type,
        "punch_time": punch_datetime.strftime("%Y-%m-%d %H:%M:%S"),
        "timestamp": datetime.now().isoformat(),
        "score": score,
        "reason": reason
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(DB_FILE, index=False)

def get_punches(employee=None):
    df = pd.read_csv(DB_FILE, parse_dates=["punch_time"])
    if employee:
        df = df[df["employee"] == employee]
    return df.sort_values("punch_time")

def get_employees():
    if os.path.exists(EMPLOYEE_FILE):
        return pd.read_csv(EMPLOYEE_FILE)
    else:
        return pd.DataFrame(columns=["id","name","department"])

def get_schedule():
    if os.path.exists(SCHEDULE_FILE):
        return pd.read_csv(SCHEDULE_FILE)
    else:
        return pd.DataFrame(columns=["Employee","Day","Shift","Start","End"])

def save_schedule(schedule_df: pd.DataFrame):
    os.makedirs(DATA_DIR, exist_ok=True)
    schedule_df.to_csv(SCHEDULE_FILE, index=False)

def get_schedule_for(employee: str, day: str):
    df = get_schedule()
    if df.empty:
        return None
    match = df[(df["Employee"] == employee) & (df["Day"] == day)]
    if match.empty:
        return None
    return match.iloc[0].to_dict()
