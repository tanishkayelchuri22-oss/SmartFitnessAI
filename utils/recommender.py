
from datetime import date, timedelta
from collections import Counter


def generate_history_recommendations(
    workout_history,
    fitness_goal="General Fitness",
    fitness_level="Beginner",
    preferred_duration=30
):
    """
    Generate personalized fitness recommendations
    using workout history and saved fitness preferences.
    """

    recommendations = []

    # Fitness profile recommendations
    recommendations.append(
        f"Your current fitness goal is {fitness_goal}. "
        f"Your recommendations are tailored for a {fitness_level.lower()} level."
    )

    recommendations.append(
        f"Your preferred workout duration is "
        f"{preferred_duration} minutes per session."
    )

    # Recommendations when there is no workout history
    if not workout_history:
        recommendations.extend([
            "Start by recording your first workout.",
            "Try a combination of cardio, strength and flexibility exercises.",
            "Maintain a consistent weekly workout routine."
        ])

        if fitness_goal == "Weight Loss":
            recommendations.append(
                "Start with beginner-friendly cardio activities such as walking."
            )

        elif fitness_goal == "Muscle Gain":
            recommendations.append(
                "Include appropriate strength-training exercises in your routine."
            )

        elif fitness_goal == "Flexibility":
            recommendations.append(
                "Include stretching and yoga sessions in your weekly routine."
            )

        elif fitness_goal == "Improve Endurance":
            recommendations.append(
                "Gradually increase your cardio activity and workout duration."
            )

        return recommendations

    today = date.today()
    category_counts = Counter()
    recent_categories = set()

    total_workouts = len(workout_history)
    total_duration = 0
    total_calories = 0

    for row in workout_history:

        workout_date, workout, category, duration, weight, calories = row

        category_counts[str(category)] += 1

        total_duration += float(duration or 0)
        total_calories += float(calories or 0)

        try:
            record_date = date.fromisoformat(str(workout_date)[:10])

            if record_date >= today - timedelta(days=14):
                recent_categories.add(str(category))

        except (ValueError, TypeError):
            continue

    average_duration = total_duration / total_workouts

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

    # Goal-based recommendations
    if fitness_goal == "Weight Loss":
        recommendations.append(
            "Include regular cardio activities and maintain a consistent routine."
        )

    elif fitness_goal == "Muscle Gain":
        recommendations.append(
            "Include strength-training sessions and allow adequate recovery."
        )

    elif fitness_goal == "Flexibility":
        recommendations.append(
            "Include regular stretching and yoga sessions."
        )

    elif fitness_goal == "Improve Endurance":
        recommendations.append(
            "Gradually build your endurance through consistent cardio activities."
        )

    else:
        recommendations.append(
            "Maintain a balanced combination of cardio, strength and flexibility exercises."
        )

    # Fitness-level recommendations
    if fitness_level == "Beginner":
        recommendations.append(
            "Focus on proper exercise technique and gradually build your routine."
        )

    elif fitness_level == "Intermediate":
        recommendations.append(
            "Consider gradually increasing workout intensity while maintaining recovery."
        )

    elif fitness_level == "Advanced":
        recommendations.append(
            "Maintain a structured training routine with appropriate recovery periods."
        )

    # Workout duration recommendations
    if average_duration < preferred_duration:
        recommendations.append(
            "Your average workout duration is below your preferred duration. "
            "Gradually work towards your planned session length."
        )

    elif average_duration > preferred_duration:
        recommendations.append(
            "Your average workout duration exceeds your preference. "
            "Adjust sessions according to your recovery and schedule."
        )

    else:
        recommendations.append(
            "Your average workout duration matches your preferred session length."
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

    # Most frequent category
    if category_counts:

        most_common = category_counts.most_common(1)[0][0]

        recommendations.append(
            f"Your most frequently performed category is {most_common}. "
            "Consider maintaining variety in your training."
        )

    return recommendations

