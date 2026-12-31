

def generate_weekly_plan(
    goal,
    fitness_level,
    workout_duration,
    available_days
):
    """
    Generate a personalized weekly fitness plan using
    fitness goal, experience level, session duration
    and available workout days.
    """

    from datetime import date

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

    if goal not in plans:
        raise ValueError("Invalid fitness goal.")

    if fitness_level not in plans[goal]:
        raise ValueError("Invalid fitness level.")

    if not isinstance(available_days, int) or not 1 <= available_days <= 7:
        raise ValueError("Available days must be between 1 and 7.")

    if not isinstance(workout_duration, int) or not 1 <= workout_duration <= 300:
        raise ValueError("Workout duration must be between 1 and 300 minutes.")

    week = [
        "Monday", "Tuesday", "Wednesday", "Thursday",
        "Friday", "Saturday", "Sunday"
    ]

    selected_plan = plans[goal][fitness_level]

    # Spread available workout days across the week.
    workout_indices = {
        round(i * 6 / max(available_days - 1, 1))
        for i in range(available_days)
    } if available_days > 1 else {0}

    # Adjust session structure according to duration.
    if workout_duration <= 20:
        duration_label = "Short focused session"
    elif workout_duration <= 45:
        duration_label = "Balanced training session"
    elif workout_duration <= 75:
        duration_label = "Extended training session"
    else:
        duration_label = "Long session - include adequate breaks"

    weekly_plan = []

    for index, day in enumerate(week):

        if index not in workout_indices:
            weekly_plan.append({
                "day": day,
                "category": "Rest",
                "activity": "Rest and recovery",
                "duration": 0
            })
            continue

        category, activity = selected_plan[index]

        if category == "Rest":
            weekly_plan.append({
                "day": day,
                "category": "Rest",
                "activity": "Rest and recovery",
                "duration": 0
            })
            continue

        if category == "Recovery":
            activity = activity + " - " + duration_label
        else:
            activity = activity + " - " + duration_label

        weekly_plan.append({
            "day": day,
            "category": category,
            "activity": activity,
            "duration": workout_duration
        })

    return weekly_plan
