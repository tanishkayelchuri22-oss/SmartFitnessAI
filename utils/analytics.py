
from collections import defaultdict
from datetime import date, timedelta


def calculate_fitness_analytics(workout_history):
    """
    Calculate fitness analytics and smart progress insights
    from saved workout records.
    """

    total_workouts = len(workout_history)

    total_calories = 0.0
    total_duration = 0.0

    category_counts = defaultdict(int)
    daily_workouts = defaultdict(int)
    daily_calories = defaultdict(float)

    for row in workout_history:

        workout_date, workout, category, duration, weight, calories = row

        duration = float(duration or 0)
        calories = float(calories or 0)

        total_calories += calories
        total_duration += duration

        category_counts[str(category)] += 1

        workout_day = str(workout_date)[:10]

        daily_workouts[workout_day] += 1
        daily_calories[workout_day] += calories

    average_calories = (
        total_calories / total_workouts
        if total_workouts > 0 else 0
    )

    average_duration = (
        total_duration / total_workouts
        if total_workouts > 0 else 0
    )

    # Most frequently performed category
    most_common_category = (
        max(category_counts, key=category_counts.get)
        if category_counts else "Not available"
    )

    # Calculate recent 7-day and previous 7-day activity
    today = date.today()
    recent_start = today - timedelta(days=6)
    previous_start = today - timedelta(days=13)
    previous_end = today - timedelta(days=7)

    recent_workouts = 0
    previous_workouts = 0

    recent_calories = 0.0
    previous_calories = 0.0

    recent_duration = 0.0
    previous_duration = 0.0

    for row in workout_history:

        try:
            workout_day = date.fromisoformat(str(row[0])[:10])
        except (ValueError, TypeError):
            continue

        duration = float(row[3] or 0)
        calories = float(row[5] or 0)

        if recent_start <= workout_day <= today:

            recent_workouts += 1
            recent_calories += calories
            recent_duration += duration

        elif previous_start <= workout_day <= previous_end:

            previous_workouts += 1
            previous_calories += calories
            previous_duration += duration

    def calculate_change(current, previous):

        if previous == 0:
            return None

        return round(
            ((current - previous) / previous) * 100, 1
        )

    insights = {
        "workout_change": calculate_change(
            recent_workouts, previous_workouts
        ),
        "calorie_change": calculate_change(
            recent_calories, previous_calories
        ),
        "duration_change": calculate_change(
            recent_duration, previous_duration
        ),
        "most_common_category": most_common_category,
        "recent_workouts": recent_workouts,
        "previous_workouts": previous_workouts,
        "recent_calories": round(recent_calories, 2),
        "previous_calories": round(previous_calories, 2),
        "recent_duration": round(recent_duration, 2),
        "previous_duration": round(previous_duration, 2)
    }

    return {
        "total_workouts": total_workouts,
        "total_calories": round(total_calories, 2),
        "total_duration": round(total_duration, 2),
        "average_calories": round(average_calories, 2),
        "average_duration": round(average_duration, 2),
        "category_counts": dict(category_counts),
        "daily_workouts": dict(sorted(daily_workouts.items())),
        "daily_calories": dict(sorted(daily_calories.items())),
        "insights": insights
    }

