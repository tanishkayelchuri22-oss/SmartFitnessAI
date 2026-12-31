
from collections import Counter
from datetime import datetime, timedelta


def recommend_workout_schedule(
    workout_history,
    fitness_goal="General Fitness",
    fitness_level="Beginner",
    available_days=5
):
    """
    Recommend a weekly workout schedule using workout history,
    fitness goal, fitness level and available workout days.
    """

    weekdays = [
        "Monday", "Tuesday", "Wednesday",
        "Thursday", "Friday", "Saturday", "Sunday"
    ]

    # -------------------------------
    # INPUT VALIDATION
    # -------------------------------

    try:
        available_days = int(available_days)
    except (ValueError, TypeError):
        raise ValueError("Available days must be a number.")

    if not 1 <= available_days <= 7:
        raise ValueError("Available days must be between 1 and 7.")

    if fitness_level not in [
        "Beginner", "Intermediate", "Advanced"
    ]:
        fitness_level = "Beginner"

    # -------------------------------
    # ANALYZE WORKOUT HISTORY
    # -------------------------------

    weekday_counts = Counter()

    today = datetime.now().date()
    start_date = today - timedelta(days=27)

    for row in workout_history:

        try:
            workout_date = datetime.strptime(
                str(row[0])[:10],
                "%Y-%m-%d"
            ).date()

            if start_date <= workout_date <= today:
                weekday_counts[
                    workout_date.strftime("%A")
                ] += 1

        except (ValueError, TypeError, IndexError):
            continue

    # -------------------------------
    # SELECT WORKOUT DAYS
    # -------------------------------

    # Prefer historically active days.
    # If there is no history, distribute days across the week.
    if sum(weekday_counts.values()) > 0:

        ranked_days = sorted(
            weekdays,
            key=lambda day: (
                -weekday_counts.get(day, 0),
                weekdays.index(day)
            )
        )

        selected_days = ranked_days[:available_days]

    else:

        selected_indices = {
            round(i * 6 / max(available_days - 1, 1))
            for i in range(available_days)
        } if available_days > 1 else {0}

        selected_days = [
            weekdays[index]
            for index in sorted(selected_indices)
        ]

    # Keep Monday-to-Sunday order.
    selected_days = [
        day for day in weekdays
        if day in selected_days
    ]

    rest_days = [
        day for day in weekdays
        if day not in selected_days
    ]

    # -------------------------------
    # FITNESS GOAL ACTIVITIES
    # -------------------------------

    activities = {

        "Weight Loss": [
            ("Cardio", "Brisk walking or light jogging"),
            ("Strength", "Full-body bodyweight exercises"),
            ("Cardio", "Cycling or aerobic exercise"),
            ("Strength", "Squats, lunges and push-ups"),
            ("Cardio", "Low-impact cardio training"),
            ("Strength", "Light resistance training"),
            ("Cardio", "Steady-paced walking")
        ],

        "Muscle Gain": [
            ("Strength", "Upper-body resistance training"),
            ("Strength", "Lower-body resistance training"),
            ("Strength", "Full-body strength training"),
            ("Strength", "Push-focused training"),
            ("Strength", "Pull-focused training"),
            ("Strength", "Core and stability training"),
            ("Strength", "Light full-body resistance training")
        ],

        "Flexibility": [
            ("Yoga", "Gentle full-body yoga"),
            ("Stretching", "Upper-body stretching"),
            ("Mobility", "Hip and shoulder mobility"),
            ("Yoga", "Balance and flexibility yoga"),
            ("Stretching", "Full-body stretching"),
            ("Mobility", "Joint mobility exercises"),
            ("Yoga", "Relaxing yoga session")
        ],

        "Improve Endurance": [
            ("Cardio", "Brisk walking"),
            ("Cardio", "Light jogging"),
            ("Cardio", "Cycling"),
            ("Strength", "Full-body strength training"),
            ("Cardio", "Steady-paced aerobic training"),
            ("Cardio", "Low-impact endurance training"),
            ("Cardio", "Walking and cycling")
        ],

        "General Fitness": [
            ("Cardio", "Brisk walking"),
            ("Strength", "Basic full-body strength training"),
            ("Yoga", "Yoga and flexibility exercises"),
            ("Cardio", "Light cycling"),
            ("Strength", "Bodyweight exercises"),
            ("Mobility", "Mobility and stretching"),
            ("Cardio", "Light aerobic activity")
        ]
    }

    weekly_activities = activities.get(
        fitness_goal,
        activities["General Fitness"]
    )

    # -------------------------------
    # LEVEL-BASED DURATION
    # -------------------------------

    duration_by_level = {
        "Beginner": 30,
        "Intermediate": 45,
        "Advanced": 60
    }

    duration = duration_by_level[fitness_level]

    # -------------------------------
    # GENERATE WEEKLY SCHEDULE
    # -------------------------------

    schedule = []

    workout_number = 0

    for index, day in enumerate(weekdays):

        if day in selected_days:

            category, activity = weekly_activities[
                workout_number % len(weekly_activities)
            ]

            workout_number += 1

            schedule.append({
                "day": day,
                "status": "Workout Day",
                "category": category,
                "activity": activity,
                "duration": duration,
                "historical_workouts": weekday_counts.get(day, 0)
            })

        else:

            schedule.append({
                "day": day,
                "status": "Recovery / Rest Day",
                "category": "Recovery",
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


