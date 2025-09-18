from utils import db
from datetime import datetime

def score_punch(employee, punch_type, punch_time):
    """
    Calculate anomaly score for a punch based on schedule.
    Returns: (score, reason)
    """
    day = punch_time.strftime("%a")  # e.g., "Mon"
    schedule = db.get_schedule_for(employee, day)

    if not schedule:
        return 0.2, "No Schedule Found"

    # Convert schedule times to datetime for today
    start = datetime.strptime(schedule["Start"], "%H:%M").replace(
        year=punch_time.year, month=punch_time.month, day=punch_time.day
    )
    end = datetime.strptime(schedule["End"], "%H:%M").replace(
        year=punch_time.year, month=punch_time.month, day=punch_time.day
    )

    # Normalize punch_type to IN / OUT
    punch_type = punch_type.strip().lower()
    if punch_type in ["punch in", "in"]:
        punch_type = "IN"
    elif punch_type in ["punch out", "out"]:
        punch_type = "OUT"
    else:
        return 0.5, "Unknown Punch Type"

    if punch_type == "IN":
        if punch_time > start:
            minutes_late = int((punch_time - start).total_seconds() // 60)
            return 0.9, f"Late Punch In by {minutes_late} min (scheduled {start.strftime('%H:%M')})"
        else:
            minutes_early = int((start - punch_time).total_seconds() // 60)
            return 0.1, f"On-time Punch In (early by {minutes_early} min)"

    elif punch_type == "OUT":
        if punch_time < end:
            minutes_early = int((end - punch_time).total_seconds() // 60)
            return 0.8, f"Early Punch Out by {minutes_early} min (scheduled {end.strftime('%H:%M')})"
        elif punch_time > end:
            minutes_overtime = int((punch_time - end).total_seconds() // 60)
            return 0.7, f"Overtime Punch Out by {minutes_overtime} min (scheduled {end.strftime('%H:%M')})"
        else:
            return 0.1, "On-time Punch Out"

    return 0.5, "Unknown Condition"
