def generate_weekly_plan(
    goal,
    fitness_level,
    workout_duration,
    available_days,
    body_weight=None
):
    """
    Generate a personalized weekly fitness plan based on:
    - Fitness goal
    - Fitness level
    - Workout duration
    - Number of available workout days

    Guarantees exactly the requested number of workout days.
    """

    plans = {
        "Weight Loss": {
            "Beginner": [
                ("Cardio", "Brisk walking"),
                ("Strength", "Bodyweight squats and wall push-ups"),
                ("Cardio", "Light cycling"),
                ("Recovery", "Gentle stretching and mobility"),
                ("Strength", "Light resistance exercises"),
                ("Cardio", "Low-impact aerobic exercise"),
                ("Rest", "Recovery and relaxation")
            ],
            "Intermediate": [
                ("Cardio", "Jogging or cycling"),
                ("Strength", "Full-body resistance training"),
                ("Cardio", "Interval walking and jogging"),
                ("Recovery", "Yoga and mobility"),
                ("Strength", "Squats, lunges and push-ups"),
                ("Cardio", "Swimming or cycling"),
                ("Rest", "Recovery")
            ],
            "Advanced": [
                ("Cardio", "Progressive interval running"),
                ("Strength", "Full-body resistance training"),
                ("Cardio", "Aerobic conditioning"),
                ("Recovery", "Yoga and mobility"),
                ("Strength", "Progressive resistance exercises"),
                ("Cardio", "Endurance training"),
                ("Rest", "Recovery")
            ]
        },

        "Muscle Gain": {
            "Beginner": [
                ("Strength", "Basic full-body exercises"),
                ("Recovery", "Mobility and stretching"),
                ("Strength", "Bodyweight and light resistance training"),
                ("Rest", "Recovery"),
                ("Strength", "Upper and lower body exercises"),
                ("Cardio", "Light walking"),
                ("Rest", "Recovery")
            ],
            "Intermediate": [
                ("Strength", "Upper body training"),
                ("Strength", "Lower body training"),
                ("Rest", "Recovery"),
                ("Strength", "Push-focused training"),
                ("Strength", "Pull-focused training"),
                ("Recovery", "Mobility and light activity"),
                ("Rest", "Recovery")
            ],
            "Advanced": [
                ("Strength", "Upper body resistance training"),
                ("Strength", "Lower body resistance training"),
                ("Recovery", "Mobility and stretching"),
                ("Strength", "Push-focused training"),
                ("Strength", "Pull-focused training"),
                ("Strength", "Full-body resistance training"),
                ("Rest", "Recovery")
            ]
        },

        "General Fitness": {
            "Beginner": [
                ("Cardio", "Brisk walking"),
                ("Strength", "Basic bodyweight exercises"),
                ("Yoga", "Gentle yoga"),
                ("Rest", "Recovery"),
                ("Cardio", "Light cycling"),
                ("Strength", "Light full-body exercises"),
                ("Rest", "Recovery")
            ],
            "Intermediate": [
                ("Cardio", "Jogging or cycling"),
                ("Strength", "Full-body resistance training"),
                ("Yoga", "Yoga and flexibility training"),
                ("Rest", "Recovery"),
                ("Cardio", "Aerobic conditioning"),
                ("Strength", "Full-body strength training"),
                ("Rest", "Recovery")
            ],
            "Advanced": [
                ("Cardio", "Endurance training"),
                ("Strength", "Progressive resistance training"),
                ("Yoga", "Advanced mobility and flexibility"),
                ("Recovery", "Active recovery"),
                ("Cardio", "Aerobic conditioning"),
                ("Strength", "Full-body resistance training"),
                ("Rest", "Recovery")
            ]
        },

        "Flexibility": {
            "Beginner": [
                ("Stretching", "Gentle full-body stretching"),
                ("Yoga", "Beginner yoga poses"),
                ("Rest", "Recovery"),
                ("Stretching", "Shoulder and hip mobility"),
                ("Yoga", "Gentle yoga and breathing"),
                ("Stretching", "Full-body flexibility exercises"),
                ("Rest", "Recovery")
            ],
            "Intermediate": [
                ("Yoga", "Vinyasa yoga"),
                ("Stretching", "Dynamic stretching"),
                ("Rest", "Recovery"),
                ("Yoga", "Hatha yoga"),
                ("Stretching", "Hip and shoulder mobility"),
                ("Yoga", "Full-body yoga session"),
                ("Rest", "Recovery")
            ],
            "Advanced": [
                ("Yoga", "Advanced yoga practice"),
                ("Stretching", "Dynamic flexibility training"),
                ("Recovery", "Gentle mobility"),
                ("Yoga", "Advanced flexibility poses"),
                ("Stretching", "Full-body mobility"),
                ("Yoga", "Extended yoga practice"),
                ("Rest", "Recovery")
            ]
        },

        "Improve Endurance": {
            "Beginner": [
                ("Cardio", "Brisk walking and light cycling"),
                ("Recovery", "Gentle mobility"),
                ("Cardio", "Low-intensity aerobic exercise"),
                ("Strength", "Light full-body strength training"),
                ("Cardio", "Steady-paced walking"),
                ("Cardio", "Low-impact endurance training"),
                ("Rest", "Recovery")
            ],
            "Intermediate": [
                ("Cardio", "Jogging and cycling"),
                ("Cardio", "Moderate-intensity aerobic training"),
                ("Strength", "Full-body strength training"),
                ("Recovery", "Yoga and mobility"),
                ("Cardio", "Interval walking and jogging"),
                ("Cardio", "Cycling or swimming"),
                ("Rest", "Recovery")
            ],
            "Advanced": [
                ("Cardio", "Progressive endurance running"),
                ("Recovery", "Mobility and active recovery"),
                ("Cardio", "High-intensity interval training"),
                ("Strength", "Full-body resistance training"),
                ("Cardio", "Tempo running or cycling"),
                ("Cardio", "Extended endurance training"),
                ("Rest", "Recovery")
            ]
        }
    }

    # -------------------------------
    # INPUT VALIDATION
    # -------------------------------

    if goal not in plans:
        raise ValueError("Invalid fitness goal.")

    if fitness_level not in plans[goal]:
        raise ValueError("Invalid fitness level.")

    if (
        not isinstance(available_days, int)
        or isinstance(available_days, bool)
        or not 1 <= available_days <= 7
    ):
        raise ValueError("Available days must be between 1 and 7.")

    if (
        not isinstance(workout_duration, int)
        or isinstance(workout_duration, bool)
        or not 1 <= workout_duration <= 300
    ):
        raise ValueError("Workout duration must be between 1 and 300 minutes.")
            # -------------------------------
    # BODY WEIGHT VALIDATION
    # -------------------------------

    if body_weight is not None:
        if (
            not isinstance(body_weight, (int, float))
            or isinstance(body_weight, bool)
            or not 20 <= body_weight <= 300
        ):
            raise ValueError(
                "Body weight must be between 20 and 300 kg."
            )

    # -------------------------------
    # WEEKLY SCHEDULE
    # -------------------------------

    week = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday"
    ]

    selected_plan = plans[goal][fitness_level]

    # Exclude predefined rest and recovery entries.
    # Only genuine workout activities are selected.
    workout_activities = [
        (category, activity)
        for category, activity in selected_plan
        if category not in ("Rest", "Recovery")
    ]

    if not workout_activities:
        raise ValueError("No workout activities available.")

    # Distribute the requested workout days across the week.
    workout_indices = {
        round(i * 6 / max(available_days - 1, 1))
        for i in range(available_days)
    } if available_days > 1 else {0}

    # -------------------------------
    # DURATION PERSONALIZATION
    # -------------------------------

    if workout_duration <= 20:
        duration_label = (
            "Short focused session with a brief warm-up and cooldown"
        )

    elif workout_duration <= 45:
        duration_label = (
            "Balanced session including warm-up, main workout and cooldown"
        )

    elif workout_duration <= 75:
        duration_label = (
            "Extended session with adequate warm-up, training and recovery"
        )

    else:
        duration_label = (
            "Long session; divide activities into manageable blocks "
            "with sufficient recovery breaks"
        )

    # -------------------------------
    # GENERATE FINAL PLAN
    # -------------------------------

    weekly_plan = []
    workout_number = 0

    for index, day in enumerate(week):

        if index in workout_indices:

            # Cycle through genuine workout activities.
            category, activity = workout_activities[
                workout_number % len(workout_activities)
            ]

            workout_number += 1

            weekly_plan.append({
                "day": day,
                "category": category,
                "activity": f"{activity}. {duration_label}.",
                "duration": workout_duration
            })

        else:

                        # Estimate workout calories using body weight
            met_values = {
                "Cardio": 5.0,
                "Strength": 3.5,
                "Yoga": 2.5,
                "Stretching": 2.5,
                "Recovery": 2.0
            }

            estimated_calories = None

            if body_weight is not None:
                met = met_values.get(category, 3.5)

                estimated_calories = round(
                    met * 3.5 * body_weight / 200 * workout_duration
                )

            weekly_plan.append({
                "day": day,
                "category": category,
                "activity": f"{activity}. {duration_label}.",
                "duration": workout_duration,
                "estimated_calories": estimated_calories
            })

    return weekly_plan
