
from collections import defaultdict


def calculate_fitness_analytics(workout_history):
    """
    Calculate fitness analytics from saved workout records.

    Expected record format:
    date, workout, category, duration, weight, calories
    """

    total_workouts = len(workout_history)

    total_calories = 0.0
    total_duration = 0.0

    category_counts = defaultdict(int)
    daily_workouts = defaultdict(int)
    daily_calories = defaultdict(float)

    for row in workout_history:

        date, workout, category, duration, weight, calories = row

        duration = float(duration or 0)
        calories = float(calories or 0)

        total_calories += calories
        total_duration += duration

        category_counts[category] += 1

        # Extract date from the saved timestamp
        workout_date = str(date)[:10]

        daily_workouts[workout_date] += 1
        daily_calories[workout_date] += calories

    average_calories = (
        total_calories / total_workouts
        if total_workouts > 0 else 0
    )

    return {
        "total_workouts": total_workouts,
        "total_calories": round(total_calories, 2),
        "total_duration": round(total_duration, 2),
        "average_calories": round(average_calories, 2),
        "category_counts": dict(category_counts),
        "daily_workouts": dict(sorted(daily_workouts.items())),
        "daily_calories": dict(sorted(daily_calories.items()))
    }
