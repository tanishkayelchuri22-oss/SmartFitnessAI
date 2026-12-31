
from datetime import date, timedelta


def calculate_workout_streak(workout_history):
    if not workout_history:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "active_days": 0,
            "last_workout_date": None
        }

    workout_dates = set()

    for row in workout_history:
        try:
            workout_date = date.fromisoformat(str(row[0])[:10])
            workout_dates.add(workout_date)
        except (ValueError, TypeError):
            continue

    if not workout_dates:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "active_days": 0,
            "last_workout_date": None
        }

    sorted_dates = sorted(workout_dates)

    longest_streak = 1
    streak = 1

    for i in range(1, len(sorted_dates)):
        if sorted_dates[i] == sorted_dates[i - 1] + timedelta(days=1):
            streak += 1
        else:
            streak = 1

        longest_streak = max(longest_streak, streak)

    today = date.today()
    latest_date = sorted_dates[-1]

    if latest_date == today:
        current_streak = 1
    elif latest_date == today - timedelta(days=1):
        current_streak = 1
    else:
        current_streak = 0

    if current_streak:
        check_date = latest_date - timedelta(days=1)

        while check_date in workout_dates:
            current_streak += 1
            check_date -= timedelta(days=1)

    return {
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": len(workout_dates),
        "last_workout_date": str(latest_date)
    }

