
from datetime import datetime, timedelta


def generate_weekly_challenges(
    workout_history,
    fitness_goal="General Fitness",
    fitness_level="Beginner"
):

    today = datetime.now().date()
    week_start = today - timedelta(days=today.weekday())

    weekly_workouts = 0
    weekly_calories = 0.0
    weekly_duration = 0.0

    for row in workout_history:
        try:
            workout_date = datetime.strptime(
                str(row[0])[:10], "%Y-%m-%d"
            ).date()

            if week_start <= workout_date <= today:
                weekly_workouts += 1
                weekly_duration += float(row[3] or 0)

                # Correct database index for calories
                weekly_calories += float(row[5] or 0)

        except (ValueError, TypeError, IndexError):
            continue

    level_targets = {
        "Beginner": {
            "workouts": 3,
            "calories": 300,
            "duration": 90
        },
        "Intermediate": {
            "workouts": 4,
            "calories": 500,
            "duration": 150
        },
        "Advanced": {
            "workouts": 5,
            "calories": 700,
            "duration": 210
        }
    }

    targets = dict(
        level_targets.get(
            fitness_level,
            level_targets["Beginner"]
        )
    )

    if fitness_goal == "Weight Loss":
        targets["calories"] += 100

    elif fitness_goal == "Muscle Gain":
        targets["duration"] += 30

    challenges = [
        {
            "name": "Weekly Workout Challenge",
            "current": weekly_workouts,
            "target": targets["workouts"],
            "unit": "workouts"
        },
        {
            "name": "Weekly Calorie Challenge",
            "current": round(weekly_calories, 1),
            "target": targets["calories"],
            "unit": "calories"
        },
        {
            "name": "Weekly Exercise Duration Challenge",
            "current": round(weekly_duration, 1),
            "target": targets["duration"],
            "unit": "minutes"
        }
    ]

    for challenge in challenges:
        challenge["progress"] = min(
            challenge["current"] / challenge["target"],
            1.0
        )

        challenge["completed"] = (
            challenge["current"] >= challenge["target"]
        )

        challenge["remaining"] = max(
            0,
            challenge["target"] - challenge["current"]
        )

    return {
        "fitness_goal": fitness_goal,
        "fitness_level": fitness_level,
        "week_start": week_start.strftime("%Y-%m-%d"),
        "challenges": challenges
    }
