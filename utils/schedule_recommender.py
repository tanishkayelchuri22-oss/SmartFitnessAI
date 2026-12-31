
from collections import Counter
from datetime import datetime, timedelta


def recommend_workout_schedule(
    workout_history,
    fitness_goal="General Fitness",
    fitness_level="Beginner",
    available_days=5
):
    """
    Recommend a weekly workout schedule using historical
    workout patterns and saved fitness preferences.
    """

    weekdays = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    available_days = max(1, min(int(available_days), 7))

    weekday_counts = Counter()

    today = datetime.now().date()
    start_date = today - timedelta(days=27)

    for row in workout_history:
        try:
            workout_date = datetime.strptime(
                str(row[0])[:10], "%Y-%m-%d"
            ).date()

            if start_date <= workout_date <= today:
                weekday_counts[
                    workout_date.strftime("%A")
                ] += 1

        except (ValueError, TypeError, IndexError):
            continue

    # Rank days using historical workout frequency.
    ranked_days = sorted(
        weekdays,
        key=lambda day: weekday_counts.get(day, 0),
        reverse=True
    )

    # Prefer days with historical activity, then fill remaining slots.
    selected_days = ranked_days[:available_days]

    # Keep schedule in Monday-to-Sunday order.
    selected_days = [
        day for day in weekdays if day in selected_days
    ]

    rest_days = [
        day for day in weekdays if day not in selected_days
    ]

    # Select activities according to the fitness goal.
    activities = {
        "Weight Loss": [
            "Cardio",
            "Brisk Walking",
            "Cycling",
            "Strength Training",
            "Cardio",
            "Light Activity",
            "Recovery"
        ],
        "Muscle Gain": [
            "Upper Body Strength",
            "Lower Body Strength",
            "Recovery",
            "Full Body Strength",
            "Core Training",
            "Strength Training",
            "Recovery"
        ],
        "Flexibility": [
            "Yoga",
            "Stretching",
            "Mobility Training",
            "Yoga",
            "Stretching",
            "Light Yoga",
            "Recovery"
        ],
        "Improve Endurance": [
            "Cardio",
            "Brisk Walking",
            "Cycling",
            "Endurance Training",
            "Cardio",
            "Light Activity",
            "Recovery"
        ],
        "General Fitness": [
            "Cardio",
            "Strength Training",
            "Walking",
            "Recovery",
            "Full Body Workout",
            "Yoga",
            "Light Activity"
        ]
    }

    weekly_activities = activities.get(
        fitness_goal,
        activities["General Fitness"]
    )

    # Adjust suggested session duration by experience level.
    duration_by_level = {
        "Beginner": 30,
        "Intermediate": 45,
        "Advanced": 60
    }

    duration = duration_by_level.get(
        fitness_level, 30
    )

    schedule = []

    for index, day in enumerate(weekdays):

        if day in selected_days:

            activity = weekly_activities[index]

            schedule.append({
                "day": day,
                "status": "Workout Day",
                "activity": activity,
                "duration": duration,
                "historical_workouts": weekday_counts.get(day, 0)
            })

        else:

            schedule.append({
                "day": day,
                "status": "Recovery / Rest Day",
                "activity": "Rest or gentle recovery activity",
                "duration": 0,
                "historical_workouts": weekday_counts.get(day, 0)
            })

    return {
        "schedule": schedule,
        "recommended_workout_days": selected_days,
        "recommended_rest_days": rest_days,
        "available_days": available_days,
        "historical_activity": dict(weekday_counts)
    }

