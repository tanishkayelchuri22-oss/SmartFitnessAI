from datetime import datetime, timedelta


def generate_workout_reminder(
    workout_history,
    fitness_goal="General Fitness",
    preferred_time="Morning",
    reminder_enabled=True
):
    today = datetime.now().date()

    if not reminder_enabled:
        return {
            "enabled": False,
            "status": "Reminders Disabled",
            "message": "Workout reminders are currently disabled."
        }

    today_workouts = []

    for row in workout_history:
        try:
            workout_date = datetime.strptime(
                str(row[0])[:10], "%Y-%m-%d"
            ).date()

            if workout_date == today:
                today_workouts.append(row)

        except (ValueError, TypeError, IndexError):
            continue

    if today_workouts:
        status = "Workout Completed"
        message = (
            "Great work! You have already recorded a workout today. "
            "Remember to recover and stay hydrated."
        )

    else:
        recent_dates = set()

        for row in workout_history:
            try:
                workout_date = datetime.strptime(
                    str(row[0])[:10], "%Y-%m-%d"
                ).date()

                if 0 <= (today - workout_date).days <= 6:
                    recent_dates.add(workout_date)

            except (ValueError, TypeError, IndexError):
                continue

        if recent_dates:
            status = "Workout Reminder"
            message = (
                f"Keep moving towards your {fitness_goal} goal! "
                "You have not recorded a workout today. "
                "Consider completing a comfortable session."
            )
        else:
            status = "Consistency Reminder"
            message = (
                "Ready to restart your fitness routine? "
                "Begin with a short and comfortable workout."
            )

    return {
        "enabled": True,
        "status": status,
        "preferred_time": preferred_time,
        "message": message,
        "today_completed": bool(today_workouts)
    }
