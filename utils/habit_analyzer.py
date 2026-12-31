
from collections import Counter, defaultdict
from datetime import datetime, timedelta


def analyze_fitness_habits(workout_history):
    """
    Analyze workout patterns and identify fitness habits
    using the user's saved workout history.
    """

    today = datetime.now().date()
    start_date = today - timedelta(days=27)

    daily_workouts = defaultdict(int)
    weekday_workouts = Counter()
    category_counts = Counter()

    total_workouts = 0
    total_duration = 0.0

    for row in workout_history:
        try:
            workout_date = datetime.strptime(
                str(row[0])[:10], "%Y-%m-%d"
            ).date()

            if start_date <= workout_date <= today:

                total_workouts += 1
                daily_workouts[workout_date] += 1
                weekday_workouts[
                    workout_date.strftime("%A")
                ] += 1

                category_counts[str(row[2])] += 1
                total_duration += float(row[3] or 0)

        except (ValueError, TypeError, IndexError):
            continue

    if total_workouts == 0:
        return {
            "total_workouts": 0,
            "most_active_day": "Not available",
            "least_active_day": "Not available",
            "active_days": 0,
            "consistency": 0,
            "average_duration": 0,
            "favorite_category": "Not available",
            "habit_level": "No Data",
            "insights": [
                "Save some workouts to start analyzing your fitness habits."
            ],
            "suggestions": [
                "Begin with manageable workouts and gradually build consistency."
            ]
        }

    # Count days with at least one workout
    active_days = len(daily_workouts)

    # Find the most and least active weekdays
    all_weekdays = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    weekday_counts = {
        day: weekday_workouts.get(day, 0)
        for day in all_weekdays
    }

    most_active_day = max(
        weekday_counts, key=weekday_counts.get
    )

    active_weekdays = {
        day: count
        for day, count in weekday_counts.items()
        if count > 0
    }

    least_active_day = (
        min(active_weekdays, key=active_weekdays.get)
        if active_weekdays
        else "Not available"
    )

    consistency = round((active_days / 28) * 100, 1)

    average_duration = round(
        total_duration / total_workouts, 1
    )

    favorite_category = category_counts.most_common(1)[0][0]

    # Habit classification
    if consistency >= 70:
        habit_level = "Highly Consistent"
    elif consistency >= 40:
        habit_level = "Moderately Consistent"
    else:
        habit_level = "Needs Improvement"

    insights = [
        f"Your most active workout day is {most_active_day}.",
        f"You recorded workouts on {active_days} of the last 28 days.",
        f"Your average workout duration is {average_duration} minutes.",
        f"Your most frequently performed category is {favorite_category}."
    ]

    suggestions = []

    if consistency < 40:
        suggestions.append(
            "Try scheduling workouts on specific days to improve consistency."
        )
    else:
        suggestions.append(
            "Keep maintaining your regular workout routine."
        )

    if active_days < 8:
        suggestions.append(
            "Start with two manageable workout days each week."
        )

    if average_duration < 20:
        suggestions.append(
            "Gradually increase workout duration when comfortable."
        )

    if len(category_counts) == 1:
        suggestions.append(
            "Consider including different workout categories for variety."
        )

    if not suggestions:
        suggestions.append(
            "Continue monitoring your progress and maintain a balanced routine."
        )

    return {
        "total_workouts": total_workouts,
        "most_active_day": most_active_day,
        "least_active_day": least_active_day,
        "active_days": active_days,
        "consistency": consistency,
        "average_duration": average_duration,
        "favorite_category": favorite_category,
        "habit_level": habit_level,
        "insights": insights,
        "suggestions": suggestions
    }

