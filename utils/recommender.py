
from datetime import date, timedelta
from collections import Counter


def generate_history_recommendations(workout_history):
    """
    Generate personalized fitness recommendations
    using the user's saved workout history.
    """

    recommendations = []

    if not workout_history:
        return [
            "Start by recording your first workout.",
            "Try a combination of cardio, strength and flexibility exercises.",
            "Maintain a consistent weekly workout routine."
        ]

    today = date.today()
    category_counts = Counter()
    recent_categories = set()

    total_workouts = len(workout_history)

    for row in workout_history:
        workout_date, workout, category, duration, weight, calories = row

        category_counts[str(category)] += 1

        try:
            record_date = date.fromisoformat(str(workout_date)[:10])

            if record_date >= today - timedelta(days=14):
                recent_categories.add(str(category))

        except (ValueError, TypeError):
            continue

    # Workout consistency
    if total_workouts < 3:
        recommendations.append(
            "Build consistency by scheduling more regular workouts."
        )
    else:
        recommendations.append(
            "Great progress! Continue maintaining your workout routine."
        )

    # Workout variety
    if len(category_counts) == 1:
        recommendations.append(
            "Your workouts currently focus on one category. "
            "Consider adding different exercise categories."
        )
    elif len(category_counts) >= 3:
        recommendations.append(
            "Good workout variety! Continue balancing different exercise categories."
        )

    # Identify less-practised categories
    suggested_categories = [
        "Cardio",
        "Strength",
        "Stretching",
        "Yoga"
    ]

    missing_categories = [
        category for category in suggested_categories
        if category not in recent_categories
    ]

    if missing_categories:
        recommendations.append(
            "Consider adding one of these categories to your routine: "
            + ", ".join(missing_categories[:3]) + "."
        )

    # Identify most frequent category
    if category_counts:
        most_common = category_counts.most_common(1)[0][0]

        recommendations.append(
            f"Your most frequently performed category is {most_common}. "
            "Consider maintaining variety in your training."
        )

    return recommendations
