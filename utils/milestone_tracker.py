def calculate_fitness_milestones(workout_history):

    total_workouts = len(workout_history)

    total_calories = 0.0
    total_duration = 0.0

    for row in workout_history:

        try:
            total_calories += float(row[4] or 0)
            total_duration += float(row[3] or 0)

        except (ValueError, TypeError, IndexError):
            continue

    milestones = []

    workout_targets = [5, 10, 25, 50, 100]
    calorie_targets = [500, 1000, 2500, 5000, 10000]
    duration_targets = [300, 600, 1500, 3000, 6000]

    def get_milestone_status(value, targets, unit):

        completed = [
            target for target in targets if value >= target
        ]

        upcoming = [
            target for target in targets if value < target
        ]

        next_target = upcoming[0] if upcoming else None

        return {
            "completed": completed,
            "next_target": next_target,
            "remaining": (
                max(0, next_target - value)
                if next_target is not None else 0
            ),
            "unit": unit
        }

    workout_data = get_milestone_status(
        total_workouts, workout_targets, "workouts"
    )

    calorie_data = get_milestone_status(
        total_calories, calorie_targets, "calories"
    )

    duration_data = get_milestone_status(
        total_duration, duration_targets, "minutes"
    )

    milestones.append({
        "category": "Workout Milestones",
        "value": total_workouts,
        "data": workout_data
    })

    milestones.append({
        "category": "Calorie Milestones",
        "value": round(total_calories, 2),
        "data": calorie_data
    })

    milestones.append({
        "category": "Exercise Duration Milestones",
        "value": round(total_duration, 2),
        "data": duration_data
    })

    return {
        "total_workouts": total_workouts,
        "total_calories": round(total_calories, 2),
        "total_duration": round(total_duration, 2),
        "milestones": milestones
    }
