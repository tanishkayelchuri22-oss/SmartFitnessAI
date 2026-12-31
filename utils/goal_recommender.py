
from datetime import datetime, timedelta


def recommend_weekly_goals(
    workout_history,
    fitness_goal="General Fitness",
    fitness_level="Beginner",
    preferred_duration=30
):
    """
    Recommend realistic weekly fitness targets using
    workout history and saved fitness profile.
    """

    today = datetime.now().date()
    recent_start = today - timedelta(days=28)

    recent_workouts = []

    for row in workout_history:
        try:
            workout_date = datetime.strptime(
                str(row[0])[:10], "%Y-%m-%d"
            ).date()

            if recent_start <= workout_date <= today:
                recent_workouts.append(row)

        except (ValueError, TypeError):
            continue

    if not recent_workouts:
        workouts_target = 3
        duration_target = preferred_duration * 3
        calories_target = 600

    else:
        weekly_workouts = len(recent_workouts) / 4

        weekly_duration = sum(
            float(row[3] or 0) for row in recent_workouts
        ) / 4

        weekly_calories = sum(
            float(row[5] or 0) for row in recent_workouts
        ) / 4

        workouts_target = round(weekly_workouts)
        workouts_target = max(2, min(workouts_target, 6))

        duration_target = round(weekly_duration / 15) * 15
        duration_target = max(
            preferred_duration * 2,
            min(duration_target, 600)
        )

        calories_target = round(weekly_calories / 50) * 50
        calories_target = max(300, min(calories_target, 5000))

    if fitness_level == "Beginner":
        workouts_target = min(workouts_target, 4)

    elif fitness_level == "Advanced":
        workouts_target = min(workouts_target + 1, 6)

    # Goal-based guidance
    goal_tips = {
        "Weight Loss": (
            "Focus on consistent workouts and gradually increase "
            "weekly activity."
        ),

        "Muscle Gain": (
            "Prioritize regular strength-training sessions and "
            "allow enough recovery."
        ),

        "General Fitness": (
            "Maintain a balanced routine with different workout types."
        ),

        "Flexibility": (
            "Include regular stretching, yoga and mobility sessions."
        ),

        "Improve Endurance": (
            "Focus on cardiovascular activities such as brisk walking, "
            "jogging, cycling and swimming. Gradually increase workout "
            "duration and intensity while allowing sufficient recovery."
        )
    }

    # Endurance-specific weekly targets
    if fitness_goal == "Improve Endurance":
        workouts_target = max(3, workouts_target)
        workouts_target = min(workouts_target, 5)

        duration_target = max(
            duration_target,
            preferred_duration * workouts_target
        )

        duration_target = min(duration_target, 600)

        calories_target = max(calories_target, 750)

    consistency_target = min(workouts_target, 7)

    return {
        "workouts_target": workouts_target,
        "calories_target": calories_target,
        "duration_target": duration_target,
        "consistency_target": consistency_target,
        "goal_tip": goal_tips.get(
            fitness_goal,
            "Build a balanced and consistent workout routine."
        )
    }

    }
