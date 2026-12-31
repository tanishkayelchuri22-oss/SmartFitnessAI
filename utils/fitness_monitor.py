from datetime import datetime, timedelta


def monitor_fitness_consistency(workout_history):

    today = datetime.now().date()

    last_7_days = today - timedelta(days=6)
    last_14_days = today - timedelta(days=13)

    recent_workouts = []
    previous_workouts = []
    workout_dates = set()

    for row in workout_history:

        try:
            workout_date = datetime.strptime(
                str(row[0])[:10], "%Y-%m-%d"
            ).date()

            if last_7_days <= workout_date <= today:
                recent_workouts.append(row)
                workout_dates.add(workout_date)

            elif last_14_days <= workout_date < last_7_days:
                previous_workouts.append(row)

        except (ValueError, TypeError, IndexError):
            continue

    recent_count = len(recent_workouts)
    previous_count = len(previous_workouts)

    active_days = len(workout_dates)

    if workout_dates:
        latest_workout = max(workout_dates)
        days_since_last_workout = (today - latest_workout).days
    else:
        days_since_last_workout = None

    if recent_count == 0:

        risk_level = "Low Activity"
        consistency_status = "Inactive"

        alert = (
            "No workouts were recorded in the last 7 days. "
            "Consider restarting with light activity."
        )

        recommendation = (
            "Begin with short, comfortable sessions and gradually "
            "rebuild your routine."
        )

    elif recent_count >= 7:

        risk_level = "High Activity"
        consistency_status = "Very Frequent"

        alert = (
            "You have recorded many workouts recently. "
            "Make sure you allow enough recovery time."
        )

        recommendation = (
            "Consider including rest or gentle recovery days."
        )

    elif recent_count >= 3:

        risk_level = "Normal"
        consistency_status = "Consistent"

        alert = (
            "Your recent workout frequency looks consistent."
        )

        recommendation = (
            "Continue your routine while maintaining adequate recovery."
        )

    else:

        risk_level = "Moderate"
        consistency_status = "Needs Improvement"

        alert = (
            "Your recent workout frequency is relatively low."
        )

        recommendation = (
            "Try gradually increasing your weekly activity."
        )

    if previous_count > 0 and recent_count < previous_count:
        trend = "Declining"

    elif recent_count > previous_count:
        trend = "Improving"

    else:
        trend = "Stable"

    return {
        "risk_level": risk_level,
        "consistency_status": consistency_status,
        "recent_workouts": recent_count,
        "previous_workouts": previous_count,
        "active_days": active_days,
        "days_since_last_workout": days_since_last_workout,
        "trend": trend,
        "alert": alert,
        "recommendation": recommendation
    }
