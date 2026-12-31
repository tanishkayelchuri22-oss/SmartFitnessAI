
from datetime import date, timedelta
from collections import defaultdict


def generate_fitness_report(workout_history, period="Weekly"):
    """
    Generate weekly or monthly fitness progress reports.
    """

    today = date.today()

    if period == "Weekly":
        start_date = today - timedelta(days=6)

    elif period == "Monthly":
        start_date = today - timedelta(days=29)

    else:
        raise ValueError("Period must be Weekly or Monthly.")

    filtered_records = []

    for row in workout_history:

        try:
            workout_date = date.fromisoformat(str(row[0])[:10])

            if start_date <= workout_date <= today:
                filtered_records.append(row)

        except (ValueError, TypeError):
            continue

    total_workouts = len(filtered_records)

    total_calories = sum(
        float(row[5] or 0) for row in filtered_records
    )

    total_duration = sum(
        float(row[3] or 0) for row in filtered_records
    )

    categories = defaultdict(int)

    for row in filtered_records:
        categories[row[2]] += 1

    average_duration = (
        total_duration / total_workouts
        if total_workouts else 0
    )

    average_calories = (
        total_calories / total_workouts
        if total_workouts else 0
    )

    return {
        "period": period,
        "start_date": str(start_date),
        "end_date": str(today),
        "total_workouts": total_workouts,
        "total_calories": round(total_calories, 2),
        "total_duration": round(total_duration, 2),
        "average_duration": round(average_duration, 2),
        "average_calories": round(average_calories, 2),
        "categories": dict(categories)
    }

